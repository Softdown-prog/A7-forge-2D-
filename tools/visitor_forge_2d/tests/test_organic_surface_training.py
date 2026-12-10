"""Synthetic contract cases; no Dataset checkout or real training required."""
import unittest
from unittest.mock import patch

import numpy as np
from visitor_forge_2d import organic_surface_training as trainer


def sample(key, family, schema):
    mask = np.array([[255, 0], [255, 255]], dtype=np.uint8)
    active = mask > 0
    normal = np.zeros((2, 2, 4), dtype=np.uint8)
    normal[active] = [128, 128, 255, 255]
    albedo = np.zeros((2, 2, 3), dtype=np.uint8)
    albedo[active] = [100, 140, 80]
    image = np.zeros((2, 2, 4), dtype=np.uint8)
    image[active] = [100, 140, 80, 255]
    recipe = {"schema": schema, "family": family, "light": [0, 0, 1], "ambient": .3}
    arrays = {"mask": mask, "normal": normal, "albedo": albedo,
              "materials": active.astype(np.uint8), "depth": np.zeros((2, 2), np.uint16),
              "image": image}
    return key, "raster-" + key, family, recipe, arrays


class OrganicTrainingTests(unittest.TestCase):
    def test_fit_predict_validation(self):
        schema = trainer.PROFILES["wood"][2]
        a = sample("a", "branch_curved", schema)
        b = sample("b", "stump_radial", schema)
        v = sample("v", "log_cut", schema)
        with patch.object(trainer, "batch_rows", return_value=iter([a, b])) as rows:
            model = trainer.fit("batch", "sha", "wood")
            rows.assert_called_once_with("batch", "sha", "wood", "train")
        maps = {k: x for k, x in v[4].items() if k != "image"}
        prediction = trainer.predict(model, v[3], maps)
        np.testing.assert_array_equal(prediction[..., 3], maps["mask"])
        self.assertLess(np.max(np.abs(prediction.astype(int) - v[4]["image"])), 3)
        with patch.object(trainer, "batch_rows", return_value=iter([v])) as rows:
            report = trainer.evaluate(model, "batch", "sha")
            rows.assert_called_once_with("batch", "sha", "wood", "validation")
        self.assertEqual(report["samples"], 1)
        self.assertFalse(report["artApproved"])
        self.assertLess(report["rgbMAE"], .02)
        with patch.object(trainer, "batch_rows", return_value=iter([a])):
            with self.assertRaisesRegex(ValueError, "leakage"):
                trainer.evaluate(model, "batch", "sha")

    def test_no_validation_is_not_success(self):
        schema = trainer.PROFILES["surface"][2]
        rows = [sample(k, "rock_round", schema) for k in ("a", "b")]
        with patch.object(trainer, "batch_rows", return_value=iter(rows)):
            model = trainer.fit("batch", "sha", "stone")
        with patch.object(trainer, "batch_rows", return_value=iter([])):
            report = trainer.evaluate(model, "batch", "sha")
        self.assertEqual(report["status"], "no_validation_family")
        self.assertIsNone(report["rgbMAE"])

    def test_insufficient_data_and_reserved_split(self):
        with patch.object(trainer, "batch_rows", return_value=iter([])):
            with self.assertRaises(ValueError):
                trainer.fit("batch", "sha", "wood")
        with self.assertRaises(ValueError):
            next(trainer.batch_rows("not-opened", "sha", "wood", "test"))
