from collections import Counter
import json
from pathlib import Path
import tempfile
import unittest

from tools.a7_operator_engine import npc_dataset as data


class OperationalDatasetTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.path = self.root / "corpus"

    def test_distribution_and_separation(self):
        rows = list(data.records())
        self.assertEqual(Counter(r["split"] for r in rows),
                         dict(train=3264, validation=544, test=544, transfer=544))
        self.assertEqual(len({data.features(r["observation"]) for r in rows}), len(rows))
        messages = {}
        for row in rows:
            obs = row["observation"]
            self.assertEqual(set(obs), {"action", "phase", "message", *data.FLAGS})
            self.assertEqual(messages.setdefault(obs["message"], row["split"]), row["split"])
        self.assertEqual(len(messages), 72)

    def test_recovery_eligibility(self):
        count = 0
        for row in data.records():
            target, obs = row["target"], row["observation"]
            if target["recovery"] == "request_reinspection":
                self.assertEqual(obs["action"], "inspect")
                self.assertIn(target["code"], {"source_changed", "missing_or_unsafe"})
                self.assertTrue(all(obs[k] for k in data.FLAGS))
                count += 1
        self.assertEqual(count, 18)

    def test_determinism_and_no_overwrite(self):
        first = data.generate(self.path)
        self.assertEqual(first, data.generate(self.root / "copy"))
        self.assertEqual(first["distinctVectors"], 4896)
        with self.assertRaises(FileExistsError):
            data.generate(self.path)

    def test_altered_label_with_updated_checksum(self):
        report = data.generate(self.path)
        path = self.path / "train.jsonl"
        raw = path.read_bytes().replace(b"inspect_checkout", b"human_review", 1)
        path.write_bytes(raw)
        report["sha256"]["train"] = data.sha256(raw).hexdigest()
        (self.path / "manifest.json").write_text(json.dumps(report))
        with self.assertRaises(ValueError):
            data.load(self.path)

    def test_cpu_benchmark(self):
        data.generate(self.path)
        result = data.benchmark(self.path)
        self.assertEqual(set(result), {*data.TARGETS, "recovery_balanced"})
        for scores in result.values():
            for split in data.SPLITS[1:]:
                matrix = scores[split]["confusion"]
                self.assertEqual(sum(sum(row.values()) for row in matrix.values()), 544)
                self.assertEqual(sum(row[k] for k, row in matrix.items()), scores[split]["correct"])
