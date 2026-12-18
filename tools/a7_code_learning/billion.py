"""Opt-in, weights-only A7 1B growth. No training or promotion."""
import argparse
import gzip
import io
import hashlib
import json
from pathlib import Path
import zipfile

import numpy as np

from . import tokenizer
from .million_training import _replicate
from .transformer import (CausalLanguageModel, TransformerConfig, TransformerBlock,
                          TokenPositionEmbedding, Dense, LayerNorm)

TARGET = TransformerConfig(context=64, width=1408, heads=4, hidden=6048, layers=40,
                           max_parameters=1_000_012_291, max_work_elements=140_000_000)
SEED = 42
FORMAT = 'A7_1B_SEEDED_V1'


def sha(data):
    return hashlib.sha256(data).hexdigest()


def source(raw):
    with gzip.open(io.BytesIO(raw)) as stream:
        data = stream.read(64*1024**2 + 1)
    if len(data) > 64*1024**2:
        raise ValueError('source too large')
    doc = json.loads(data)
    cfg = TransformerConfig(**doc['architecture']['config'])
    if (doc['format'] != 'A7_WEIGHTS_ONLY_V1' or cfg.parameter_count > 2_200_000
            or cfg.context != TARGET.context or cfg.heads != TARGET.heads
            or cfg.epsilon != TARGET.epsilon or TARGET.width % cfg.width
            or cfg.hidden > TARGET.hidden or cfg.layers > TARGET.layers):
        raise ValueError('incompatible source architecture')
    model = CausalLanguageModel(cfg, seed=SEED)
    if model.architecture() != doc['architecture']:
        raise ValueError('architecture mismatch')
    model.load_state_dict(doc['model'])
    return model


def transplant(prefix, module, old, ratio):
    for key, param in module.named_parameters().items():
        name = prefix + '.' + key if prefix else key
        zero = name.endswith(('.attention.out.weight', '.attention.out.bias',
                              '.ff.down.weight', '.ff.down.bias'))
        if name not in old and not zero:
            continue
        value = param.value
        if zero:
            value.fill(0)
        if name in old:
            part = _replicate(name, old[name].value, ratio, 0)
            value[tuple(slice(n) for n in part.shape)] = part
        param._replace(param._prepare(value))


def modules(c):
    yield 'embedding', TokenPositionEmbedding(tokenizer.VOCAB_SIZE, c.width, c.context, seed=SEED)
    for i in range(c.layers):
        yield f'blocks.{i}', TransformerBlock(c.width, c.heads, c.context, c.hidden,
            seed=SEED+2+6*i, epsilon=c.epsilon, max_score_elements=c.max_score_elements)
    yield 'norm', LayerNorm(c.width, epsilon=c.epsilon)
    yield 'head', Dense(c.width, tokenizer.VOCAB_SIZE, seed=SEED+2+6*c.layers)


def verify(base, cfg=TARGET):
    """Generate every tensor, hash its bytes and run the whole network in order."""
    ids = np.array([[tokenizer.BOS, *tokenizer.encode('Usuário: Oi\nA7:', boundaries=False)]])
    cfg.check_batch(1, cfg.context)
    expected = base(ids, training=False).data
    old = base.named_parameters()
    count = 0
    hashes = {}
    x = ids
    for prefix, module in modules(cfg):
        transplant(prefix, module, old, cfg.width//base.config.width)
        for key, param in module.named_parameters().items():
            value = param.value
            count += value.size
            hashes[prefix+'.'+key] = sha(value.astype('<f8', copy=False))
        if prefix == 'head':
            x = x.reshape(-1, cfg.width)
        x = module(x, training=False)
        del module, param, value
    actual = x.data.reshape(expected.shape)
    if count != cfg.parameter_count or not np.allclose(expected, actual, atol=1e-10, rtol=1e-10):
        raise ValueError('growth failed equivalence check')
    return hashes, float(np.max(np.abs(expected-actual)))


def pack(raw, path):
    base = source(raw)
    hashes, error = verify(base)
    manifest = dict(format=FORMAT, config=vars(TARGET), parameters=TARGET.parameter_count,
                    seed=SEED, source_sha256=sha(raw), numpy=np.__version__, tensors=hashes,
                    max_logit_error=error, promoted=False, training_steps_after_growth=0)
    with zipfile.ZipFile(path, 'x') as z:
        z.writestr('source.json.gz', raw)
        z.writestr('manifest.json', json.dumps(manifest, indent=2))
    return error


def unpack(path):
    with zipfile.ZipFile(path) as z:
        if z.getinfo('manifest.json').file_size > 1024**2 or z.getinfo('source.json.gz').file_size > 64*1024**2:
            raise ValueError('oversized archive')
        meta = json.loads(z.read('manifest.json'))
        raw = z.read('source.json.gz')
    if (meta['format'] != FORMAT or meta['config'] != vars(TARGET)
            or meta['seed'] != SEED or sha(raw) != meta['source_sha256']):
        raise ValueError('invalid 1B archive')
    return source(raw), meta['tensors']


def materialize(path, *, weight_budget_bytes):
    """Explicit high-memory path for a regular trainable NumPy model."""
    if weight_budget_bytes < 8*TARGET.parameter_count:
        raise ValueError('insufficient weight budget')
    base, hashes = unpack(path)
    model = CausalLanguageModel(TARGET, seed=SEED)
    transplant('', model, base.named_parameters(), TARGET.width//base.config.width)
    for name, param in model.named_parameters().items():
        if hashes[name] != sha(param.value.astype('<f8', copy=False)):
            raise ValueError('tensor mismatch: '+name)
    return model


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument('--source', type=Path)
    group.add_argument('--verify', type=Path)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    if bool(args.source) != bool(args.output):
        parser.error('use --source and --output together')
    if args.source:
        print('max_logit_error', pack(args.source.read_bytes(), args.output))
    elif args.verify:
        base, expected = unpack(args.verify)
        actual, error = verify(base)
        if actual != expected:
            raise ValueError('tensor mismatch')
        print('verified', len(actual), 'max_logit_error', error)
    print('parameters', TARGET.parameter_count, 'weight_bytes', 8*TARGET.parameter_count)
