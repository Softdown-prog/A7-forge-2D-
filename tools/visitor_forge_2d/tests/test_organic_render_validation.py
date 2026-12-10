import unittest
from visitor_forge_2d import organic_render_validation as v


class RenderValidationTests(unittest.TestCase):
    def test_rejected_rows_penalize_score(self):
        report=v.summarize([{"baselineIoU":.5,"learnedIoU":.9},
                            {"baselineIoU":.5,"learnedIoU":None}])
        self.assertEqual(report["rejected"],1)
        self.assertAlmostEqual(report["learnedMeanIoUAccepted"],.9)
        self.assertAlmostEqual(report["learnedMeanIoURejectionsZero"],.45)
        self.assertAlmostEqual(report["penalizedIoUGain"],-.05)

    def test_all_rejected(self):
        report=v.summarize([{"baselineIoU":.4,"learnedIoU":None}])
        self.assertIsNone(report["learnedMeanIoUAccepted"])
        self.assertEqual(report["learnedMeanIoURejectionsZero"],0)

    def test_reject_missing_families(self):
        spec={"schema":v.PRESET,"profile":"wood-v1",
              "perFamilyPerSeed":2,"forms":{}}
        with self.assertRaisesRegex(ValueError,"per family"):
            v.check_presets(spec,"wood-v1",96)
