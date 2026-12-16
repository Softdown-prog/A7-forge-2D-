"""CPU-only text completion from a trusted A7 Forge LM checkpoint. No code execution."""
import argparse
import codecs
from collections import deque
from dataclasses import asdict, dataclass, replace
import math
from pathlib import Path
import re
import sys
import json

import numpy as np

from ..a7_execution_environment.workspace import canonical, digest
from . import corpus, tokenizer
from .forge_lm_training import SCHEMA as CHECKPOINT_SCHEMA, POLICY
from . import instruction_data
from .transformer import CausalLanguageModel, TransformerConfig, SCHEMA as ARCH_SCHEMA

MAX_NEW_TOKENS = 4096
MAX_PROMPT_BYTES = 1_048_576


def _positive(value, name, *, upper=None):
    if type(value) is not int or value < 1 or (upper is not None and value > upper):
        raise ValueError("invalid "+name)
    return value


@dataclass(frozen=True)
class InferenceLimits:
    max_checkpoint_mib: int = 128
    max_parameters: int = 2_000_000
    max_score_elements: int = 1_048_576
    max_work_elements: int = 8_388_608

    def __post_init__(self):
        for name in asdict(self):
            _positive(getattr(self,name),name)


@dataclass(frozen=True)
class LoadedModel:
    model: CausalLanguageModel
    step: int
    sha256: str
    architecture: dict
    schema: str = CHECKPOINT_SCHEMA
    initialization: dict | None = None
    dataset: dict | None = None


def read_checkpoint(path, pin, *, max_mib=128):
    _positive(max_mib,"checkpoint MiB")
    if not isinstance(pin,str) or not re.fullmatch("[0-9a-f]{64}",pin):
        raise ValueError("trusted checkpoint pin required")
    limit = max_mib*2**20
    with Path(path).open("rb") as stream:
        raw = stream.read(limit+1)
    if len(raw) > limit:
        raise ValueError("checkpoint file budget exceeded")
    envelope = corpus.decode(raw)
    if not isinstance(envelope,dict) or set(envelope) != {"payload","sha256"}:
        raise ValueError("invalid checkpoint envelope")
    doc = envelope["payload"]
    if envelope["sha256"] != pin or digest(canonical(doc)) != pin:
        raise ValueError("corrupt checkpoint or wrong pin")
    return doc


def load_model(path, pin, *, limits=InferenceLimits()):
    """Verify external pin before building the model; never recreate Adam or the corpus."""
    if not isinstance(limits,InferenceLimits):
        raise ValueError("InferenceLimits required")
    doc = read_checkpoint(path,pin,max_mib=limits.max_checkpoint_mib)
    schema = doc.get("schema") if isinstance(doc,dict) else None
    fields = {"schema","architecture","dataset","model_seed","step","cursor","model","optimizer"}
    if schema == instruction_data.SCHEMA:
        fields.add("initialization")
    if (not isinstance(doc,dict) or set(doc) != fields
            or schema not in (CHECKPOINT_SCHEMA,instruction_data.SCHEMA)
            or type(doc["step"]) is not int or doc["step"] < 1
            or type(doc["model_seed"]) is not int or doc["model_seed"] < 0
            or not isinstance(doc["optimizer"],dict)
            or type(doc["optimizer"].get("step")) is not int
            or doc["optimizer"]["step"] != doc["step"]):
        raise ValueError("incompatible trained checkpoint")
    if schema == instruction_data.SCHEMA:
        instruction_data.validate_initialization(doc["initialization"])
    arch = doc["architecture"]
    if (not isinstance(arch,dict) or set(arch) != {"schema","tokenizer","vocab_size","config"}
            or arch["schema"] != ARCH_SCHEMA or arch["tokenizer"] != tokenizer.SCHEMA
            or arch["vocab_size"] != tokenizer.VOCAB_SIZE or not isinstance(arch["config"],dict)):
        raise ValueError("incompatible checkpoint architecture")
    try:
        config = TransformerConfig(**arch["config"])
    except TypeError as exc:
        raise ValueError("invalid checkpoint configuration") from exc
    if canonical(asdict(config)) != canonical(arch["config"]):
        raise ValueError("incomplete checkpoint configuration")
    dataset = doc["dataset"]
    if (not isinstance(dataset,dict) or dataset.get("policy") != (POLICY if schema == CHECKPOINT_SCHEMA else instruction_data.POLICY)
            or dataset.get("tokenizer") != tokenizer.SCHEMA
            or dataset.get("context") != config.context):
        raise ValueError("incompatible checkpoint dataset")
    # Never let checkpoint-provided budgets override local runtime ceilings.
    runtime = replace(config,max_parameters=min(config.max_parameters,limits.max_parameters),
                      max_score_elements=min(config.max_score_elements,limits.max_score_elements),
                      max_work_elements=min(config.max_work_elements,limits.max_work_elements))
    runtime.check_batch(1,1)
    model = CausalLanguageModel(runtime,seed=doc["model_seed"])
    model.load_state_dict(doc["model"])
    return LoadedModel(model,doc["step"],pin,arch,schema,doc.get("initialization"),dataset)


@dataclass(frozen=True)
class Sampling:
    temperature: float = .8
    top_k: int = 40
    top_p: float = .95
    seed: int = 42

    def __post_init__(self):
        if (type(self.temperature) not in (int,float) or not math.isfinite(self.temperature)
                or self.temperature < 0):
            raise ValueError("invalid temperature")
        if type(self.top_k) is not int or not 0 <= self.top_k <= tokenizer.VOCAB_SIZE:
            raise ValueError("invalid top_k")
        if (type(self.top_p) not in (int,float) or not math.isfinite(self.top_p)
                or not 0 < self.top_p <= 1):
            raise ValueError("invalid top_p")
        if type(self.seed) is not int or self.seed < 0:
            raise ValueError("invalid seed")


def distribution(logits, allowed, sampling):
    """Stable masked top-k then nucleus distribution; tie-break by token ID."""
    if not isinstance(sampling,Sampling):
        raise ValueError("Sampling required")
    scores = np.asarray(logits)
    mask = np.asarray(allowed)
    shape = (tokenizer.VOCAB_SIZE,)
    if (scores.shape != shape or scores.dtype.kind not in "iuf"
            or not np.isfinite(scores).all() or mask.shape != shape or mask.dtype.kind != "b"):
        raise ValueError("invalid logits or mask")
    mask = mask.copy()
    mask[[tokenizer.PAD,tokenizer.BOS]] = False
    ix = np.flatnonzero(mask)
    if not len(ix):
        raise ValueError("no legal generation token")
    scores = scores.astype(np.float64)
    if not np.isfinite(scores).all():
        raise ValueError("invalid float64 logits")
    ix = ix[np.lexsort((ix,-scores[ix]))]
    result = np.zeros(shape,dtype=np.float64)
    if sampling.temperature == 0:
        result[ix[0]] = 1.
        return result
    if sampling.top_k:
        ix = ix[:sampling.top_k]
    # Compute relative scores before dividing; overflow to -inf is harmless.
    with np.errstate(over="ignore",under="ignore",divide="ignore"):
        weights = np.exp((scores[ix]-scores[ix[0]])/sampling.temperature)
    probs = weights/weights.sum()
    if sampling.top_p < 1:
        keep = min(len(ix),int(np.searchsorted(np.cumsum(probs),sampling.top_p,side="left"))+1)
        ix,probs = ix[:keep],probs[:keep]
    result[ix] = probs/probs.sum()
    return result


def _pending_bytes(state):
    pending = state[0]
    if not pending:
        return 0
    first = pending[0]
    size = 2 if first < 0xE0 else 3 if first < 0xF0 else 4
    return size-len(pending)


def utf8_allowed(state, remaining):
    """Mask malformed UTF-8 and prefixes that cannot finish within token budget."""
    _positive(remaining,"remaining token budget")
    allowed = np.zeros(tokenizer.VOCAB_SIZE,dtype=bool)
    allowed[tokenizer.EOS] = not state[0]
    decoder = codecs.getincrementaldecoder("utf-8")("strict")
    for b in range(256):
        decoder.setstate(state)
        try:
            decoder.decode(bytes([b]),final=False)
        except UnicodeDecodeError:
            continue
        # Python's incremental decoder may retain invalid partial prefixes
        # (e.g. U+D800 lead bytes); check strict completion feasibility below.
        pending = decoder.getstate()[0]
        if len(pending) >= 2:
            first,second = pending[:2]
            if ((first == 0xE0 and second < 0xA0) or
                (first == 0xED and second >= 0xA0) or
                (first == 0xF0 and second < 0x90) or
                (first == 0xF4 and second >= 0x90)):
                continue
        if _pending_bytes(decoder.getstate()) <= remaining-1:
            allowed[b+3] = True
    return allowed


@dataclass(frozen=True)
class Completion:
    text: str
    token_ids: tuple
    sampled_tokens: int
    prompt_tokens: int
    dropped_context_tokens: int
    stop_reason: str

    def report(self):
        return asdict(self)


def complete(model, prompt, *, sampling=Sampling(), max_new_tokens=128,
             context_policy="sliding"):
    """Autoregressive completion; no hidden prompt trimming or output execution."""
    if not isinstance(sampling,Sampling):
        raise ValueError("Sampling required")
    _positive(max_new_tokens,"max_new_tokens",upper=MAX_NEW_TOKENS)
    if context_policy not in ("sliding","stop"):
        raise ValueError("invalid context policy")
    if not isinstance(prompt,str) or len(prompt) > MAX_PROMPT_BYTES:
        raise ValueError("prompt byte budget exceeded")
    if len(prompt.encode("utf-8")) > MAX_PROMPT_BYTES:
        raise ValueError("prompt byte budget exceeded")
    context = model.config.context
    prefix = [tokenizer.BOS,*tokenizer.encode(prompt,boundaries=False)]
    prompt_count = len(prefix)
    if context_policy == "stop" and prompt_count > context:
        raise ValueError("prompt exceeds model context")
    budget = max_new_tokens if context_policy == "sliding" else min(
        max_new_tokens,context-prompt_count+1)
    reason = "context_limit" if budget < max_new_tokens else "max_new_tokens"
    rng = np.random.default_rng(sampling.seed)
    generated = []
    decoder = codecs.getincrementaldecoder("utf-8")("strict")
    active = deque(prefix[-context:],maxlen=context)
    dropped = 0
    for i in range(budget):
        dropped = max(dropped,prompt_count+len(generated)-context)
        scores = model.next_logits([list(active)])
        if np.asarray(scores).shape != (1,tokenizer.VOCAB_SIZE):
            raise ValueError("invalid next-token model output")
        probs = distribution(scores[0],utf8_allowed(decoder.getstate(),budget-i),sampling)
        token = int(rng.choice(tokenizer.VOCAB_SIZE,p=probs))
        if token == tokenizer.EOS:
            reason = "eos"
            break
        generated.append(token)
        active.append(token)
        decoder.decode(bytes([token-3]),final=False)
    decoder.decode(b"",final=True)
    return Completion(tokenizer.decode(generated),tuple(generated),i+1,prompt_count,dropped,reason)


class Conversation:
    """Bounded plain-text dialogue wrapper; does not train or execute actions."""
    def __init__(self, model, *, max_history_bytes=4096, max_turns=8):
        self.model = model
        self.max_history_bytes = _positive(max_history_bytes,"history bytes",upper=MAX_PROMPT_BYTES)
        self.max_turns = _positive(max_turns,"history turns",upper=128)
        self.turns = []

    def reset(self):
        self.turns.clear()

    def ask(self, message, *, sampling=Sampling(), max_new_tokens=128):
        if not isinstance(message,str) or not message.strip() or len(message) > self.max_history_bytes:
            raise ValueError("invalid or oversized message")
        current = "Usuário: "+message+"\nA7:"
        if len(current.encode("utf-8")) > self.max_history_bytes:
            raise ValueError("message exceeds history byte budget")
        # Keep only complete recent turns. Sliding context inside complete()
        # still limits actual attention to the checkpoint's context.
        history = self.turns[-(self.max_turns-1):] if self.max_turns > 1 else []
        while history and len(("".join(history)+current).encode("utf-8")) > self.max_history_bytes:
            history = history[1:]
        result = complete(self.model,"".join(history)+current,sampling=sampling,
                          max_new_tokens=max_new_tokens,context_policy="sliding")
        turn = current+result.text+"\n"
        updated = history+[turn]
        while updated and len("".join(updated).encode("utf-8")) > self.max_history_bytes:
            updated = updated[1:]
        self.turns = updated[-self.max_turns:]
        return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--checkpoint",required=True,type=Path)
    p.add_argument("--pin",required=True)
    modes=p.add_mutually_exclusive_group(required=True)
    modes.add_argument("--prompt")
    modes.add_argument("--chat",action="store_true")
    p.add_argument("--max-new-tokens",type=int,default=128)
    p.add_argument("--temperature",type=float,default=.8)
    p.add_argument("--top-k",type=int,default=40)
    p.add_argument("--top-p",type=float,default=.95)
    p.add_argument("--seed",type=int,default=42)
    p.add_argument("--context-policy",choices=("sliding","stop"),default="sliding")
    p.add_argument("--max-checkpoint-mib",type=int,default=128)
    p.add_argument("--max-parameters",type=int,default=2_000_000)
    p.add_argument("--max-score-elements",type=int,default=1_048_576)
    p.add_argument("--max-work-elements",type=int,default=8_388_608)
    p.add_argument("--max-history-bytes",type=int,default=4096)
    p.add_argument("--max-turns",type=int,default=8)
    a=p.parse_args()
    sampling=Sampling(a.temperature,a.top_k,a.top_p,a.seed)
    _positive(a.max_new_tokens,"max_new_tokens",upper=MAX_NEW_TOKENS)
    if a.chat and a.context_policy != "sliding":
        p.error("--chat requires sliding context")
    loaded=load_model(a.checkpoint,a.pin,limits=InferenceLimits(
        a.max_checkpoint_mib,a.max_parameters,a.max_score_elements,a.max_work_elements))
    def emit(result):
        print(json.dumps(dict(**result.report(),checkpoint=loaded.sha256,step=loaded.step,
                              checkpoint_schema=loaded.schema,promoted=False),allow_nan=False),flush=True)
    if not a.chat:
        emit(complete(loaded.model,a.prompt,sampling=sampling,max_new_tokens=a.max_new_tokens,
                      context_policy=a.context_policy))
        return
    chat=Conversation(loaded.model,max_history_bytes=a.max_history_bytes,max_turns=a.max_turns)
    print("A7: modo experimental (" + loaded.schema + "). /reset ou /exit.",file=sys.stderr)
    for line in sys.stdin:
        message=line.rstrip("\r\n")
        if message=="/exit":
            break
        if message=="/reset":
            chat.reset()
            continue
        try:
            emit(chat.ask(message,sampling=sampling,max_new_tokens=a.max_new_tokens))
        except ValueError as exc:
            print(str(exc),file=sys.stderr)


if __name__ == "__main__":
    main()
