"""Sequence primitives, numerical gradients and tiny synthetic optimizer smoke."""
import unittest

import numpy as np

from tools.a7_code_learning import tokenizer as tok, pilot
from tools.a7_code_learning.tensor import Tensor
from tools.a7_code_learning.tensor_layers import Dense
from tools.a7_code_learning.tensor_losses import cross_entropy
from tools.a7_code_learning.tensor_optimizers import Adam
from tools.a7_code_learning.tensor_sequence import (
    gather_rows, permute, batched_matmul, masked_softmax, sequence_cross_entropy,
    TokenPositionEmbedding, CausalAttention,
)
from .test_tensor import numerical_gradient


class TokenizerTests(unittest.TestCase):
    def test_round_trip_twenty_languages_and_portuguese(self):
        self.assertEqual(len(pilot.SOURCES), 20)
        for text in ["", "Olá, ação! 🐍\r\n\t  ", "\x00", *(
            s for sources in pilot.SOURCES.values() for s in sources
        )]:
            self.assertEqual(tok.decode(tok.encode(text), skip_special=True), text)
            self.assertEqual(tok.decode(tok.encode(text, boundaries=False)), text)

    def test_invalid_tokens_and_utf8(self):
        for ids in ([True], [-1], [259], [1.0], [tok.PAD], [258]):
            with self.assertRaises(ValueError):
                tok.decode(ids)
        with self.assertRaises(ValueError):
            tok.encode(b"not unicode")

    def test_windows_and_batch(self):
        text = "ação"
        pairs = list(tok.windows(text, context=3))
        self.assertEqual([t for x, _ in pairs for t in x], tok.encode(text)[:-1])
        self.assertEqual([t for _, y in pairs for t in y], tok.encode(text)[1:])
        x, y, lengths = tok.padded_batch(pairs + list(tok.windows("", context=3)),
                                          context=3, max_examples=5)
        self.assertEqual(x.shape, y.shape)
        self.assertEqual(lengths[-1], 1)
        np.testing.assert_array_equal(x[-1], [tok.BOS, 0, 0])
        np.testing.assert_array_equal(y[-1], [tok.EOS, 0, 0])

    def test_batch_bounds_and_malformed_examples(self):
        for examples in ([], [([1], [2])]*3, [([1, 4], [5, 2])],
                         [([0], [2])], [([1.0], [2.0])], [([1], [259])]):
            with self.assertRaises(ValueError):
                tok.padded_batch(examples, context=2, max_examples=2)


class SequenceTests(unittest.TestCase):
    def test_gather_duplicate_gradient(self):
        table = Tensor(np.arange(12.).reshape(4, 3), requires_grad=True)
        ids = np.array([[0, 2], [2, 2]])
        selected = gather_rows(table, ids)
        ids[:] = 1
        selected.sum().backward()
        np.testing.assert_array_equal(table.grad, [[1]*3, [0]*3, [3]*3, [0]*3])

    def test_permute_batched_matmul_gradient(self):
        rng = np.random.default_rng(2)
        a, b = rng.normal(size=(2, 3, 2)), rng.normal(size=(2, 4, 2))
        x, y = Tensor(a, requires_grad=True), Tensor(b, requires_grad=True)
        z = batched_matmul(x, permute(y, (0, 2, 1)))
        (z*z).sum().backward()
        fn = lambda a, b: np.sum((a @ b.swapaxes(-1, -2))**2)
        np.testing.assert_allclose(x.grad, numerical_gradient(lambda v: fn(v,b),a), atol=1e-7)
        np.testing.assert_allclose(y.grad, numerical_gradient(lambda v: fn(a,v),b), atol=1e-7)

    def test_masked_softmax_stability_and_gradient(self):
        a = np.array([[1000., 1001., 2000.], [-1000., -999., -998.]])
        mask = np.array([[True, True, False], [True, False, True]])
        weights = np.array([[1., 2., 3.], [3., 1., 0.]])
        x = Tensor(a, requires_grad=True)
        p = masked_softmax(x, mask)
        (p*weights).sum().backward()
        np.testing.assert_allclose(p.data.sum(-1), 1)
        np.testing.assert_array_equal(p.data[~mask], 0)
        np.testing.assert_array_equal(x.grad[~mask], 0)
        def fn(v):
            v = np.where(mask,v,-np.inf)
            q = np.exp(v-v.max(-1,keepdims=True))
            return np.sum(q/q.sum(-1,keepdims=True)*weights)
        np.testing.assert_allclose(x.grad,numerical_gradient(fn,a),atol=1e-7)
        with self.assertRaises(ValueError):
            masked_softmax(x, np.zeros_like(mask))

    def test_padding_loss(self):
        a = np.arange(24.).reshape(2, 3, 4)/10
        labels = np.array([[1, 2, 0], [3, 0, 0]])
        x = Tensor(a, requires_grad=True)
        loss = sequence_cross_entropy(x, labels, ignore_index=0)
        ref = cross_entropy(a[labels!=0], labels[labels!=0])
        self.assertAlmostEqual(float(loss.data), float(ref.data))
        loss.backward()
        np.testing.assert_array_equal(x.grad[labels==0], 0)
        with self.assertRaises(ValueError):
            sequence_cross_entropy(x, np.zeros_like(labels), ignore_index=0)

    def test_attention_causal_and_padding(self):
        model = CausalAttention(4, 2, 5, seed=5)
        x = np.random.default_rng(6).normal(size=(2, 5, 4))
        original = model(x, training=False, lengths=[5, 2]).data
        changed = x.copy()
        changed[0, 3:] += 20
        changed[1, 2:] -= 20
        result = model(changed, training=False, lengths=[5, 2]).data
        np.testing.assert_allclose(original[0,:3], result[0,:3], atol=1e-12)
        np.testing.assert_allclose(original[1], result[1], atol=1e-12)
        np.testing.assert_array_equal(result[1,2:], 0)
        self.assertFalse(model(Tensor(x, requires_grad=True), training=False).requires_grad)

    def test_attention_gradient(self):
        model = CausalAttention(4, 2, 3, seed=7)
        a = np.random.default_rng(8).normal(size=(1,3,4))
        x = Tensor(a, requires_grad=True)
        y = model(x, lengths=[2])
        (y*y).sum().backward()
        fn = lambda v: np.sum(model(v, training=False, lengths=[2]).data**2)
        np.testing.assert_allclose(x.grad, numerical_gradient(fn,a), atol=1e-7)
        np.testing.assert_array_equal(x.grad[:,2:], 0)

    def test_attention_and_embedding_bounds(self):
        with self.assertRaises(ValueError):
            CausalAttention(5, 2, 3, seed=0)
        layer = CausalAttention(4, 2, 4, seed=0, max_score_elements=8)
        with self.assertRaises(ValueError):
            layer(np.ones((1,3,4)))
        with self.assertRaises(ValueError):
            layer(np.ones((1,2,4)), lengths=[0])
        emb = TokenPositionEmbedding(10, 4, 2, seed=0)
        for ids in ([[10]], [[1,2,3]], [1], [[1.0]]):
            with self.assertRaises(ValueError):
                emb(ids)

    def test_combined_optimizer_smoke_and_state(self):
        emb = TokenPositionEmbedding(tok.VOCAB_SIZE, 4, 3, seed=9)
        attn = CausalAttention(4, 2, 3, seed=11)
        head = Dense(4, tok.VOCAB_SIZE, seed=15)
        parameters = {f"{name}.{key}": p for name, module in
                      (("emb",emb),("attn",attn),("head",head))
                      for key,p in module.named_parameters().items()}
        optim = Adam(parameters, lr=.002)
        x,y,lengths = tok.padded_batch(tok.windows("oi",context=3),context=3,max_examples=1)
        def loss(training):
            hidden = attn(emb(x,training=training),training=training,lengths=lengths)
            logits = head(hidden.reshape(-1,4),training=training).reshape(*x.shape,tok.VOCAB_SIZE)
            return sequence_cross_entropy(logits,y,ignore_index=tok.PAD)
        before = float(loss(False).data)
        loss(True).backward()
        for p in parameters.values():
            self.assertTrue(np.isfinite(p.grad).all())
        optim.step()
        self.assertLess(float(loss(False).data),before)
        clone = CausalAttention(4, 2, 3, seed=50)
        clone.load_state_dict(attn.state_dict())
        np.testing.assert_array_equal(clone(emb(x),training=False).data,
                                      attn(emb(x),training=False).data)
