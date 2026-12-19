"""A7 50M: independent dense NumPy weights, without optimizer state."""
import argparse
import json
from pathlib import Path

import numpy as np

from . import billion
from .transformer import CausalLanguageModel, TransformerConfig

TARGET = TransformerConfig(context=64, width=640, heads=4, hidden=2592, layers=10,
                           max_parameters=50_019_139, max_work_elements=64_000_000)
FORMAT = 'A7_50M_NPZ_V1'


def expand(base):
    old = base.config
    if (TARGET.width % old.width or old.heads != TARGET.heads or
            old.context != TARGET.context or old.layers > TARGET.layers or
            old.hidden > TARGET.hidden or old.epsilon != TARGET.epsilon):
        raise ValueError('incompatible base')
    model = CausalLanguageModel(TARGET, seed=billion.SEED)
    billion.transplant('', model, base.named_parameters(), TARGET.width // old.width)
    if sum(np.prod(p.shape) for p in model.named_parameters().values()) != TARGET.parameter_count:
        raise ValueError('unexpected parameter count')
    return model


def save(model, path):
    if model.config != TARGET:
        raise ValueError('expected 50M model')
    with Path(path).open('xb') as out:
        np.savez_compressed(out, metadata=json.dumps([FORMAT, model.architecture()]),
                            **{k:p.value for k,p in model.named_parameters().items()})


def load(path):
    model = CausalLanguageModel(TARGET, seed=billion.SEED)
    params = model.named_parameters()
    with np.load(path, allow_pickle=False) as weights:
        if (set(weights.files) != set(params) | {'metadata'} or
                json.loads(weights['metadata'].item()) != [FORMAT, model.architecture()]):
            raise ValueError('incompatible weights')
        for name, param in params.items():
            value = weights[name]
            if value.dtype != np.float64 or not np.isfinite(value).all():
                raise ValueError('invalid tensor: '+name)
            param._replace(param._prepare(value))
    return model


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument('--source', type=Path, help='A7_WEIGHTS_ONLY_V1 gzip')
    source.add_argument('--seeded', type=Path, help='use original weights inside A7 1B ZIP')
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    base = (billion.unpack(args.seeded)[0] if args.seeded
            else billion.source(args.source.read_bytes()))
    model = expand(base)
    ids = [[1, *range(3,66)], [1, *range(66,129)]]
    a = base(ids, training=False).data
    b = model(ids, training=False).data
    np.testing.assert_allclose(a, b, atol=1e-10, rtol=1e-10)
    save(model, args.output)
    print(TARGET.parameter_count, 'max_logit_error', float(np.max(np.abs(a-b))))


if __name__ == '__main__':
    main()
