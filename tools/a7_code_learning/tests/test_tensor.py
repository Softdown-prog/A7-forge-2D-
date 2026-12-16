"""CPU autodiff: independent finite differences and numerical/scope contracts."""
import unittest
import numpy as np

from tools.a7_code_learning.tensor import Tensor
from tools.a7_code_learning.tensor_losses import cross_entropy, mean_squared_error


def numerical_gradient(fn, value, eps=1e-6):
    value = np.array(value, dtype=np.float64, copy=True)
    result = np.empty_like(value)
    for i in np.ndindex(value.shape):
        plus, minus = value.copy(), value.copy()
        plus[i] += eps
        minus[i] -= eps
        result[i] = (float(fn(plus))-float(fn(minus)))/(2*eps)
    return result


class TensorTests(unittest.TestCase):
    def test_shared_graph_and_repeat(self):
        x = Tensor([2., 3.], requires_grad=True)
        product = x*x
        loss = (product + product + x).sum()
        loss.backward()
        np.testing.assert_array_equal(x.grad, [9.,13.])
        np.testing.assert_array_equal(product.grad, [2.,2.])
        loss.backward()
        np.testing.assert_array_equal(x.grad, [9.,13.])

    def test_broadcast_matmul_nonlinear_finite_differences(self):
        x0 = np.array([[.1,-.4],[.7,.2],[.5,-.3]])
        w0 = np.array([[.6,-.5,.2],[.3,.2,-.8]])
        b0 = np.array([.1,.2,-.1])
        x, w, b = (Tensor(a, requires_grad=True) for a in (x0,w0,b0))
        model = (x@w + b).tanh()
        loss = ((model*model).mean(axis=0) / 2).sum()
        loss.backward()
        def fn(x,w,b):
            return (np.tanh(x@w+b)**2).mean(axis=0).sum()/2
        for t, expected in (
            (x,numerical_gradient(lambda a:fn(a,w0,b0),x0)),
            (w,numerical_gradient(lambda a:fn(x0,a,b0),w0)),
            (b,numerical_gradient(lambda a:fn(x0,w0,a),b0)),
        ):
            np.testing.assert_allclose(t.grad,expected,rtol=1e-5,atol=1e-7)

    def test_broadcast_leading_dims_scalar_and_division(self):
        a = Tensor(np.arange(6.).reshape(2,3,1)+1,requires_grad=True)
        b = Tensor([[2.,3.,4.,5.]],requires_grad=True)
        scale = Tensor(3.,requires_grad=True)
        value = ((a*b)/scale).sum()
        value.backward()
        np.testing.assert_allclose(a.grad,np.full((2,3,1),14/3))
        np.testing.assert_allclose(b.grad,np.full((1,4),21/3))
        np.testing.assert_allclose(scale.grad,-21*14/9)
        c = Tensor([2.,4.],requires_grad=True)
        (8/c - c + 1).sum().backward()
        np.testing.assert_allclose(c.grad,[-3.,-1.5])

    def test_shape_ops_reduce_and_seed(self):
        x = Tensor([[1.,-2.,3.],[-1.,0.,4.]],requires_grad=True)
        y = x.relu().T.reshape(3,2).sum(axis=-1,keepdims=True)
        y.backward([[2.],[3.],[4.]])
        np.testing.assert_array_equal(x.grad,[[2.,0.,4.],[0.,0.,4.]])
        z = Tensor(np.arange(24.).reshape(2,3,4),requires_grad=True)
        z.mean(axis=(0,-1)).backward([1.,2.,3.])
        expect = np.broadcast_to(np.array([1.,2.,3.]).reshape(1,3,1)/8,(2,3,4))
        np.testing.assert_allclose(z.grad,expect)

    def test_values_and_gradients_do_not_alias(self):
        raw=np.array([2.,3.])
        x=Tensor(raw,requires_grad=True)
        loss=(x*x).sum()
        raw[:]=0
        view=x.data
        view[:]=0
        loss.backward()
        grad=x.grad
        grad[:]=0
        np.testing.assert_array_equal(x.data,[2.,3.])
        np.testing.assert_array_equal(x.grad,[4.,6.])

    def test_deep_graph_iterative(self):
        x=Tensor(1.,requires_grad=True)
        y=x
        for _ in range(2000):
            y=y+1
        y.backward()
        self.assertEqual(float(x.grad),1.)

    def test_invalid_shapes_and_values(self):
        for val in ([],[float("nan")],[float("inf")],[1+2j],["7"],[True]):
            with self.subTest(val=val),self.assertRaises(ValueError):
                Tensor(val)
        x=Tensor([1.,2.],requires_grad=True)
        for op in (lambda:x.backward(),lambda:x.backward([1.]),
                   lambda:x@x,lambda:x.sum(axis=3),lambda:x.mean(axis=(0,0)),
                   lambda:Tensor(1.).backward()):
            with self.assertRaises(ValueError):
                op()
        with self.assertRaises(FloatingPointError):
            x/0

    def test_backward_failure_does_not_publish_partial_gradient(self):
        x=Tensor(1e-308,requires_grad=True)
        (x*2).backward()
        self.assertEqual(float(x.grad),2.)
        y=1/x
        with self.assertRaises(FloatingPointError):
            y.backward()
        self.assertIsNone(y.grad)
        self.assertEqual(float(x.grad),2.)


class LossTests(unittest.TestCase):
    def test_cross_entropy_finite_differences(self):
        logits0=np.array([[.3,-.7,1.2],[-.2,.6,.5]])
        y=np.array([2,0])
        logits=Tensor(logits0,requires_grad=True)
        loss=cross_entropy(logits,y)
        loss.backward()

        def direct(scores):
            # Independent calculation at ordinary bounded logits.
            p=np.exp(scores)/np.exp(scores).sum(axis=1,keepdims=True)
            return -np.log(p[np.arange(2),y]).mean()
        self.assertAlmostEqual(float(loss.data),direct(logits0))
        np.testing.assert_allclose(logits.grad,numerical_gradient(direct,logits0),rtol=1e-6,atol=1e-7)

    def test_cross_entropy_extreme_logits(self):
        x=Tensor([[1000.,-1000.],[-1000.,1000.]],requires_grad=True)
        loss=cross_entropy(x,[1,0])
        loss.backward()
        self.assertEqual(float(loss.data),2000.)
        np.testing.assert_array_equal(x.grad,[[.5,-.5],[-.5,.5]])

    def test_mse_and_bad_labels(self):
        x=Tensor([1.,3.],requires_grad=True)
        loss=mean_squared_error(x,[0.,1.])
        loss.backward()
        self.assertEqual(float(loss.data),2.5)
        np.testing.assert_array_equal(x.grad,[1.,2.])
        for labels in ([0.],[True],[-1],[2],[[0]],[]):
            with self.assertRaises(ValueError):
                cross_entropy([[1.,2.]],labels)
        with self.assertRaises(ValueError):
            mean_squared_error(x,1.)
