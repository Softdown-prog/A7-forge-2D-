"""Independent numerical checks and tiny synthetic causal LM smoke tests."""
import json
import unittest

import numpy as np

from tools.a7_code_learning import tokenizer as tok
from tools.a7_code_learning.tensor import Tensor
from tools.a7_code_learning.tensor_optimizers import Adam
from tools.a7_code_learning.transformer import (
    CausalLanguageModel, FeedForward, LayerNorm, TransformerBlock,
    TransformerConfig, normalize_last,
)
from .test_tensor import numerical_gradient


def config(**kwargs):
    return TransformerConfig(**(dict(context=6, width=4, heads=2, hidden=8, layers=2) | kwargs))


def sample():
    return tok.padded_batch([*tok.windows("Olá", context=6), *tok.windows("oi", context=6)],
                            context=6, max_examples=2)


class LayerTests(unittest.TestCase):
    def test_layer_norm_forward_and_backward_independent(self):
        rng = np.random.default_rng(10)
        a = rng.normal(size=(2, 3, 4))
        weights = rng.normal(size=a.shape)
        layer = LayerNorm(4)
        layer.load_state_dict({"gain":[1.,2.,.5,-1.], "offset":[.1,.2,-.3,.4]})
        x = Tensor(a, requires_grad=True)
        y = layer(x)
        (y*weights).sum().backward()
        gain, offset = layer.gain.value, layer.offset.value
        def forward(a, gain, offset):
            z = a-a.mean(-1,keepdims=True)
            return z/np.sqrt(np.mean(z*z,axis=-1,keepdims=True)+1e-5)*gain+offset
        np.testing.assert_allclose(y.data,forward(a,gain,offset), atol=1e-12)
        for value, expected in (
            (x.grad,numerical_gradient(lambda v:np.sum(forward(v,gain,offset)*weights),a)),
            (layer.gain.grad,numerical_gradient(lambda v:np.sum(forward(a,v,offset)*weights),gain)),
            (layer.offset.grad,numerical_gradient(lambda v:np.sum(forward(a,gain,v)*weights),offset)),
        ):
            np.testing.assert_allclose(value,expected,atol=1e-7)

    def test_layer_norm_constant_and_large_values(self):
        x = Tensor([[3.,3.,3.], [1e200,-1e200,0.]],requires_grad=True)
        y = normalize_last(x)
        self.assertTrue(np.isfinite(y.data).all())
        np.testing.assert_array_equal(y.data[0],0)
        np.testing.assert_allclose(y.data[1],[np.sqrt(1.5),-np.sqrt(1.5),0])
        (y*[[1.,2.,4.],[3.,1.,2.]]).sum().backward()
        self.assertTrue(np.isfinite(x.grad).all())
        with self.assertRaises(ValueError):
            LayerNorm(4,epsilon=0)
        with self.assertRaises(ValueError):
            LayerNorm(3)(np.ones((2,4)))

    def test_ff_positionwise_and_gradient(self):
        ff = FeedForward(4, 7, seed=3)
        a = np.random.default_rng(5).normal(size=(2,3,4))
        x = Tensor(a,requires_grad=True)
        y = ff(x)
        expected = np.maximum(a@ff.up.weight.value+ff.up.bias.value,0)@ff.down.weight.value+ff.down.bias.value
        np.testing.assert_allclose(y.data,expected)
        (y*y).sum().backward()
        fn=lambda v:np.sum(ff(v,training=False).data**2)
        np.testing.assert_allclose(x.grad,numerical_gradient(fn,a),atol=1e-7)

    def test_block_residual_identity_and_padding(self):
        block = TransformerBlock(4,2,3,8,seed=1)
        state = block.state_dict()
        for name,p in block.named_parameters().items():
            if name.endswith("weight") or name.endswith("bias"):
                state[name]=np.zeros(p.shape).tolist()
        block.load_state_dict(state)
        x = Tensor(np.arange(12.).reshape(1,3,4),requires_grad=True)
        y = block(x,lengths=[2])
        expected=x.data
        expected[:,2:]=0
        np.testing.assert_array_equal(y.data,expected)
        y.sum().backward()
        np.testing.assert_array_equal(x.grad,[[[1]*4,[1]*4,[0]*4]])
        self.assertFalse(block(x,training=False).requires_grad)

    def test_block_gradient(self):
        block=TransformerBlock(4,2,3,8,seed=4)
        a=np.random.default_rng(5).normal(size=(1,3,4))
        x=Tensor(a,requires_grad=True)
        y=block(x,lengths=[2])
        (y*y).sum().backward()
        fn=lambda v:np.sum(block(v,training=False,lengths=[2]).data**2)
        np.testing.assert_allclose(x.grad,numerical_gradient(fn,a),atol=5e-7)


class ModelTests(unittest.TestCase):
    def test_configuration_and_budgets(self):
        for kwargs in (dict(width=3),dict(heads=0),dict(layers=True),dict(epsilon=float("nan")),
                       dict(max_parameters=100),dict(context=0)):
            with self.assertRaises(ValueError):
                config(**kwargs)
        with self.assertRaises(ValueError):
            CausalLanguageModel(config(),seed=-1)
        for kwargs in (dict(max_score_elements=1),dict(max_work_elements=1)):
            m=CausalLanguageModel(config(**kwargs),seed=1)
            with self.assertRaisesRegex(ValueError,"budget"):
                m([[1,4]])
        m=CausalLanguageModel(config(),seed=1)
        with self.assertRaisesRegex(ValueError,"context"):
            m([[1]*7])
        self.assertEqual(m.config.parameter_count,sum(p.value.size for p in m.named_parameters().values()))

    def test_model_causality_and_padding(self):
        m=CausalLanguageModel(config(),seed=2)
        a=np.array([[1,8,9,10],[1,7,0,0]])
        b=a.copy()
        b[0,2:]=[13,14]
        out=m(a,lengths=[4,2],training=False)
        other=m(b,lengths=[4,2],training=False)
        np.testing.assert_allclose(out.data[0,:2],other.data[0,:2],atol=1e-12)
        np.testing.assert_array_equal(out.data[1,2:],0)
        np.testing.assert_allclose(out.data[1,:2],m([[1,7]],training=False).data[0],atol=1e-12)
        np.testing.assert_array_equal(m.next_logits(a,lengths=[4,2]),out.data[[0,1],[3,1]])
        self.assertFalse(out.requires_grad)

    def test_loss_contracts(self):
        m=CausalLanguageModel(config(),seed=3)
        for ids,lengths in (([[1,0]],None),([[1,4]],[1]),([[1,259]],None),
                            ([[1.0,4.0]],None),([1,4],None),([[1,4]],[0])):
            with self.assertRaises(ValueError):
                m(ids,lengths=lengths)
        x,y,l=sample()
        bad=y.copy()
        bad[0,0]=20
        with self.assertRaisesRegex(ValueError,"shift"):
            m.loss(x,bad,lengths=l)
        bad=y.copy()
        bad[1,-1]=7
        with self.assertRaisesRegex(ValueError,"PAD"):
            m.loss(x,bad,lengths=l)
        with self.assertRaises(ValueError):
            m.loss(x,y[:,:-1],lengths=l)

    def test_model_parameter_gradient(self):
        m=CausalLanguageModel(config(layers=1),seed=4)
        x,y,l=sample()
        loss=m.loss(x,y,lengths=l)
        loss.backward()
        p=m.blocks[0].attention.q.weight
        expected=p.grad
        original=p.value
        def fn(v):
            p._replace(p._prepare(v))
            return float(m.loss(x,y,lengths=l,training=False).data)
        try:
            actual=numerical_gradient(fn,original)
        finally:
            p._replace(p._prepare(original))
        np.testing.assert_allclose(expected,actual,rtol=1e-4,atol=1e-7)

    def test_tiny_overfit_state_and_inference(self):
        m=CausalLanguageModel(config(width=8,heads=2,hidden=16),seed=5)
        x,y,l=sample()
        params=m.named_parameters()
        optim=Adam(params,lr=.02,max_grad_norm=1.)
        before=float(m.loss(x,y,lengths=l,training=False).data)
        for _ in range(25):
            m.loss(x,y,lengths=l).backward()
            self.assertTrue(all(p.grad is not None and np.isfinite(p.grad).all()
                                for p in params.values()))
            optim.step()
        after=float(m.loss(x,y,lengths=l,training=False).data)
        self.assertLess(after,before*.55)
        clone=CausalLanguageModel(m.config,seed=999)
        clone.load_state_dict(json.loads(json.dumps(m.state_dict())))
        self.assertEqual(clone.architecture(),m.architecture())
        np.testing.assert_array_equal(clone.next_logits(x,lengths=l),m.next_logits(x,lengths=l))
        old=clone.state_dict()
        bad=json.loads(json.dumps(old))
        bad["head.bias"]=[1.]
        with self.assertRaises(ValueError):
            clone.load_state_dict(bad)
        self.assertEqual(old,clone.state_dict())

    def test_seed_and_architecture_contract(self):
        a,b=(CausalLanguageModel(config(),seed=13) for _ in range(2))
        self.assertEqual(a.state_dict(),b.state_dict())
        self.assertEqual(a.architecture()["tokenizer"],tok.SCHEMA)
        self.assertEqual(a.architecture()["vocab_size"],tok.VOCAB_SIZE)
        self.assertEqual(a.architecture()["config"]["layers"],2)
