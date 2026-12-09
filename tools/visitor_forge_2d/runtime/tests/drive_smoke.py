"""Run the installed runtime against fixture HTTP services and disposable PostgreSQL 18.

Set A7_TEST_PG_PORT to the loopback port of a fresh a7_forge test database.
"""

from collections import Counter
from contextlib import contextmanager
from hashlib import md5, sha256
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from io import BytesIO
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
from tempfile import TemporaryDirectory
from threading import Thread
import time
from urllib.parse import parse_qs, urlsplit

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from google.auth import jwt
from PIL import Image, ImageDraw
import psycopg

ROOT = "fixture_root"
SUB = "fixture_sub"
FOLDER = "application/vnd.google-apps.folder"
SHORTCUT = "application/vnd.google-apps.shortcut"
RUNTIME = Path(__file__).resolve().parents[1]
BUCKET = "a7-forge-knowledge"
PASSWORD = "fixture_a7_local"


def raster(mode):
    image = Image.new("RGBA", (96, 64))
    draw = ImageDraw.Draw(image)
    if mode == "ambiguous":
        draw.rectangle((6, 4, 25, 20), "#5577aaff")
        draw.rectangle((63, 35, 82, 51), "#9966aaff")
        draw.rectangle((6, 35, 25, 51), "#675598ff")
    elif mode == "large":
        image = Image.new("RGB", (1025, 1025))
    elif mode == "opaque":
        image = Image.new("RGB", (40, 40))
        image.putdata([((x * 27) % 255, (y * 29) % 255, 80) for y in range(40) for x in range(40)])
    else:
        color = "#955249ff" if mode == "changed" else "#396a8dff"
        draw.ellipse((4, 10, 36, 48), fill=color)
        for y in range(12, 48):
            for x in range(48, 84):
                image.putpixel((x, y), ((x * 13 + y * 27) % 255, 90, 20, 255))
    stream = BytesIO()
    if mode == "animated":
        image.save(stream, format="PNG", save_all=True, append_images=[image.transpose(Image.Transpose.FLIP_LEFT_RIGHT)],
                   duration=[40, 70], loop=0)
    else:
        image.save(stream, format="PNG")
    return stream.getvalue()


def drive_file(name, *, parent=ROOT, version=1, data=None, mime="image/png"):
    row = {"id": name, "name": name + ".png", "mimeType": mime, "trashed": False,
           "parents": [parent] if parent else [], "version": str(version),
           "modifiedTime": "2026-01-01T00:00:00Z", "capabilities": {"canDownload": True}}
    if data is not None:
        row.update(size=str(len(data)), md5Checksum=md5(data, usedforsecurity=False).hexdigest())
    return row, data


class Fixture:
    def __init__(self):
        base = raster("base")
        self.files = dict(
            root=drive_file(ROOT, parent=None, mime=FOLDER),
            sub=drive_file(SUB, mime=FOLDER),
            original=drive_file("original", data=base),
            clone=drive_file("clone", data=base, parent=SUB),
            retry=drive_file("retry", data=raster("animated")),
            partial=drive_file("partial", data=raster("ambiguous"), parent=SUB),
            opaque=drive_file("opaque", data=raster("opaque"), parent=SUB),
            corrupt=drive_file("corrupt", data=b"not a PNG at all"),
            large=drive_file("large", data=raster("large")),
            huge=drive_file("huge", data=None),
            shortcut=drive_file("shortcut", mime=SHORTCUT),
            outside=drive_file("outside", parent="external", data=base),
            moved=drive_file("moved", parent=SUB, data=base),
        )
        self.files["huge"][0].update(size=str(8 * 1024 * 1024 + 1))
        self.files["shortcut"][0]["shortcutDetails"] = {"targetId": "outside"}
        self.records = Counter()
        self.blobs = {}
        self.object_attempts = Counter()
        self.remaining_503 = 1
        self.rejected = []

    def by_id(self, identity):
        return next((data for data in self.files.values() if data[0]["id"] == identity), (None, None))


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *_):
        pass

    @property
    def fixture(self):
        return self.server.fixture

    def respond(self, code, data=b"", kind="application/octet-stream"):
        self.send_response(code)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def json(self, value):
        self.respond(200, json.dumps(value).encode(), "application/json")

    def fail(self):
        self.fixture.rejected.append((self.command, self.path))
        self.respond(400)

    def do_POST(self):
        if self.path != "/token":
            return self.fail()
        form = parse_qs(self.rfile.read(int(self.headers["Content-Length"])).decode())
        claim = jwt.decode(form["assertion"][0], verify=False)
        if claim.get("scope") != "https://www.googleapis.com/auth/drive.readonly" or (
                claim.get("aud") != "https://oauth2.googleapis.com/token" or "sub" in claim):
            return self.fail()
        self.fixture.records["oauth"] += 1
        self.json({"access_token": "local_fixture_only", "expires_in": 3600, "token_type": "Bearer"})

    def do_GET(self):
        uri = urlsplit(self.path)
        if uri.path.startswith("/" + BUCKET + "/"):
            content = self.fixture.blobs.get(uri.path)
            if content is None:
                self.respond(404, b"<Error><Code>NoSuchKey</Code></Error>", "application/xml")
            else:
                self.fixture.records["object_get"] += 1
                self.respond(200, content)
            return
        if self.headers.get("Authorization") != "Bearer local_fixture_only":
            return self.fail()
        query = parse_qs(uri.query)
        if uri.path == "/drive/v3/files":
            folder = next((f for f in (ROOT, SUB) if query.get("q") == [f"'{f}' in parents and trashed = false"]), None)
            if folder is None or query.get("pageSize") != ["32"]:
                return self.fail()
            rows = [row for row, _ in self.fixture.files.values() if row["parents"] == [folder]]
            self.fixture.records[f"list:{folder}"] += 1
            if folder == ROOT and "pageToken" not in query:
                self.json({"files": rows[:4], "nextPageToken": "fixture_page_2"})
            elif folder == ROOT and query.get("pageToken") == ["fixture_page_2"]:
                self.json({"files": rows[4:]})
            elif folder == SUB:
                self.json({"files": rows})
            else:
                self.fail()
            return
        identity = uri.path.rsplit("/", 1)[-1]
        if not uri.path.startswith("/drive/v3/files/") or identity in {"outside", "shortcut"}:
            return self.fail()
        record, data = self.fixture.by_id(identity)
        if record is None:
            self.respond(404)
        elif query.get("alt") == ["media"]:
            self.fixture.records[f"media:{identity}"] += 1
            if identity == "retry" and self.fixture.remaining_503:
                self.fixture.remaining_503 -= 1
                self.respond(503)
            elif data is not None:
                self.respond(200, data)
            else:
                self.fail()
        else:
            self.json({**record, "parents": ["external"]} if identity == "moved" else record)

    def do_PUT(self):
        if not self.path.startswith("/" + BUCKET + "/v1/drive_observations/sha256/"):
            return self.fail()
        data = self.rfile.read(int(self.headers["Content-Length"]))
        digest = sha256(data).hexdigest()
        if (self.headers.get("If-None-Match") != "*" or self.headers.get("x-amz-meta-sha256") != digest
                or not self.path.endswith("/" + digest[:2] + "/" + digest)):
            return self.fail()
        self.fixture.object_attempts[self.path] += 1
        if self.path in self.fixture.blobs:
            self.respond(412, b"<Error><Code>PreconditionFailed</Code></Error>", "application/xml")
        else:
            self.fixture.blobs[self.path] = data
            self.respond(200)

    def do_DELETE(self):
        self.fail()


SITE_CUSTOMIZE = '''
import requests
from urllib.parse import urlsplit
from visitor_forge_2d import knowledge_services

send = requests.sessions.Session.send
def fixture_send(self, request, **kwargs):
    uri = urlsplit(request.url)
    if ((uri.netloc, request.method) not in
            {("www.googleapis.com", "GET"), ("oauth2.googleapis.com", "POST")}
            or uri.scheme != "https"):
        raise AssertionError("Unexpected service: " + uri.netloc)
    request.url = LOCAL + uri.path + ("?" + uri.query if uri.query else "")
    return send(self, request, **kwargs)
requests.sessions.Session.send = fixture_send

def fixture_r2(*args, **kwargs):
    import boto3
    from botocore.config import Config
    return boto3.client("s3", endpoint_url=LOCAL, region_name="us-east-1",
        aws_access_key_id="fixture", aws_secret_access_key="fixture",
        config=Config(s3={"addressing_style": "path"},
                      request_checksum_calculation="when_required",
                      response_checksum_validation="when_required")), "a7-forge-knowledge"
knowledge_services.r2_client = fixture_r2
'''


def wait_for(fn, timeout=75):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        result = fn()
        if result:
            return result
        time.sleep(0.15)
    raise AssertionError(f"deadline after {timeout} seconds")


@contextmanager
def worker(env):
    process = subprocess.Popen([sys.executable, "-m", "a7_runtime", "serve"], env=env, cwd=RUNTIME)
    try:
        yield process
    finally:
        if process.poll() is None:
            process.terminate()
            process.wait(timeout=35)
        assert process.returncode in (0, -9), process.returncode


def admin(env, *args, expected=0):
    result = subprocess.run([sys.executable, "-m", "a7_runtime", *args], env=env,
                            cwd=RUNTIME, text=True, capture_output=True, timeout=15)
    assert result.returncode == expected, (args, result.stdout, result.stderr)
    return json.loads(result.stdout) if expected == 0 else result.stderr


def panel(env):
    result = subprocess.run([sys.executable, "-m", "a7_runtime.panel"], env=env, cwd=RUNTIME,
                            text=True, capture_output=True, timeout=15)
    return json.loads(result.stdout)


def remote(socket_path, payload):
    with socket.socket(socket.AF_UNIX) as sock:
        sock.settimeout(3)
        sock.connect(str(socket_path))
        sock.sendall(json.dumps(payload).encode() + b"\n")
        with sock.makefile("rb") as response:
            return json.loads(response.readline())


def main():
    port = int(os.environ["A7_TEST_PG_PORT"])
    assert 1024 <= port <= 65535
    dsn = f"postgresql://postgres:{PASSWORD}@127.0.0.1:{port}/a7_forge"
    app_dsn = dsn.replace("postgres:", "fixture_ingest:", 1)
    fixture = Fixture()
    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    server.fixture = fixture
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    with TemporaryDirectory(prefix="a7-drive-fixture-") as tmp, psycopg.connect(dsn, autocommit=True) as sql:
        root = Path(tmp)
        state = root / "state"
        # Refuse to use a non-fixture or reused database.
        assert sql.execute("SELECT current_database(), current_user, "
                           "current_setting('server_version_num')::int / 10000, "
                           "to_regnamespace('a7_knowledge')").fetchone() == ("a7_forge", "postgres", 18, None)
        sql.execute("CREATE EXTENSION vector")
        sql.execute("CREATE ROLE fixture_ingest LOGIN PASSWORD 'fixture_a7_local'")
        (root / "sitecustomize.py").write_text(
            f"LOCAL = 'http://127.0.0.1:{server.server_port}'\n" + SITE_CUSTOMIZE)
        key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        credentials = root / "fixture.json"
        credentials.write_text(json.dumps({
            "type": "service_account", "client_email": "fixture@example.invalid", "private_key_id": "disposable",
            "token_uri": "https://forbidden.example.invalid/token",
            "private_key": key.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8,
                                             serialization.NoEncryption()).decode(),
        }))
        credentials.chmod(0o400)
        env = {key: value for key, value in os.environ.items() if key in ("PATH", "LANG")}
        env.update(PYTHONPATH=f"{root}:{RUNTIME}",
                   A7_RUNTIME_STATE=str(state), A7_RUNTIME_HEALTH=str(root / "health.json"),
                   A7_RUNTIME_PANEL_STATUS=str(state / "status.json"),
                   A7_KNOWLEDGE_MIGRATION_DSN=dsn, A7_KNOWLEDGE_DSN=app_dsn,
                   A7_GOOGLE_DRIVE_ENABLED="1", A7_GOOGLE_DRIVE_CREDENTIALS=str(credentials),
                   A7_GOOGLE_DRIVE_FOLDER_ID=ROOT)
        assert admin({**env, "A7_GOOGLE_DRIVE_ENABLED": "0"}, "drive-scan", expected=2).strip().endswith("disabled")
        assert admin(env, "migrate")["initialized"]
        assert admin(env, "migrate-drive")["driveObservationsSchema"] == 1
        assert admin(env, "migrate-drive")["driveObservationsSchema"] == 1
        sql.execute("GRANT USAGE ON SCHEMA a7_knowledge TO fixture_ingest")
        sql.execute("GRANT SELECT, INSERT ON a7_knowledge.object_refs, a7_knowledge.drive_observations, "
                    "a7_knowledge.drive_descriptors, a7_knowledge.drive_provenance TO fixture_ingest")
        # Fail the first origin after R2's hash checks and before transaction commit.
        sql.execute("""
            CREATE FUNCTION a7_knowledge.fail_fixture() RETURNS trigger LANGUAGE plpgsql AS $$
            BEGIN
                RAISE EXCEPTION 'fixture write failure';
            END $$;
            CREATE TRIGGER fail_fixture BEFORE INSERT ON a7_knowledge.drive_provenance
            FOR EACH ROW EXECUTE FUNCTION a7_knowledge.fail_fixture()
        """)
        admin(env, "maintenance-on")
        with worker(env) as process:
            wait_for(lambda: (state / "submit.sock").is_socket())
            assert panel(env)["drive"]["state"] == "maintenance"
            assert not fixture.records
            assert "paused" in admin(env, "drive-scan", expected=2)
            for op in ("drive-scan", "process", "migrate-drive", "pause", "resume"):
                assert not remote(state / "submit.sock", {"version": 1, "key": op,
                                  "operation": op, "preset": "drive"})["ok"]
            admin(env, "maintenance-off")
            assert admin(env, "drive-scan")["scheduled"]
            try:
                wait_for(lambda: fixture.records["object_get"] >= 2, timeout=30)
            except AssertionError as exc:
                raise AssertionError((panel(env), fixture.records, fixture.rejected)) from exc
            admin(env, "maintenance-on")
            wait_for(lambda: admin(env, "summary")["running"] == 0)
            assert sql.execute("SELECT count(*) FROM a7_knowledge.drive_provenance").fetchone() == (0,)
            assert sql.execute("SELECT count(*) FROM a7_knowledge.object_refs").fetchone() == (0,)
            assert list((state / "drive-staging").glob("*/*/prepared.json"))
            # Restart the runtime against the same volume, with R2 objects still present.
            process.kill()
            process.wait(timeout=5)
        sql.execute("DROP TRIGGER fail_fixture ON a7_knowledge.drive_provenance")
        with worker(env):
            wait_for(lambda: (state / "submit.sock").is_socket() and panel(env).get("healthy"))
            assert admin(env, "summary")["maintenance"]
            admin(env, "maintenance-off")

            def progress():
                status = panel(env).get("drive", {})
                return status if status.get("quarantined") == 3 and (
                    status.get("processed", 0) + status.get("duplicates", 0) == 5) else None

            try:
                first = wait_for(progress)
            except AssertionError as exc:
                raise AssertionError((panel(env), fixture.records, fixture.rejected)) from exc
            assert first["found"] == 9 and first["skipped"] == 1 and first["lastSync"] and first["partial"] >= 2, first
            assert first["duplicates"] == 1 and first["failed"] == 0, first
            assert fixture.records["media:retry"] == 2 and fixture.records["media:original"] == 1
            assert max(fixture.object_attempts.values()) >= 2
            assert fixture.records["list:" + ROOT] >= 2 and fixture.records["list:" + SUB] >= 1
            assert all(f"media:{name}" not in fixture.records for name in ("huge", "moved", "shortcut", "outside"))
            fixture.files["original"] = drive_file("original", version=2, data=raster("changed"))
            admin(env, "drive-scan")
            def changed():
                status = panel(env)["drive"]
                return status if status["processed"] == 5 else None

            final = wait_for(changed)
            assert final["found"] == 10 and final["duplicates"] == 1 and final["pending"] == 0, final
            admin(env, "pause")
            assert "paused" in admin(env, "drive-scan", expected=2)
            admin(env, "resume")
            assert not fixture.rejected, fixture.rejected
            assert not list((state / "drive-staging").glob("*/*/prepared.json"))
            assert sql.execute("SELECT count(*) FROM a7_knowledge.drive_observations").fetchone() == (5,)
            assert sql.execute("SELECT count(*) FROM a7_knowledge.drive_provenance").fetchone() == (6,)
            assert sql.execute("SELECT count(DISTINCT source_sha256) FROM a7_knowledge.drive_provenance "
                               "WHERE file_id IN ('clone','original') AND drive_version='1'").fetchone() == (1,)
            assert sql.execute("SELECT count(*) FROM a7_knowledge.drive_reviews").fetchone() == (0,)
            assert sql.execute("SELECT count(*) FROM a7_knowledge.drive_provenance "
                               "WHERE public.vector_dims(lexical_embedding) = 256").fetchone() == (6,)
            assert sql.execute("SELECT count(*) FROM a7_knowledge.drive_descriptors "
                               "WHERE public.vector_dims(embedding) = 36").fetchone()[0] >= 6
            assert sql.execute("SELECT count(*) FROM a7_knowledge.drive_observations "
                               "WHERE metadata->>'sequence' = 'encoded_timing' "
                               "AND (metadata #>> '{frames,1,durationMs}')::numeric = 70").fetchone() == (1,)
            kinds = {row[0] for row in sql.execute("SELECT DISTINCT kind FROM a7_knowledge.object_refs")}
            assert kinds == {"original", "mask", "crop", "texture", "svg", "geometry", "report"}, kinds
            for object_key, digest, size in sql.execute("SELECT object_key,object_sha256,byte_size "
                                                        "FROM a7_knowledge.object_refs"):
                raw = fixture.blobs[f"/{BUCKET}/{object_key}"]
                assert len(raw) == size and sha256(raw).hexdigest() == digest
            print(json.dumps({"drive": final, "objects": len(fixture.blobs),
                              "r2Readbacks": fixture.records["object_get"], "originRecords": 6,
                              "digestRecords": 5, "approved": 0}, sort_keys=True))
    server.shutdown()
    thread.join()


if __name__ == "__main__":
    main()
