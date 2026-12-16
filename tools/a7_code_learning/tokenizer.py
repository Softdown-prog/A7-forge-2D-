"""Fixed UTF-8 byte vocabulary, lossless for valid Unicode source and prose."""
from itertools import islice

import numpy as np

SCHEMA = "A7_UTF8_BYTES_V1"
PAD, BOS, EOS = 0, 1, 2
VOCAB_SIZE = 259


def encode(text, *, boundaries=True):
    if not isinstance(text,str) or type(boundaries) is not bool:
        raise ValueError("expected Unicode text and explicit boolean boundaries")
    tokens = [b+3 for b in text.encode("utf-8",errors="strict")]
    return [BOS,*tokens,EOS] if boundaries else tokens


def decode(tokens, *, skip_special=False):
    if type(skip_special) is not bool:
        raise ValueError("invalid special token policy")
    raw = bytearray()
    for token in tokens:
        if isinstance(token,(bool,np.bool_)) or not isinstance(token,(int,np.integer)) or not 0 <= token < VOCAB_SIZE:
            raise ValueError("invalid token id")
        if token < 3:
            if skip_special:
                continue
            raise ValueError("special token requires skip_special=True")
        raw.append(int(token)-3)
    return raw.decode("utf-8",errors="strict")


def windows(text, *, context):
    """Next-token windows from one document only; every transition appears once."""
    if type(context) is not int or context < 1:
        raise ValueError("invalid context")
    tokens = encode(text)
    for start in range(0,len(tokens)-1,context):
        chunk = tokens[start:start+context+1]
        yield chunk[:-1],chunk[1:]


def padded_batch(examples, *, context, max_examples):
    """Pad pre-windowed examples without crossing document boundaries."""
    if type(context) is not int or context < 1 or type(max_examples) is not int or max_examples < 1:
        raise ValueError("invalid batch bounds")
    examples = list(islice(examples,max_examples+1))
    if not 1 <= len(examples) <= max_examples:
        raise ValueError("empty or oversized batch")
    x = np.full((len(examples),context),PAD,dtype=np.int64)
    y = np.full_like(x,PAD)
    lengths = np.empty(len(examples),dtype=np.int64)
    for i,(source,target) in enumerate(examples):
        a,b = np.asarray(source),np.asarray(target)
        if (a.ndim != 1 or a.shape != b.shape or not 1 <= len(a) <= context
                or any(t.dtype.kind not in "iu" or t.min() < 1 or t.max() >= VOCAB_SIZE for t in (a,b))
                or np.any(a[1:] != b[:-1])):
            raise ValueError("invalid next-token example")
        x[i,:len(a)],y[i,:len(b)],lengths[i] = a,b,len(a)
    return x,y,lengths
