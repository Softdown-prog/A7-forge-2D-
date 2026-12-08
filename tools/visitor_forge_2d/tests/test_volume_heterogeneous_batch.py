import json
import pytest
from visitor_forge_2d.volume_worker import execute, capabilities, main
from test_volume_workers import request


def batch(jobs, workers=2):
    return {"contract": "A7_WORKER_BATCH_V1", "workers": workers, "jobs": jobs}


def job(i, operation="inspect"):
    value = request(operation)
    value["recipe"]["parts"][0]["radii"][0] += i / 100
    return {"id": f"item-{i}", "request": value}


def test_82_distinct_requests_and_failure_isolation(tmp_path):
    jobs = [job(i) for i in range(82)]
    jobs[17]["request"]["recipe"]["parts"][0]["kind"] = "unsupported-test"
    result = execute(batch(jobs), tmp_path / "batch")
    assert result["submitted"] == 82
    assert result["succeeded"] == 81 and result["failed"] == 1
    assert [r["id"] for r in result["items"]] == [j["id"] for j in jobs]
    assert result["items"][17]["status"] == "error"
    assert len({r["result"]["requestSha256"] for r in result["items"] if r["status"] == "ok"}) == 81
    assert json.loads((tmp_path / "batch/batch-report.json").read_text()) == result


def test_render_and_inspect_in_one_batch(tmp_path):
    jobs = [job(0, "render"), job(1)]
    result = execute(batch(jobs), tmp_path / "batch")
    assert result["failed"] == 0
    assert (tmp_path / "batch/items/item-0/south.png").is_file()
    assert not (tmp_path / "batch/items/item-1").exists()
    assert result["items"][0]["result"] == execute(jobs[0]["request"], tmp_path / "single")
    with pytest.raises(ValueError):
        execute(batch(jobs), tmp_path / "batch")


@pytest.mark.parametrize("bad_id", ["../escape", "A", "con", "item-0"])
def test_reject_unsafe_or_duplicate_id(tmp_path, bad_id):
    jobs = [job(0), job(1)]
    jobs[1]["id"] = bad_id
    with pytest.raises(ValueError):
        execute(batch(jobs), tmp_path / "batch")
    assert not (tmp_path / "batch").exists()


def test_cli_reports_partial_failure(tmp_path, monkeypatch, capsys):
    jobs = [job(0), {"id": "bad", "request": {}}]
    path = tmp_path / "request.json"
    path.write_text(json.dumps(batch(jobs, 1)))
    monkeypatch.setattr("sys.argv", ["volume_worker", "execute", "--request", str(path),
                                   "--output", str(tmp_path / "out")])
    assert main() == 1
    assert json.loads(capsys.readouterr().out)["failed"] == 1
    assert capabilities()["heterogeneousBatch"]["maxJobs"] >= 82
