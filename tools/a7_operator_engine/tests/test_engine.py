from copy import deepcopy
import json
import multiprocessing
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from tools.a7_execution_environment import attempts, supervisor
from tools.a7_execution_environment.workspace import canonical
from tools.a7_operator_engine import engine, journal, protocol, snapshot
from tools.a7_operator_engine.tests.fixture import DockerFixture, approve, prepare, worker


class OperatorTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "jobs"
        self.root.mkdir(mode=0o700)
        self.task = self.root / "pilot"
        self.source = self.root.parent / "source"
        self.plan = prepare(self.source, self._testMethodName.startswith("test_invalid_python"))
        self.cli = [sys.executable, "-B", "-m", "tools.a7_operator_engine"]

    def admit(self):
        self.grant = approve(self.plan)
        return engine.admit(self.root, canonical(self.plan), self.source, self.grant)

    def child(self, *args, expected=0):
        proc = multiprocessing.get_context("spawn").Process(target=worker,
                                                            args=(self.root, self.grant, *args))
        proc.start()
        proc.join(90)
        if proc.is_alive():
            proc.kill()
            proc.join()
        self.assertEqual(proc.exitcode, expected)

    def execute(self, fault=None, limit=None):
        self.transport = DockerFixture(self.root, fault)
        with patch.object(supervisor, "capture", self.transport):
            return engine.run(self.root, self.grant, max_steps=limit)

    def test_pilot_new_process_per_resume(self):
        plan_file, grant_file = self.root.parent / "plan", self.root.parent / "grant"
        self.grant = approve(self.plan)
        plan_file.write_bytes(canonical(self.plan))
        grant_file.write_bytes(canonical(self.grant))
        result = subprocess.check_output([*self.cli, "admit", self.root, plan_file, self.source,
                                          "--grant", grant_file])
        self.assertEqual(json.loads(result)["state"], "ready")
        self.child(2)
        paused = journal.status(self.root, "pilot")
        self.assertEqual((paused["state"], paused["completed"]), ("paused", 2))
        self.child()
        data = json.loads(subprocess.check_output([*self.cli, "status", self.root, "pilot"]))
        self.assertEqual((data["state"], data["completed"], data["receipts"]), ("completed", 5, 5))
        self.assertEqual(data["measured_attempts"], 5)
        self.assertFalse(data["training_verified"])
        self.assertEqual(self.execute(), data)
        self.assertEqual(self.transport.calls, [])
        self.assertEqual(self.admit(), data)
        rows = journal.page(self.root, "pilot", "runs")
        self.assertEqual([r["tool"] for r in rows], self.plan["permissions"])
        self.assertTrue(all(r["review"] == "quarantined" for r in rows))
        self.assertEqual(len({r["token"] for r in rows}), 5)
        page = journal.page(self.root, "pilot", limit=2)
        self.assertEqual(journal.page(self.root, "pilot", after=page[-1]["cursor"])[0]["cursor"], 3)

    def test_invalid_python_requires_decision(self):
        self.admit()
        data = self.execute()
        self.assertEqual((data["state"], data["reason"]), ("decision_required", "syntax_failed"))
        self.assertEqual(data["completed"], 1)
        self.assertEqual(data["steps"]["pending"], 3)
        row = journal.page(self.root, "pilot", "runs")[-1]
        ws = engine._open(self.root, self.grant)
        raw = ws.read("evidence", "a7-check-" + row["token"] + ".result.json", row["receipt_sha256"])
        diag = json.loads(raw)["supervisor"]["diagnostics"]
        self.assertEqual(diag["schema"], "A7_EXECUTION_DIAGNOSTICS_V1")
        self.assertEqual(diag["items"], [{"code": "SyntaxError", "category": "syntax",
                                        "path": "main.py", "line": 1, "column": None,
                                        "stream": "stderr"}])
        self.assertFalse(diag["complete"])
        self.assertEqual(self.execute(), data)
        self.assertFalse(self.transport.calls)

    def test_typescript_diagnostic_receipt(self):
        # The administrator separately approves the modified snapshot.
        (self.source / "main.ts").write_text("const n: number = 'bad';\n")
        self.plan["snapshot_sha256"] = snapshot.snapshot(self.source)
        self.admit()
        data = self.execute()
        self.assertEqual((data["state"], data["reason"]), ("decision_required", "type_check_failed"))
        row = journal.page(self.root, "pilot", "runs")[-1]
        ws = engine._open(self.root, self.grant)
        raw = ws.read("evidence", "a7-check-" + row["token"] + ".result.json", row["receipt_sha256"])
        diag = json.loads(raw)["supervisor"]["diagnostics"]
        self.assertEqual(diag["items"][0]["code"], "TS2322")
        self.assertEqual(diag["items"][0]["path"], "main.ts")
        self.assertEqual(self.execute(), data)
        self.assertFalse(self.transport.calls)

    def test_invalid_python_diagnostic_lookup(self):
        from tools.a7_operator_engine import diagnostic_query
        self.admit()
        self.execute()
        row = journal.page(self.root, "pilot", "runs")[-1]
        before = journal.status(self.root, "pilot")
        grant_file = self.root.parent / "grant"
        grant_file.write_bytes(canonical(self.grant))
        with patch.object(supervisor, "capture", side_effect=AssertionError("no dispatch")):
            result = diagnostic_query.get(self.root, self.grant, row["seq"], row["receipt_sha256"])
        output = subprocess.check_output([*self.cli, "diagnostic", self.root, "--grant", grant_file,
                                          "--run", str(row["seq"]), "--receipt-sha256", row["receipt_sha256"]])
        self.assertEqual(json.loads(output), result)
        self.assertEqual(result["status"], "observed")
        self.assertEqual(result["diagnostics"]["items"][0]["code"], "SyntaxError")
        self.assertFalse(result["patch_authorized"])
        self.assertEqual(journal.status(self.root, "pilot"), before)
        with self.assertRaises(ValueError):
            diagnostic_query.get(self.root, self.grant, row["seq"], "0" * 64)
        (self.task / "work/main.py").write_text("pass\n")
        with self.assertRaises(ValueError):
            diagnostic_query.get(self.root, self.grant, row["seq"], row["receipt_sha256"])

    def test_invalid_python_diagnostic_tampered_receipt(self):
        from tools.a7_operator_engine import diagnostic_query
        self.admit()
        self.execute()
        row = journal.page(self.root, "pilot", "runs")[-1]
        receipt = self.task / "evidence" / ("a7-check-" + row["token"] + ".result.json")
        doc = json.loads(receipt.read_bytes())
        doc["supervisor"]["diagnostics"]["items"][0]["line"] = 9
        receipt.write_bytes(canonical(doc))
        with self.assertRaises(ValueError):
            diagnostic_query.get(self.root, self.grant, row["seq"], row["receipt_sha256"])

    def test_repair_candidate_private_artifact(self):
        from tools.a7_operator_engine import repair_workspace
        original = b"def f()\n    return 1\n"
        (self.source / "main.py").write_bytes(original)
        self.plan["snapshot_sha256"] = snapshot.snapshot(self.source)
        self.admit()
        self.assertEqual(self.execute()["state"], "decision_required")
        row = journal.page(self.root, "pilot", "runs")[-1]
        args = self.root, self.grant, row["seq"], row["receipt_sha256"]
        before = journal.status(self.root, "pilot")
        grant_file = self.root.parent / "grant"
        grant_file.write_bytes(canonical(self.grant))
        cli_args = [self.root, "--grant", grant_file, "--run", str(row["seq"]),
                    "--receipt-sha256", row["receipt_sha256"]]
        preview = repair_workspace.preview(*args)
        self.assertEqual(json.loads(subprocess.check_output(
            [*self.cli, "repair-preview", *cli_args])), preview)
        self.assertEqual(preview["proposal"]["status"], "proposed")
        self.assertTrue(preview["proposal"]["snapshot_verified"])
        with self.assertRaises(ValueError):
            repair_workspace.stage(*args, {})
        grant = dict(schema=repair_workspace.GRANT, task_id=self.grant["task_id"],
                     plan_sha256=self.grant["plan_sha256"],
                     snapshot_sha256=self.plan["snapshot_sha256"],
                     receipt_sha256=row["receipt_sha256"],
                     proposal_sha256=preview["proposal_sha256"])
        repair_grant = self.root.parent / "repair-grant"
        repair_grant.write_bytes(canonical(grant))
        with patch.object(supervisor, "capture", side_effect=AssertionError("no dispatch")):
            result = repair_workspace.stage(*args, grant)
        self.assertEqual(json.loads(subprocess.check_output(
            [*self.cli, "repair-stage", *cli_args, "--repair-grant", repair_grant])), result)
        artifact = result["artifact"]
        ws = engine._open(self.root, self.grant)
        changed = ws.read("outputs", artifact["name"], artifact["sha256"])
        self.assertEqual(changed, b"def f():\n    return 1\n")
        compile(changed, "main.py", "exec")
        self.assertEqual((self.task / "work/main.py").read_bytes(), original)
        self.assertEqual(snapshot.snapshot(self.task / "work"), self.plan["snapshot_sha256"])
        from tools.a7_operator_engine import repair_tree
        tree_grant = dict(grant, schema=repair_tree.GRANT, artifact_sha256=artifact["sha256"])
        tree_file = self.root.parent / "tree-grant"
        tree_file.write_bytes(canonical(tree_grant))
        with patch.object(supervisor, "capture", side_effect=AssertionError("no dispatch")):
            tree_result = repair_tree.materialize(*args, tree_grant)
        self.assertEqual(json.loads(subprocess.check_output(
            [*self.cli, "repair-tree", *cli_args, "--tree-grant", tree_file])), tree_result)
        tree = self.task / "outputs" / tree_result["tree"]["name"]
        self.assertEqual(snapshot.snapshot(tree), tree_result["candidate_snapshot_sha256"])
        self.assertEqual((tree / "main.py").read_bytes(), changed)
        self.assertEqual(tree_result["changed_paths"], ["main.py"])
        from tools.a7_operator_engine import repair_evaluation
        candidate_plan = dict(self.plan, task_id="candidate",
                              snapshot_sha256=tree_result["candidate_snapshot_sha256"])
        candidate_grant = approve(candidate_plan)
        engine.admit(self.root, canonical(candidate_plan), tree, candidate_grant)
        candidate_transport = DockerFixture(self.root, task_id=candidate_plan["task_id"])
        with patch.object(supervisor, "capture", candidate_transport):
            candidate_status = engine.run(self.root, candidate_grant)
        self.assertEqual(candidate_transport.work, self.root / "candidate/work")
        self.assertEqual(candidate_transport.calls, ["git", "python3", "node", "tsc", "g++"])
        self.assertEqual(candidate_status["state"], "completed")
        candidate_row = journal.page(self.root, "candidate", "runs")[-1]
        pair_args = (*args, candidate_grant, candidate_row["seq"],
                     candidate_row["receipt_sha256"], tree_result["receipt"]["sha256"])
        with patch.object(supervisor, "capture", side_effect=AssertionError("no dispatch")):
            comparison = repair_evaluation.compare_tasks(*pair_args)
        self.assertEqual(comparison["status"], "improved_partial_coverage")
        self.assertTrue(comparison["target_check_resolved"])
        self.assertFalse(comparison["full_pair_coverage"])
        self.assertFalse(comparison["correction_verified"])
        from tools.a7_operator_engine import repair_memory
        from tools.a7_execution_environment.workspace import digest
        memory_grant = dict(schema=repair_memory.GRANT, action="archive", task_id="pilot",
                            comparison_sha256=digest(canonical(comparison)))
        with patch.object(supervisor, "capture", side_effect=AssertionError("no dispatch")):
            archived = repair_memory.archive(*pair_args, memory_grant)
            self.assertEqual(archived, repair_memory.archive(*pair_args, memory_grant))
            experience_sha = archived["artifact"]["sha256"]
            self.assertEqual(archived["experience"]["initial_review"], "quarantined")
            review_grant = dict(schema=repair_memory.GRANT, action="review", task_id="pilot",
                                experience_sha256=experience_sha, reviewer="admin",
                                decision="reviewed_for_analysis")
            reviewed = repair_memory.review(*pair_args, experience_sha, review_grant)
            self.assertFalse(reviewed["review"]["training_approved"])
            from tools.a7_operator_engine import repair_recall
            query = dict(tool="python.syntax", diagnostic_code="SyntaxError",
                         rule="python.simple_def_missing_colon.v1", limit=10)
            source = dict(zip(repair_recall.SOURCE_FIELDS, (*pair_args[1:], experience_sha)))
            recalled = repair_recall.recall(self.root, query, [source, source])
            self.assertEqual(recalled["matched_count"], 1)
            self.assertEqual(recalled["matches"][0]["outcome"], "improved_partial_coverage")
            self.assertFalse(recalled["matches"][0]["reuse_authorized"])
            repair_memory.review(*pair_args, experience_sha, dict(review_grant, decision="rejected"))
            self.assertEqual(repair_recall.recall(self.root, query, [source])["excluded"]["rejected"], 1)
        self.assertEqual(journal.status(self.root, "candidate"), candidate_status)
        with self.assertRaises(ValueError):
            repair_evaluation.compare_tasks(*pair_args[:-1], "0" * 64)
        self.assertEqual(snapshot.snapshot(self.task / "work"), self.plan["snapshot_sha256"])
        self.assertEqual(journal.status(self.root, "pilot"), before)

    def test_invalid_python_fail_policy(self):
        self.plan["execution"]["on_failure"] = "failed"
        self.admit()
        data = self.execute()
        self.assertEqual((data["state"], data["attempts"]), ("failed", 2))

    def test_invalid_plans(self):
        for change in [
            lambda p: p["steps"][0].update(depends_on=["cpp"]),
            lambda p: p["steps"][1].update(depends_on=["absent"]),
            lambda p: p["steps"][0].update(tool="git.push"),
            lambda p: p["steps"][1].update(parameters={"files": ["../a.py"]}),
            lambda p: p["steps"][1].update(parameters={"files": ["a.js"]}),
            lambda p: p["steps"][1].update(id="cpp"),
            lambda p: p["steps"][1].update(accept="always"),
            lambda p: p.update(publication="automatic"),
            lambda p: p["resources"].update(cpus=True),
            lambda p: p["execution"].update(max_attempts=False),
            lambda p: p.update(grant={}),
        ]:
            plan = deepcopy(self.plan)
            change(plan)
            with self.subTest(change=change), self.assertRaises(ValueError):
                protocol.validate(canonical(plan))
        with self.assertRaises(ValueError):
            protocol.validate(b'{"task_id":"override",' + canonical(self.plan)[1:])
        self.assertFalse(self.task.exists())

    def test_grant_checked_on_restart(self):
        self.admit()
        for change in [dict(tools=[]), dict(image_id="sha256:" + "c"*64),
                       dict(limits=dict(self.grant["limits"], pids=2)),
                       dict(max_attempts=1), dict(revision="f"*40)]:
            with self.subTest(change=change), self.assertRaises(ValueError):
                engine.run(self.root, dict(self.grant, **change))
        self.assertEqual(journal.status(self.root, "pilot")["attempts"], 0)

    def test_identity_and_hash(self):
        self.admit()
        self.plan["objective"] = "changed"
        with self.assertRaises(ValueError):
            self.admit()

    def test_reordered_dag(self):
        self.plan["steps"].reverse()
        self.admit()
        self.execute(limit=2)
        self.assertEqual(self.transport.calls, ["git", "python3"])

    def test_revision_mismatch(self):
        self.plan["revision"] = "c" * 40
        self.admit()
        self.assertEqual(self.execute()["reason"], "revision_mismatch")
        self.assertEqual(self.transport.calls, ["git"])

    def test_busy_and_cancel_during_tool(self):
        self.admit()
        transport = DockerFixture(self.root)
        def capture(argv, *args):
            if argv[5] == "start":
                with self.assertRaises(attempts.Busy):
                    engine.run(self.root, self.grant)
                output = subprocess.check_output([*self.cli, "cancel", self.root, "pilot"])
                self.assertEqual(json.loads(output)["cancel_requested"], 1)
            return transport(argv, *args)
        with patch.object(supervisor, "capture", capture):
            result = engine.run(self.root, self.grant)
        self.assertEqual((result["state"], result["completed"]), ("cancelled", 1))
        self.assertEqual(self.execute(), result)
        self.assertFalse(self.transport.calls)

    def test_pause_cancel(self):
        self.admit()
        self.execute(limit=1)
        journal.cancel(self.root, "pilot")
        self.assertEqual(self.execute()["state"], "cancelled")
        self.assertFalse(self.transport.calls)

    def test_timeout_bounded_across_restart(self):
        self.plan["execution"]["max_attempts"] = 3
        self.admit()
        self.assertEqual(self.execute("timeout", 1)["state"], "paused")
        data = self.execute("timeout")
        self.assertEqual((data["state"], data["attempts"]), ("decision_required", 2))

    def test_cleanup_uncertain(self):
        self.admit()
        self.assertEqual(self.execute("cleanup")["state"], "reconciliation_required")
        self.assertEqual(self.execute()["attempts"], 1)
        self.assertFalse(self.transport.calls)

    def test_exit_with_open_intent(self):
        self.admit()
        self.child(None, "creation", expected=71)
        self.assertEqual(self.execute()["state"], "reconciliation_required")
        self.assertFalse(self.transport.calls)

    def test_exit_after_result_before_pin(self):
        self.admit()
        self.child(None, "lost", expected=73)
        self.assertEqual(self.execute()["state"], "reconciliation_required")
        self.assertFalse(self.transport.calls)

    def test_exit_after_pin_recovers_validation(self):
        self.admit()
        self.child(None, "pinned", expected=72)
        self.assertEqual(journal.status(self.root, "pilot")["state"], "validating")
        result = self.execute(limit=1)
        self.assertEqual((result["completed"], result["attempts"]), (2, 2))
        self.assertEqual(self.transport.calls, ["python3"])

    def test_tampered_receipt(self):
        self.admit()
        self.execute(limit=1)
        path = next((self.task / "evidence").glob("*.result.json"))
        doc = json.loads(path.read_bytes())
        doc["exit_code"] = 1
        path.write_bytes(canonical(doc))
        self.assertEqual(self.execute()["state"], "reconciliation_required")
        self.assertFalse(self.transport.calls)

    def test_tampered_plan(self):
        self.admit()
        (self.task / "inputs/plan.json").write_bytes(b"{}")
        self.assertEqual(self.execute()["state"], "reconciliation_required")
        self.assertFalse(self.transport.calls)

    def test_snapshot_drift(self):
        self.admit()
        (self.task / "work/main.py").write_text("pass")
        self.assertEqual(self.execute()["state"], "reconciliation_required")
        self.assertFalse(self.transport.calls)

    def test_unsafe_entry(self):
        os.symlink("/dev/null", self.source / "link")
        with self.assertRaises(ValueError):
            snapshot.snapshot(self.source)

    def test_operational_review_and_dedup(self):
        from tools.a7_operator_engine import memory
        self.plan["steps"] = self.plan["steps"][:1] + [
            dict(self.plan["steps"][0], id="verify", depends_on=["revision"])]
        self.plan["permissions"] = ["git.head"]
        self.admit()
        self.assertEqual(self.execute()["state"], "completed")
        query = self.root, ["pilot"], "git.head", "accepted"
        self.assertEqual(memory.recall(*query), [])
        with self.assertRaises(ValueError):
            memory.review(self.root, self.grant, 1, "0"*64, "admin", "approved")
        rows = journal.page(self.root, "pilot", "runs")
        for row in rows:
            memory.review(self.root, self.grant, row["seq"], row["receipt_sha256"],
                          "admin", "approved")
        self.assertEqual(len(memory.recall(*query)), 1)
        self.assertEqual(len(journal.page(self.root, "pilot", "reviews")), 2)
        for row in rows:
            memory.review(self.root, self.grant, row["seq"], row["receipt_sha256"],
                          "admin", "rejected")
        self.assertEqual(memory.recall(*query), [])

    def test_lease_blocks_other_process(self):
        self.admit()
        with attempts.lease(engine._open(self.root, self.grant)):
            grant_file = self.root.parent / "grant"
            grant_file.write_bytes(canonical(self.grant))
            proc = subprocess.run([*self.cli, "run", self.root, "--grant", grant_file],
                                  capture_output=True, timeout=5)
        self.assertEqual(proc.returncode, 2)
        self.assertIn(b"Busy", proc.stderr)
        self.assertEqual(journal.status(self.root, "pilot")["attempts"], 0)

    def test_sandbox_session_expires(self):
        self.admit()
        with supervisor.session(engine._open(self.root, self.grant)) as (_, dispatch):
            pass
        with self.assertRaises(supervisor.Blocked):
            dispatch({}, None)

    def test_probe_does_not_grant_tools(self):
        catalog = protocol.capabilities()
        self.assertEqual(set(catalog), set(self.plan["permissions"]))
        self.assertTrue(all(t["status"] == "unobserved" for t in catalog.values()))
        catalog = protocol.capabilities({"schema": "A7_EXECUTION_CAPABILITIES_V1", "tools": [
            {"tool": "python3", "version": "3.13", "status": "available"}]})
        self.assertEqual(catalog["python.syntax"]["version"], "3.13")
        self.assertEqual(catalog["cpp.syntax"]["status"], "unobserved")

    def test_missing_input_does_not_allocate(self):
        self.plan["steps"][1]["parameters"]["files"] = ["missing.py"]
        with self.assertRaises(ValueError):
            self.admit()
        self.assertFalse(self.task.exists())

    def test_forged_response_before_pinning(self):
        self.admit()
        real_pin = engine._pin
        def corrupt(db, name, token, response, elapsed):
            response["outcome"] = "check_passed"
            real_pin(db, name, token, response, elapsed)
        with patch.object(engine, "_pin", corrupt):
            result = self.execute()
        self.assertEqual((result["state"], result["reason"]),
                         ("reconciliation_required", "response_integrity"))
        self.assertEqual(self.execute()["completed"], 0)
        self.assertFalse(self.transport.calls)

    def test_timeout_then_success_records_both(self):
        self.admit()
        self.execute("timeout", 1)
        result = self.execute(limit=1)
        self.assertEqual((result["completed"], result["attempts"]), (1, 2))
        self.assertEqual([r["classification"] for r in journal.page(self.root, "pilot", "runs")],
                         ["timed_out", "accepted"])

    def test_no_image_is_not_an_unknown_side_effect(self):
        self.admit()
        with patch.object(supervisor, "capture", side_effect=FileNotFoundError) as capture:
            result = engine.run(self.root, self.grant)
            self.assertEqual(capture.call_count, 1)
        self.assertEqual((result["state"], result["reason"], result["receipts"]),
                         ("decision_required", "image_unavailable", 0))
        self.assertEqual(self.execute(), result)
        self.assertFalse(self.transport.calls)
