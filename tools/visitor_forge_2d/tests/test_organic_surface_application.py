import unittest
import numpy as np
from visitor_forge_2d import organic_surface_application as app
from visitor_forge_2d import organic_surface_training as training


class OrganicApplicationTests(unittest.TestCase):
    def test_no_target_and_alpha(self):
        mask = np.array([[255, 0], [255, 255]], dtype=np.uint8)
        active = mask > 0
        normal = np.zeros((2, 2, 4), dtype=np.uint8)
        normal[active] = [128, 128, 255, 255]
        albedo = np.zeros((2, 2, 3), dtype=np.uint8)
        albedo[active] = [80, 100, 60]
        arrays = {"mask": mask, "normal": normal, "albedo": albedo,
                  "depth": np.zeros((2, 2), dtype=np.uint16),
                  "materials": active.astype(np.uint8)}
        recipe = {"schema": training.PROFILES["wood"][2],
                  "family": "branch_curved", "light": [0, 0, 1], "ambient": .3}
        model = {"schema": training.MODEL, "domain": "wood",
                 "datasetContractRevision": training.DATASET_REVISION,
                 "features": list(training.FEATURES), "ridge": training.RIDGE,
                 "coefficients": [[1, 0, 0, 0, 0, 0]] * 3,
                 "artApproved": False, "runtimePromotion": False}
        manifest = {"recipe": recipe, "recipeSha256": "recipe",
                    "maps": {k: {"sha256": k} for k in arrays}}
        report, images = app.apply(model, manifest, arrays)
        np.testing.assert_array_equal(images["candidate.png"][..., 3], mask)
        self.assertFalse(report["targetImageUsed"])
        self.assertFalse(report["runtimePromotion"])
        self.assertEqual(report["status"], "review_required")
        self.assertNotIn("image", arrays)
