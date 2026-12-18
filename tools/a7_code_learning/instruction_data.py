"""Prepare role-masked next-token windows for instruction tuning."""
import numpy as np

from . import curriculum, tokenizer
from .tensor_sequence import sequence_cross_entropy


SCHEMA = "A7_INSTRUCTION_TRAINING_V1"
POLICY = "assistant-only-curriculum-v1"


def validate_initialization(value):
    import re
    if (not isinstance(value,dict) or
            not (value == {"kind":"scratch"} or
                 (set(value)=={"kind","sha256","step"} and value["kind"]=="forge-pretrained"
                  and isinstance(value["sha256"],str) and re.fullmatch("[0-9a-f]{64}",value["sha256"])
                  and type(value["step"]) is int and value["step"]>0))):
        raise ValueError("invalid instruction initialization")
    return value


USER_PREFIX = "Usuário: "
ANSWER_MARKER = "\nA7:"
USER_PREFIX_BYTES = len(USER_PREFIX.encode("utf-8"))
ANSWER_MARKER_BYTES = len(ANSWER_MARKER.encode("utf-8"))


def instruction_prompt(text):
    return USER_PREFIX+text+ANSWER_MARKER


def response_windows(row, *, context, context_counts=None):
    """Every assistant byte and EOS supervised once per turn, never user/prefix labels.

    Windows use a half-context answer stride (at least one) to retain preceding
    dialogue/answer bytes. Optional counters describe clipping without changing
    the windows, target masks or checkpoint format.
    """
    curriculum.validate(row)
    if type(context) is not int or context < 2:
        raise ValueError("instruction context must be >=2")
    history = [tokenizer.BOS]
    stride = max(1,context//2)
    for user,assistant in zip(row["messages"][::2],row["messages"][1::2]):
        prompt = tokenizer.encode(instruction_prompt(user["text"]),boundaries=False)
        answer = tokenizer.encode(" "+assistant["text"],boundaries=False)
        prefix = history+prompt
        tokens = prefix+answer+[tokenizer.EOS]
        first = len(prefix)
        for lo in range(first,len(tokens),stride):
            hi = min(len(tokens),lo+stride)
            start = max(0,hi-context-1)
            if context_counts is not None:
                prompt_start = len(history)
                user_start = prompt_start+USER_PREFIX_BYTES
                user_end = first-ANSWER_MARKER_BYTES
                dropped_prompt = max(0,min(start,first)-prompt_start)
                dropped_user = max(0,min(start,user_end)-user_start)
                for key,value in (
                    ("windows",1),
                    ("prompt_clipped_windows",int(dropped_prompt>0)),
                    ("user_text_clipped_windows",int(dropped_user>0)),
                    ("user_text_clipped_bytes",dropped_user),
                    ("history_clipped_windows",int(min(start,prompt_start)>1)),
                ):
                    context_counts[key] = context_counts.get(key,0)+value
            # Targets are tokens[start+1:hi]; supervise only current answer chunk.
            yield (tokens[start:hi-1],tokens[start+1:hi],
                   [i>=lo for i in range(start+1,hi)])
        history = prefix+answer+tokenizer.encode("\n",boundaries=False)


def padded_instruction_batch(examples, *, context, max_examples):
    from itertools import islice
    if type(max_examples) is not int or max_examples < 1:
        raise ValueError("invalid instruction batch bound")
    examples=list(islice(examples,max_examples+1))
    if not 1<=len(examples)<=max_examples:
        raise ValueError("invalid instruction batch size")
    x,y,lengths=tokenizer.padded_batch(((a,b) for a,b,_ in examples),
                                      context=context,max_examples=max_examples)
    mask=np.zeros_like(x,dtype=bool)
    for i,(_,_,m) in enumerate(examples):
        m=np.asarray(m)
        if m.shape!=(lengths[i],) or m.dtype.kind!="b" or not m.any():
            raise ValueError("invalid response mask")
        mask[i,:lengths[i]]=m
    return x,y,lengths,mask


def response_loss(model, ids, targets, lengths, mask, *, training=True):
    """Cross entropy on assistant targets only; prompts still condition the model."""
    if type(training) is not bool:
        raise ValueError("training must be boolean")
    ids,lengths,valid=model._inputs(ids,lengths)
    y=np.asarray(targets)
    mask=np.asarray(mask)
    if (y.shape!=ids.shape or y.dtype.kind not in "iu" or y.min()<0
            or y.max()>=tokenizer.VOCAB_SIZE or np.any((y==tokenizer.PAD)!=~valid)
            or np.any((y[:,:-1]!=ids[:,1:]) & valid[:,1:])
            or mask.shape!=ids.shape or mask.dtype.kind!="b" or np.any(mask & ~valid)
            or not mask.any(axis=1).all()):
        raise ValueError("invalid instruction targets or mask")
    logits=model(ids,lengths=lengths,training=training)
    return sequence_cross_entropy(logits,np.where(mask,y,tokenizer.PAD),ignore_index=tokenizer.PAD)
