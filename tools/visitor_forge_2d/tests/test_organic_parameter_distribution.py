import unittest
import numpy as np
from visitor_forge_2d import organic_parameter_distribution as d


class OrganicDistributionTests(unittest.TestCase):
    def test_repeatable_sampling_without_mask(self):
        a=np.random.default_rng(12)
        b=np.random.default_rng(12)
        mean=np.array([.5,.5])
        transform=np.eye(2)*.05
        self.assertEqual(d.draw("wood-v1",mean,transform,a),
                         d.draw("wood-v1",mean,transform,b))

    def test_out_of_bounds_abstention(self):
        params,attempts=d.draw("wood-v1",np.array([2.,2.]),np.zeros((2,2)),
                               np.random.default_rng(1))
        self.assertIsNone(params)
        self.assertEqual(attempts,d.MAX_ATTEMPTS)

    def test_discrete_foliage_parameters(self):
        params,_=d.draw("foliage-v1",np.full(5,.5),np.zeros((5,5)),
                        np.random.default_rng(2))
        self.assertIsInstance(params["branches"],int)
        self.assertIsInstance(params["leaves_per_branch"],int)
