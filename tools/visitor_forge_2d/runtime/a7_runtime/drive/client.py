"""Read-only Drive v3 transport. The credential file cannot choose endpoints."""

from hashlib import md5, sha256
import json
import os
from pathlib import Path
import re

FILES = "https://www.googleapis.com/drive/v3/files"
TOKEN = "https://oauth2.googleapis.com/token"
SCOPE = "https://www.googleapis.com/auth/drive.readonly"
FOLDER = "application/vnd.google-apps.folder"
PAGE_SIZE = 32
MAX_DEPTH = 8
ID = re.compile(r"[A-Za-z0-9_-]{1,200}")
REVISION = re.compile(r"[0-9]{1,30}")
MD5 = re.compile(r"[0-9a-f]{32}")
FIELDS = "id,name,mimeType,parents,trashed,version,modifiedTime,md5Checksum,size,capabilities(canDownload)"


class StopFile(Exception):
    """A safe, terminal reason for the current Drive version."""


class OutOfScope(StopFile):
    def __init__(self):
        super().__init__("outside_tree_or_unavailable")


class ResetScan(Exception):
    """Restart a traversal on the next scheduled scan."""


def root_id():
    root = os.environ.get("A7_GOOGLE_DRIVE_FOLDER_ID", "")
    if not ID.fullmatch(root):
        raise ValueError("Invalid Drive root configuration")
    return root


def enabled():
    return os.environ.get("A7_GOOGLE_DRIVE_ENABLED", "0") == "1"


def scope_id():
    return sha256(root_id().encode("ascii")).hexdigest()


def file_metadata(file, parents):
    """Validate one listing item and limit provenance copied into internal storage."""
    file_id = file.get("id")
    version = file.get("version")
    if not isinstance(file_id, str) or not ID.fullmatch(file_id):
        return None
    if not isinstance(version, str) or not REVISION.fullmatch(version):
        return None
    size = file.get("size")
    if not isinstance(size, str) or not REVISION.fullmatch(size):
        return None
    checksum = file.get("md5Checksum")
    return {"id": file_id, "version": version, "size": int(size),
            "name": str(file.get("name", ""))[:512], "mimeType": file["mimeType"],
            "modifiedTime": str(file.get("modifiedTime", ""))[:64], "parents": parents,
            "md5": checksum if isinstance(checksum, str) and MD5.fullmatch(checksum) else None}


class Drive:
    def __init__(self):
        from google.auth.transport.requests import Request
        from google.oauth2 import service_account
        import requests

        path = Path(os.environ["A7_GOOGLE_DRIVE_CREDENTIALS"])
        with path.open("rb") as stream:
            info = json.loads(stream.read(32769))
        if info.get("type") != "service_account":
            raise ValueError("Expected a service account")
        fixed = {key: info[key] for key in ("private_key", "client_email", "private_key_id")}
        self.credentials = service_account.Credentials.from_service_account_info(
            {**fixed, "token_uri": TOKEN}, scopes=[SCOPE])
        self.session = requests.Session()
        self.session.trust_env = False
        self.auth_request = Request(session=self.session)

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.session.close()

    def authorize(self, url, method="POST", **kwargs):
        if url != TOKEN or method != "POST":
            raise ValueError("Invalid OAuth endpoint")
        kwargs.pop("timeout", None)
        response = self.auth_request(url, method=method, timeout=(3, 8),
                                     allow_redirects=False, **kwargs)
        if response.status != 200:
            raise RuntimeError("Drive OAuth exchange failed")
        return response

    def get(self, path="", *, params=None):
        headers = {"Accept-Encoding": "identity"}
        self.credentials.before_request(self.authorize, "GET", FILES + path, headers)
        return self.session.get(FILES + path, params=params, headers=headers,
                                stream=True, allow_redirects=False, timeout=(3, 8))

    @staticmethod
    def read_json(response):
        if response.status_code != 200:
            raise RuntimeError("Drive metadata request failed")
        raw = response.raw.read(262145)
        if len(raw) > 262144:
            raise RuntimeError("Drive metadata response too large")
        return json.loads(raw)

    def metadata(self, file_id):
        if not ID.fullmatch(file_id):
            raise OutOfScope()
        with self.get("/" + file_id, params={"fields": FIELDS, "supportsAllDrives": "true"}) as response:
            if response.status_code == 404:
                raise OutOfScope()
            return self.read_json(response)

    def verify_tree(self, chain):
        if not 1 <= len(chain) <= MAX_DEPTH + 1 or chain[0] != root_id():
            raise OutOfScope()
        for position, folder in enumerate(chain):
            data = self.metadata(folder)
            if data.get("id") != folder or data.get("mimeType") != FOLDER or data.get("trashed") is not False:
                raise OutOfScope()
            if position and data.get("parents") != [chain[position - 1]]:
                raise OutOfScope()

    def list_page(self, folder, token):
        params = {"q": f"'{folder}' in parents and trashed = false", "pageSize": PAGE_SIZE,
                  "fields": f"nextPageToken,incompleteSearch,files({FIELDS})",
                  "supportsAllDrives": "true", "includeItemsFromAllDrives": "true"}
        if token:
            params["pageToken"] = token
        with self.get(params=params) as response:
            if token and response.status_code == 400:
                raise ResetScan()
            page = self.read_json(response)
        files = page.get("files", [])
        token = page.get("nextPageToken")
        if (not isinstance(files, list) or len(files) > PAGE_SIZE or
                (token is not None and (not isinstance(token, str) or not 0 < len(token) <= 4096))):
            raise RuntimeError("Invalid Drive page")
        return files, token, page.get("incompleteSearch") is True

    def current_file(self, expected):
        self.verify_tree(expected["parents"])
        metadata = self.metadata(expected["id"])
        if (metadata.get("id") != expected["id"] or metadata.get("trashed") is not False
                or metadata.get("parents") != expected["parents"][-1:]):
            raise OutOfScope()
        if metadata.get("version") != expected["version"]:
            raise StopFile("superseded")
        if metadata.get("capabilities", {}).get("canDownload") is False:
            raise StopFile("download_forbidden")
        if file_metadata(metadata, expected["parents"]) != expected:
            raise StopFile("metadata_changed")

    def download(self, expected, destination, max_bytes):
        if not 0 < expected["size"] <= max_bytes:
            raise StopFile("byte_limit")
        self.current_file(expected)
        with self.get("/" + expected["id"], params={"alt": "media", "supportsAllDrives": "true"}) as response:
            if response.status_code == 404:
                raise OutOfScope()
            if response.status_code != 200:
                raise RuntimeError("Drive download failed")
            if response.headers.get("Content-Encoding", "identity").lower() != "identity":
                raise RuntimeError("Unexpected Drive content encoding")
            size, checksum = 0, md5(usedforsecurity=False)
            with destination.open("xb") as output:
                for chunk in response.iter_content(65536):
                    size += len(chunk)
                    if size > max_bytes:
                        raise StopFile("byte_limit")
                    if size > expected["size"]:
                        raise RuntimeError("Drive download size changed")
                    checksum.update(chunk)
                    output.write(chunk)
                output.flush()
                os.fsync(output.fileno())
            if size != expected["size"] or (expected["md5"] and checksum.hexdigest() != expected["md5"]):
                raise RuntimeError("Drive download failed integrity check")
        self.current_file(expected)
