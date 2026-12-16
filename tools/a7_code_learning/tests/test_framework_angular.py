"""Angular fixture integrity and optional tests with a real pinned compiler."""
from collections import Counter
from itertools import combinations
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

from tools.a7_code_learning import corpus, dataset_angular


ANGULAR_MODULES = os.environ.get("A7_ANGULAR_NODE_MODULES")


class TestAngularDataset(unittest.TestCase):
    def test_generation_is_deterministic_and_split_by_family(self):
        records = list(dataset_angular.programs(4))
        self.assertEqual(records, list(dataset_angular.programs(4)))
        self.assertEqual(Counter(r.split for r in records), {"train": 8, "validation": 8, "test": 8})
        self.assertEqual(len({r.clean for r in records}), len(records))
        for r in records:
            self.assertEqual(r.language, "typescript")
            self.assertNotEqual(r.logic, r.clean)
            self.assertNotEqual(r.syntax, r.clean)
            self.assertIn("from '@angular/core'", r.clean)
            self.assertNotIn("A7_ORACLE_MISMATCH", r.clean)
            self.assertIn("A7_ORACLE_MISMATCH", r.test)
        representative = [r for r in records if r.index == 0]
        for left, right in combinations(representative, 2):
            if left.split != right.split:
                for a in (left.clean, left.syntax, left.logic):
                    for b in (right.clean, right.syntax, right.logic):
                        sa, sb = (corpus.shingles("typescript", x) for x in (a, b))
                        self.assertLess(len(sa & sb) / len(sa | sb), 0.8)

    @unittest.skipUnless(ANGULAR_MODULES, "set A7_ANGULAR_NODE_MODULES to reviewed node_modules")
    def test_actual_angular_compiler_and_runtime(self):
        dependencies = Path(ANGULAR_MODULES).resolve()
        ngc = dependencies / "@angular/compiler-cli/bundles/src/bin/ngc.js"
        with tempfile.TemporaryDirectory(prefix="a7-test-angular-") as tmp:
            root = Path(tmp)
            (root / "node_modules").symlink_to(dependencies, target_is_directory=True)
            (root / "package.json").write_text('{"type":"module"}', encoding="utf-8")
            (root / "tsconfig.json").write_text(json.dumps({
                "files": ["sample.ts"],
                "compilerOptions": {"strict": True, "target": "ES2022", "module": "NodeNext",
                                    "types": [], "experimentalDecorators": True,
                                    "skipLibCheck": True, "outDir": "out"},
                "angularCompilerOptions": {"strictTemplates": True},
            }), encoding="utf-8")
            for p in dataset_angular.programs(1):
                for category in ("clean", "logic", "syntax"):
                    with self.subTest(family=p.family, category=category):
                        source = getattr(p, category)
                        if category != "syntax":
                            source += "\n" + p.test
                        (root / "sample.ts").write_text(source, encoding="utf-8")
                        compile_result = subprocess.run(
                            ["node", str(ngc), "-p", "tsconfig.json"],
                            capture_output=True, cwd=root, text=True, timeout=45,
                        )
                        if category == "syntax":
                            self.assertNotEqual(compile_result.returncode, 0)
                            code = "NG5002" if p.family == "angular-tracked-list" else "TS1005"
                            self.assertIn(code, compile_result.stdout + compile_result.stderr)
                            continue
                        self.assertEqual(compile_result.returncode, 0,
                                         compile_result.stdout + compile_result.stderr)
                        result = subprocess.run(["node", "out/sample.js"], capture_output=True,
                                                cwd=root, text=True, timeout=20)
                        if category == "clean":
                            self.assertEqual(result.returncode, 0, result.stderr)
                        else:
                            self.assertEqual(result.returncode, 1, result.stderr)
                            self.assertIn("Error: A7_ORACLE_MISMATCH", result.stderr)
