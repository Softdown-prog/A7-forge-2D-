"""Lua tests execute only authored synthetic fixtures; never project input."""
from collections import Counter
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
import unittest

from tools.a7_code_learning import corpus, dataset_forge as forge, dataset_lua, pilot
from tools.a7_code_learning.languages import diagnostic, PROFILES
from tools.a7_code_learning.validation import command
from tools.a7_execution_environment.workspace import canonical, digest
from .test_dataset_forge import REV, APPROVAL


class LocalFixture:
    def check(self, language, sources, *, test=None):
        name, source = next(iter(sources.items()))
        with TemporaryDirectory() as folder:
            Path(folder, name).write_text(source + ("\n" + test if test else ""), encoding="utf8")
            args = command(language, [name], behavior=test is not None)
            args[0] = Path(args[0]).name
            result = subprocess.run(args, cwd=folder, capture_output=True, timeout=10)
        output = result.stdout + result.stderr
        return dict(passed=result.returncode == 0, exit_code=result.returncode,
                    reason="completed", removed=True, image="local-test-only",
                    diagnostic=diagnostic(language, output.decode(errors="replace")),
                    output_sha256=digest(output))


HAS_LUA = shutil.which("lua5.4") and shutil.which("luac5.4")


class LuaTests(unittest.TestCase):
    def test_capacity_and_split(self):
        rows = list(forge.programs(560, "lua"))
        self.assertEqual(len(rows), 3360)
        self.assertEqual(len({s for p in rows for s in (p.clean, p.syntax, p.logic)}), 10080)
        self.assertEqual(Counter(p.split for p in rows), dict(train=1120, validation=1120, test=1120))
        self.assertEqual(len({p.family for p in rows}), 6)
        self.assertEqual(rows, list(forge.programs(560, "lua")))
        self.assertTrue(all(p.test not in p.clean and p.test not in p.logic for p in rows))
        for bad in (0, -1, True, 100001):
            with self.assertRaises(ValueError):
                list(dataset_lua.programs(bad))

    def test_registration(self):
        self.assertEqual(PROFILES["lua"][:2], ("lua", "lua.syntax"))
        self.assertIn("lua", forge.PROFILES_FORGE)
        db = corpus.Corpus(":memory:")
        self.addCleanup(db.db.close)
        db.ingest(pilot.fixtures(["lua"]), pilot.LICENSES)
        self.assertEqual([db.manifest()[s]["count"] for s in corpus.SPLITS], [2, 2, 2])

    def test_commands(self):
        self.assertEqual(command("lua", ["sample.lua"]),
                         ["/usr/bin/luac5.4", "-p", "./sample.lua"])
        self.assertEqual(command("lua", ["sample.lua"], behavior=True),
                         ["/usr/bin/lua5.4", "-E", "./sample.lua"])
        for files in (["../sample.lua"], ["sample.sh"], ["a.lua", "b.lua"]):
            for behavior in (False, True):
                with self.assertRaises(ValueError):
                    command("lua", files, behavior=behavior)

    def test_reject_unobserved_logic(self):
        class Failure:
            def check(self, *args, **kwargs):
                return dict(passed=False, exit_code=1, reason="completed", removed=True)
        p = next(forge.programs(1, "lua"))
        with self.assertRaisesRegex(ValueError, "oracle"):
            forge._check(Failure(), p, p.logic, behavior=True, passed=False)

    @unittest.skipUnless(HAS_LUA, "Lua 5.4 tools absent; not homologated")
    def test_real_lua(self):
        fixture = LocalFixture()
        for p in forge.programs(560, "lua"):
            if p.index not in (0, 279, 559):
                continue
            with self.subTest(family=p.family, index=p.index):
                checks = [(p.clean, None), (p.clean, p.test), (p.syntax, None),
                          (p.logic, None), (p.logic, p.test)]
                reports = [fixture.check("lua", {"sample.lua": src}, test=test)
                           for src, test in checks]
                self.assertEqual([r["passed"] for r in reports], [True, True, False, True, False])
                self.assertEqual(reports[2]["diagnostic"], "<name>")
                self.assertEqual(reports[4]["exit_code"], 42)

    @unittest.skipUnless(HAS_LUA, "Lua 5.4 tools absent; not homologated")
    def test_export(self):
        with TemporaryDirectory() as folder:
            out = Path(folder)/"batch"
            manifest = forge.export(out, LocalFixture(), 1, REV, APPROVAL, profile="lua")["manifest"]
            self.assertEqual([manifest["splits"][s]["count"] for s in corpus.SPLITS], [6, 6, 6])
            self.assertFalse(manifest["training_started"] or manifest["promoted"])
            rows = [corpus.decode(x) for x in (out/"samples.jsonl").read_bytes().splitlines()]
            proofs = [corpus.decode(x) for x in (out/"evidence.jsonl").read_bytes().splitlines()]
            self.assertEqual(len(rows), len(proofs))
            self.assertEqual(len(rows), 18)
            for row, proof in zip(rows, proofs):
                self.assertEqual(row["validation"]["evidence"], digest(canonical(proof)))
                self.assertEqual(row["inputs"], ["source"])
                self.assertNotIn(proof["test"], corpus.inputs(row)[0][1])
            self.assertEqual(manifest["samples_sha256"], digest((out/"samples.jsonl").read_bytes()))
