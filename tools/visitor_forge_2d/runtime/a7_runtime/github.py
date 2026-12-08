"""Read approved, bounded, immutable-by-digest artifacts from GitHub Actions."""

import calendar
import hashlib
import io
import os
from pathlib import Path
import re
import time
from urllib.error import HTTPError
from urllib.parse import urlencode, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener
from zipfile import BadZipFile, ZipFile

from .contract import DIGEST, MAX_REQUEST, SHA, Rejected, load

REPO = "Softdown-prog/A7-forge-2D-"
API = "https://api.github.com"
IMAGE = "ghcr.io/softdown-prog/a7-forge-2d-runtime"
RELEASE_WORKFLOW = "a7-runtime-release.yml"
TASK_WORKFLOW = "a7-runtime-request.yml"
ARTIFACTS = {
    RELEASE_WORKFLOW: ("a7-runtime-release", "release.json", "a7-runtime-release"),
    TASK_WORKFLOW: ("a7-runtime-request", "request.json", "a7-runtime-request"),
}
MAX_ARCHIVE = 64 * 1024


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def number(value):
    if not re.fullmatch(r"[1-9][0-9]{0,19}", value):
        raise Rejected("invalid GitHub run ID")
    return int(value)


def read_bounded(response, limit):
    data = response.read(limit + 1)
    if len(data) > limit:
        raise Rejected("GitHub response exceeded size limit")
    return data


def safe_download_url(url):
    parsed = urlsplit(url)
    host = parsed.hostname or ""
    return (parsed.scheme == "https" and parsed.username is None and parsed.password is None and
            parsed.port in (None, 443) and (host == "objects.githubusercontent.com" or
            host.endswith((".blob.core.windows.net", ".actions.githubusercontent.com"))))


class GitHub:
    def __init__(self, token_file):
        self.token = Path(token_file).read_text(encoding="utf-8").strip()
        if not self.token:
            raise Rejected("GitHub read token is missing")
        self.opener = build_opener(NoRedirect())

    def open_api(self, path):
        request = Request(f"{API}/repos/{REPO}{path}", headers={
            "Authorization": "Bearer " + self.token, "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
        })
        return self.opener.open(request, timeout=15)

    def json(self, path):
        with self.open_api(path) as response:
            return load(read_bounded(response, 8 * 1024 * 1024), 8 * 1024 * 1024)

    def zip_bytes(self, artifact_id):
        try:
            with self.open_api(f"/actions/artifacts/{artifact_id}/zip") as response:
                return read_bounded(response, MAX_ARCHIVE)
        except HTTPError as exc:
            with exc:
                location = exc.headers.get("Location", "")
                if exc.code != 302 or not safe_download_url(location):
                    raise Rejected("GitHub archive redirect rejected") from None
        # The short-lived storage URL is trusted only for this GET. No API authorization header.
        with self.opener.open(location, timeout=15) as response:
            return read_bounded(response, MAX_ARCHIVE)

    def approved_artifact(self, run_id, workflow):
        artifact_name, filename, environment = ARTIFACTS[workflow]
        workflow_id = self.json(f"/actions/workflows/{workflow}")["id"]
        run = self.json(f"/actions/runs/{run_id}")
        commit = run.get("head_sha", "")
        actor = run.get("actor", {}).get("login", "").casefold()
        if (run.get("id") != run_id or run.get("workflow_id") != workflow_id or
                run.get("head_repository", {}).get("full_name", "").casefold() != REPO.casefold() or
                run.get("head_branch") != "main" or run.get("event") != "workflow_dispatch" or
                run.get("status") != "completed" or run.get("conclusion") != "success" or
                run.get("run_attempt") != 1 or not SHA.fullmatch(commit) or not actor):
            raise Rejected("expected a successful first dispatch from main")
        approvals = self.json(f"/actions/runs/{run_id}/approvals")
        if not any(review.get("state") == "approved" and review.get("user", {}).get("login", "").casefold()
                   not in ("", actor) and any(env.get("name") == environment for env in review["environments"])
                   for review in approvals):
            raise Rejected("independent environment approval is missing")
        # The dispatch must still belong to the protected main history.
        history = self.json(f"/compare/{commit}...main?per_page=1")
        if history.get("status") not in ("identical", "ahead") or history["merge_base_commit"]["sha"] != commit:
            raise Rejected("run commit is outside current main history")
        if workflow == TASK_WORKFLOW:
            created = calendar.timegm(time.strptime(run["created_at"], "%Y-%m-%dT%H:%M:%SZ"))
            if not 0 <= time.time() - created <= 7 * 86400:
                raise Rejected("request run is outside the seven-day intake window")
        entries = self.json(f"/actions/runs/{run_id}/artifacts?per_page=100")["artifacts"]
        matches = [entry for entry in entries if entry["name"] == artifact_name]
        if len(matches) != 1:
            raise Rejected("expected exactly one approved artifact")
        entry = matches[0]
        digest = entry.get("digest", "")
        if entry["expired"] or not 0 < entry["size_in_bytes"] <= MAX_ARCHIVE or not DIGEST.fullmatch(digest):
            raise Rejected("artifact is expired, missing its digest or too large")
        archive = self.zip_bytes(int(entry["id"]))
        payload = unpack(archive, digest, filename)
        if (type(payload) is not dict or type(payload.get("version")) is not int or payload["version"] != 1 or
                payload.get("sha") != commit or type(payload.get("run")) is not int or payload["run"] != run_id):
            raise Rejected("artifact identity mismatch")
        return payload

    def task_runs(self):
        # A bounded sweep, with receipts on the host. Fail explicitly if the sweep would truncate.
        runs = []
        for page in range(1, 11):
            created_since = time.strftime(">=%Y-%m-%d", time.gmtime(time.time() - 7 * 86400))
            query = urlencode({"branch": "main", "event": "workflow_dispatch", "status": "success",
                               "created": created_since, "per_page": 100, "page": page})
            response = self.json(f"/actions/workflows/{TASK_WORKFLOW}/runs?{query}")
            runs.extend(run["id"] for run in response["workflow_runs"])
            if response["total_count"] > 1000:
                raise Rejected("intake sweep exceeds 1000 runs; receive known IDs explicitly")
            if len(response["workflow_runs"]) < 100 or len(runs) >= response["total_count"]:
                return sorted(set(runs))
        raise Rejected("intake sweep exceeded pagination limit")


def unpack(archive, digest, filename):
    if "sha256:" + hashlib.sha256(archive).hexdigest() != digest:
        raise Rejected("GitHub artifact digest mismatch")
    try:
        with ZipFile(io.BytesIO(archive)) as container:
            files = container.infolist()
            if (len(files) != 1 or files[0].filename != filename or
                    not 0 < files[0].file_size <= MAX_REQUEST):
                raise Rejected("unexpected artifact archive layout")
            with container.open(files[0]) as response:
                return load(read_bounded(response, MAX_REQUEST))
    except (BadZipFile, NotImplementedError, RuntimeError) as exc:
        raise Rejected("invalid artifact archive") from exc


def release(payload):
    if set(payload) != {"version", "sha", "run", "image", "platform"} or payload["platform"] != "linux/amd64":
        raise Rejected("invalid release manifest")
    if not isinstance(payload["image"], str) or not payload["image"].startswith(IMAGE + "@"):
        raise Rejected("unexpected release image repository")
    if not DIGEST.fullmatch(payload["image"].split("@", 1)[1]):
        raise Rejected("release must pin an image digest")
    return payload


def configured_github():
    return GitHub(os.environ.get("A7_RUNTIME_GH_TOKEN_FILE", "/etc/a7-runtime/github-read"))
