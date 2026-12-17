"""Grow an A7 Transformer checkpoint without running an optimizer step."""
import argparse
from dataclasses import replace
import json
from pathlib import Path

import numpy as np

from ..a7_execution_environment.workspace import canonical, digest, require
from . import campaign, tokenizer
from .forge_lm_inference import InferenceLimits, load_model, read_checkpoint
from .tensor_optimizers import Adam
from .transformer import CausalLanguageModel, TransformerConfig


def _adam(model, state):
    require(isinstance(state.get("config"), dict), "missing Adam config")
    optimizer = Adam(model.named_parameters(), lr=state["config"].get("lr"), max_grad_norm=1.)
    optimizer.load_state_dict(state)
    return optimizer


def _extend(name, template, previous, *, moment=False):
    # New residual branches initially return zero. Keep their input projections
    # random so their output projections can receive gradients on the first step.
    result = np.array(template, dtype=np.float64, copy=True)
    if moment or name.endswith((".attention.out.weight", ".attention.out.bias",
                                ".ff.down.weight", ".ff.down.bias")):
        result.fill(0.)
    if previous is not None:
        value = np.asarray(previous, dtype=np.float64)
        require(value.ndim == result.ndim and all(a <= b for a,b in zip(value.shape,result.shape)),
                "invalid parameter expansion")
        result[tuple(slice(n) for n in value.shape)] = value
    return result.tolist()


def _compare(old, new):
    largest = 0.
    for prompt in ("", "Oi, tudo bem?", "def soma(x, y):\n    return x + y", "const n: number = 7;"):
        ids = tokenizer.encode(prompt)[:-1][-old.config.context:]
        a = old([ids], training=False).data
        b = new([ids], training=False).data
        require(np.isfinite(b).all() and np.allclose(a,b,rtol=1e-10,atol=1e-10),
                "growth changed reference logits")
        largest = max(largest, float(np.max(np.abs(a-b))))
    return largest


def grow(path, pin, output, *, layers=None, hidden=None, limits=InferenceLimits()):
    """Keep the old checkpoint contract so both existing trainers can resume."""
    output = Path(output)
    require(not output.exists(), "new output file required")
    source = load_model(path,pin,limits=limits)
    old = TransformerConfig(**source.architecture["config"])
    target = replace(old, layers=old.layers if layers is None else layers,
                     hidden=old.hidden if hidden is None else hidden)
    require(target.layers >= old.layers and target.hidden >= old.hidden
            and target.parameter_count > old.parameter_count, "increase layers or hidden without shrinking")
    require(target.parameter_count <= limits.max_parameters, "local parameter budget exceeded")
    batch_size = source.dataset.get("batch_size")
    target.check_batch(batch_size,target.context)
    replace(target,max_score_elements=min(target.max_score_elements,limits.max_score_elements),
            max_work_elements=min(target.max_work_elements,limits.max_work_elements)).check_batch(
                batch_size,target.context)
    doc = read_checkpoint(path,pin,max_mib=limits.max_checkpoint_mib)
    state = doc["optimizer"]
    _adam(source.model,state)
    model = CausalLanguageModel(target,seed=doc["model_seed"])
    for name,param in model.named_parameters().items():
        value = param.value
        doc["model"][name] = _extend(name,value,doc["model"].get(name))
        slots = state["slots"].get(name,{})
        state["slots"][name] = {key:_extend(name,value,slots.get(key),moment=True)
                                for key in Adam.slots}
    doc["architecture"] = model.architecture()
    model.load_state_dict(doc["model"])
    _adam(model,state)
    difference = _compare(source.model,model)
    # Ensure the new envelope can be reopened under the same read limit.
    envelope = dict(payload=doc,sha256=digest(canonical(doc)))
    require(len(canonical(envelope)) <= limits.max_checkpoint_mib*2**20,
            "expanded checkpoint exceeds file budget")
    new_pin = campaign.save(output,doc)
    return dict(source_sha256=pin,checkpoint=str(output),sha256=new_pin,step=doc["step"],
                old_parameters=old.parameter_count,new_parameters=target.parameter_count,
                added_parameters=target.parameter_count-old.parameter_count,
                layers=target.layers,hidden=target.hidden,max_abs_logit_difference=difference,
                updates_performed=0,promoted=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkpoint",required=True,type=Path)
    parser.add_argument("--pin",required=True)
    parser.add_argument("--output",required=True,type=Path)
    parser.add_argument("--layers",type=int)
    parser.add_argument("--hidden",type=int)
    parser.add_argument("--max-checkpoint-mib",type=int,default=128)
    args = parser.parse_args()
    result = grow(args.checkpoint,args.pin,args.output,layers=args.layers,hidden=args.hidden,
                  limits=InferenceLimits(max_checkpoint_mib=args.max_checkpoint_mib))
    print(json.dumps(result,allow_nan=False))


if __name__ == "__main__":
    main()
