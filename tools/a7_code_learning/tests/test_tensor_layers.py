"""CPU layers and parameter lifecycle; no production dataset."""
import json
import unittest

import numpy as np

from tools.a7_code_learning.tensor import Tensor
from tools.a7_code_learning.tensor_layers import Dense, Parameter, ReLU, Sequential, Tanh, initialize
from tools.a7_code_learning.tensor_losses import mean_squared_error
from .test_tensor import numerical_gradient


class LayerTests(unittest.TestCase):
    def test_initializers_seed_bounds_and_errors(self):
        for method,limit in (("glorot_uniform",np.sqrt(6/9)),("he_uniform",np.sqrt(6/4))):
            w=initialize(4,5,seed=7,method=method)
            self.assertEqual(w.shape,(4,5))
            np.testing.assert_array_equal(w,initialize(4,5,seed=7,method=method))
            self.assertFalse(np.array_equal(w,initialize(4,5,seed=8,method=method)))
            self.assertTrue(np.all(np.abs(w)<=limit))
        for args in ((0,2,1,"he_uniform"),(2,2,-1,"he_uniform"),(2,2,1,"bad")):
            with self.assertRaises(ValueError):
                initialize(args[0],args[1],seed=args[2],method=args[3])

    def test_dense_gradients_and_shape(self):
        dense=Dense(2,3,seed=3)
        x=np.array([[.5,-.2],[1.2,.4]])
        y=np.ones((2,3))
        loss=mean_squared_error(dense(x),y)
        loss.backward()
        w,b=dense.weight.value,dense.bias.value
        expected_w=numerical_gradient(lambda v:np.mean((x@v+b-y)**2),w)
        expected_b=numerical_gradient(lambda v:np.mean((x@w+v-y)**2),b)
        np.testing.assert_allclose(dense.weight.grad,expected_w,rtol=1e-5,atol=1e-7)
        np.testing.assert_allclose(dense.bias.grad,expected_b,rtol=1e-5,atol=1e-7)
        with self.assertRaises(ValueError):
            dense([1.,2.])
        self.assertEqual(list(Dense(2,1,seed=2,bias=False).named_parameters()),["weight"])

    def test_sequential_state_transaction_and_inference(self):
        m=Sequential(Dense(2,3,seed=1),ReLU(),Dense(3,1,seed=2),Tanh())
        self.assertEqual(list(m.named_parameters()),["0.weight","0.bias","2.weight","2.bias"])
        x=Tensor([[1.,2.]],requires_grad=True)
        train=m(x)
        evaluate=m(x,training=False)
        self.assertFalse(evaluate.requires_grad)
        np.testing.assert_array_equal(train.data,evaluate.data)
        old=m.state_dict()
        bad=json.loads(json.dumps(old))
        bad["0.weight"]=[[0.,0.,0.],[0.,0.,0.]]
        bad["2.bias"]=[1.,2.]
        with self.assertRaises(ValueError):
            m.load_state_dict(bad)
        self.assertEqual(old,m.state_dict())
        n=Sequential(Dense(2,3,seed=99),ReLU(),Dense(3,1,seed=100),Tanh())
        n.load_state_dict(json.loads(json.dumps(old)))
        np.testing.assert_array_equal(m(x,training=False).data,n(x,training=False).data)

    def test_parameter_snapshots(self):
        p=Parameter([1.,2.])
        old=p.tensor
        loss=old.sum()
        p._replace(p._prepare([3.,4.]))
        loss.backward()
        self.assertIsNone(p.grad)
        np.testing.assert_array_equal(old.grad,[1.,1.])
        np.testing.assert_array_equal(p.value,[3.,4.])

    def test_no_shared_parameter_default(self):
        layer=Dense(2,2,seed=1)
        with self.assertRaisesRegex(ValueError,"shared"):
            Sequential(layer,layer)
