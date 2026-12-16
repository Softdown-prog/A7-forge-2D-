"""Independent numerical updates, clipping, resume and toy convergence."""
import json
import math
import unittest

import numpy as np

from tools.a7_code_learning.tensor_layers import Dense, Parameter, Sequential, Tanh
from tools.a7_code_learning.tensor_losses import mean_squared_error
from tools.a7_code_learning.tensor_optimizers import Adam, SGD


class OptimizerTests(unittest.TestCase):
    def test_sgd_momentum_independent(self):
        p=Parameter([1.,-2.])
        o=SGD({"p":p},lr=.1,momentum=.5)
        expected=np.array([1.,-2.])
        velocity=np.zeros(2)
        for g in ([.3,-.7],[.4,.2],[-.1,.8]):
            (p.tensor*g).sum().backward()
            velocity=.5*velocity+g
            expected=expected-.1*velocity
            result=o.step()
            np.testing.assert_allclose(p.value,expected,atol=1e-15)
            np.testing.assert_allclose(o.state_dict()["slots"]["p"]["velocity"],velocity)
            self.assertIsNone(p.grad)
        self.assertEqual(result.step,3)

    def test_adam_independent_bias_correction(self):
        p=Parameter([1.,2.])
        o=Adam({"p":p},lr=.03,beta1=.8,beta2=.9,epsilon=1e-7)
        expected=np.array([1.,2.]); first=np.zeros(2); second=np.zeros(2)
        for t,g in enumerate(([1.,-2.],[3.,.5],[-.3,.1]),1):
            g=np.array(g)
            (p.tensor*g).sum().backward()
            first=.8*first+.2*g
            second=.9*second+.1*g*g
            expected-=.03*(first/(1-.8**t))/(np.sqrt(second/(1-.9**t))+1e-7)
            o.step()
            np.testing.assert_allclose(p.value,expected,atol=1e-14)
        self.assertEqual(o.steps,3)

    def test_global_norm_clipping(self):
        p,q=Parameter(0.),Parameter(0.)
        o=SGD({"p":p,"q":q},lr=1.,max_grad_norm=2.)
        (p.tensor*3+q.tensor*4).backward()
        result=o.step()
        self.assertEqual(result.gradient_norm,5.)
        self.assertEqual(result.clip_factor,.4)
        self.assertAlmostEqual(float(p.value),-1.2)
        self.assertAlmostEqual(float(q.value),-1.6)

    def test_extreme_gradient_clipping_no_overflow(self):
        p,q=Parameter(0.),Parameter(0.)
        o=SGD({"p":p,"q":q},lr=1.,max_grad_norm=1.)
        (p.tensor*1.7e308+q.tensor*1.7e308).backward()
        result=o.step()
        self.assertIsNone(result.gradient_norm)
        np.testing.assert_allclose([float(p.value),float(q.value)],[-1/math.sqrt(2)]*2)

    def test_mixed_backward_rejected_and_old_graph_ignored(self):
        p,q=Parameter(1.),Parameter(2.)
        o=SGD({"p":p,"q":q},lr=.1)
        (p.tensor*3).backward()
        (q.tensor*4).backward()
        with self.assertRaisesRegex(ValueError,"same backward"):
            o.step()
        before=o.state_dict()
        old=p.tensor+q.tensor
        o.zero_grad()
        old.backward()
        with self.assertRaisesRegex(ValueError,"missing"):
            o.step()
        self.assertEqual(o.state_dict(),before)
        (p.tensor+q.tensor).backward()
        o.step()
        with self.assertRaisesRegex(ValueError,"missing"):
            o.step()

    def test_overflow_rolls_back_all_parameters(self):
        p,q=Parameter(1.),Parameter(2.)
        o=Adam({"p":p,"q":q},lr=.1)
        ((p.tensor-1)*2+(q.tensor-2)*1e308).backward()
        before=o.state_dict()
        with self.assertRaises(FloatingPointError):
            o.step()
        self.assertEqual(o.state_dict(),before)
        self.assertEqual(float(p.value),1.)
        self.assertEqual(float(q.value),2.)

    def test_restore_invalid_state_transaction(self):
        p=Parameter([1.,2.])
        o=Adam({"p":p},lr=.02)
        (p.tensor*3).sum().backward()
        o.step()
        before=o.state_dict()
        bad=json.loads(json.dumps(before))
        bad["slots"]["p"]["second"][0]=-1
        with self.assertRaises(ValueError):
            o.load_state_dict(bad)
        self.assertEqual(o.state_dict(),before)
        self.assertEqual(o.steps,1)
        bad=json.loads(json.dumps(before))
        bad["slots"]["p"]["first"]=[1.]
        with self.assertRaises(ValueError):
            o.load_state_dict(bad)
        self.assertEqual(o.state_dict(),before)

    def test_json_state_resume_exact_and_toy_learning(self):
        x=np.array([[-1.,0.],[0.,1.],[1.,-1.],[2.,1.]])
        y=x@np.array([[.8],[-.3]])+.1
        def make(seed):
            return Sequential(Dense(2,4,seed=seed),Tanh(),Dense(4,1,seed=seed+1))
        for optimizer in (SGD,Adam):
            kwargs=dict(lr=.04,max_grad_norm=2.)
            if optimizer is SGD:
                kwargs["momentum"]=.6
            full,partial=make(12),make(12)
            a,b=optimizer(full.named_parameters(),**kwargs),optimizer(partial.named_parameters(),**kwargs)
            def run(model,opt,steps):
                for _ in range(steps):
                    loss=mean_squared_error(model(x),y)
                    loss.backward()
                    opt.step()
            initial=float(mean_squared_error(full(x,training=False),y).data)
            run(full,a,80)
            run(partial,b,30)
            resumed=make(2)
            resumed.load_state_dict(json.loads(json.dumps(partial.state_dict())))
            c=optimizer(resumed.named_parameters(),**kwargs)
            c.load_state_dict(json.loads(json.dumps(b.state_dict())))
            run(resumed,c,50)
            self.assertEqual(a.state_dict(),c.state_dict())
            self.assertEqual(full.state_dict(),resumed.state_dict())
            final=float(mean_squared_error(full(x,training=False),y).data)
            self.assertLess(final,initial*.25)

    def test_reject_invalid_hyperparameters(self):
        params={"p":Parameter(1.)}
        for constructor,kwargs in ((SGD,{"lr":0}),(SGD,{"lr":1,"momentum":1}),
                                    (Adam,{"lr":.1,"beta2":1}),(Adam,{"lr":.1,"epsilon":0}),
                                    (Adam,{"lr":.1,"max_grad_norm":float("nan")})):
            with self.assertRaises(ValueError):
                constructor(params,**kwargs)
        with self.assertRaises(ValueError):
            SGD({},lr=1)
