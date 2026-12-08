"""Disposable PostgreSQL with real psycopg and a stubbed S3/R2 client."""

import hashlib
import io
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import uuid

from botocore.response import StreamingBody
from botocore.stub import Stubber
from visitor_forge_2d import knowledge_services as svc, reference_knowledge, semantic_knowledge

from a7_runtime.tasks import knowledge, search

bucket = "a7-forge-knowledge"
client, _ = svc.r2_client()
probe_id = uuid.UUID("12345678-1234-5678-1234-567812345678")
project = "probe_" + probe_id.hex
key = "v1/probes/" + project
body = ("A7 service probe " + project).encode()
params = {"Bucket": bucket, "Key": key}

with Stubber(client) as stub, patch.object(svc, "r2_client", return_value=(client, bucket)):
    stub.add_response("head_bucket", {}, {"Bucket": bucket})
    assert knowledge("check")["geometrySchema"] is True
    stub.add_response("put_object", {}, {**params, "Body": body, "ContentType": "application/octet-stream",
                      "IfNoneMatch": "*", "Metadata": {"sha256": hashlib.sha256(body).hexdigest()}})
    stub.add_response("get_object", {"Body": StreamingBody(io.BytesIO(body), len(body)), "ContentLength": len(body)}, params)
    stub.add_response("delete_object", {}, params)
    stub.add_client_error("head_object", service_error_code="404", http_status_code=404, expected_params=params)
    with patch.object(svc.uuid, "uuid4", return_value=probe_id):
        assert knowledge("smoke")["probeCleanupVerified"] is True
    stub.assert_no_pending_responses()

with svc.database() as conn:
    # Prove geometry privileges and vector dimension against the real extension.
    signature = "1" + "0" * 143
    source = "1" * 64
    records = [(source, "idle:0", 1, "characters", ["knight"], reference_knowledge.mask_geometry(signature))]
    reference_knowledge.store(conn, records)
    conn.rollback()
    row = {"contract": semantic_knowledge.CONTRACT, "projectId": "terrania", "knowledgeId": "test/knight",
           "category": "characters", "label": "cavaleiro", "tags": ["knight"], "sourceSha256": source,
           "evidence": {"fixture": True}, "geometry": None, "reviewStatus": "observed"}
    semantic_knowledge.store(conn, row)

with TemporaryDirectory() as directory:
    output = Path(directory)
    search({"preset": "terrania-db", "query": "cavaleiro", "limit": 1}, None, output)
    assert '"knowledgeId": "test/knight"' in (output / "matches.json").read_text()

print("PostgreSQL 18 + pgvector, separate roles, geometry insert, R2 check/smoke stub and DB search passed")
