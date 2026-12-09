"""Append-only datasets and replay for the A7 shape autoencoder."""
from copy import deepcopy
import math
import os

MAX_SOURCES = 512
MIN_NEW = 4
MAX_NEW = 32
RETENTION_TOLERANCE = .002


def enabled():
    return os.environ.get("A7_NEURAL_INCREMENTAL","1") == "1"


def validate(data):
    from .neural import dataset, digest
    train, valid = data["train"], data["validation"]
    if not isinstance(train,list) or not isinstance(valid,list) or len(train)+len(valid)>MAX_SOURCES:
        raise ValueError("Invalid dataset size")
    meta = data.get("incremental")
    if meta is None:
        rebuilt = dataset(train+valid)
        if rebuilt is None or digest(rebuilt["train"])!=digest(train) or digest(rebuilt["validation"])!=digest(valid):
            raise ValueError("Invalid original dataset split")
        return
    if not isinstance(meta,dict) or set(meta)!={"generation","baseTrainCount","parentDatasetSha256","baseValidationSha256"}:
        raise ValueError("Invalid incremental metadata")
    count = meta["baseTrainCount"]
    if (type(count) is not int or not 1<=count<len(train)
            or type(meta["generation"]) is not int or meta["generation"]<1
            or not isinstance(meta["parentDatasetSha256"],str)
            or len(meta["parentDatasetSha256"])!=64
            or any(c not in "0123456789abcdef" for c in meta["parentDatasetSha256"])
            or meta["baseValidationSha256"]!=digest(valid)):
        raise ValueError("Invalid dataset lineage")
    base = dataset(train[:count]+valid)
    if base is None or digest(base["train"])!=digest(train[:count]) or digest(base["validation"])!=digest(valid):
        raise ValueError("Original split changed")
    all_rows = dataset(train+valid)
    if all_rows is None or len(all_rows["train"])+len(all_rows["validation"])!=len(train)+len(valid):
        raise ValueError("Duplicate source or descriptor")


def extend(old, rows):
    from .neural import dataset, digest
    validate(old)
    seen = {sha for sha,_ in old["train"]+old["validation"]}
    signatures = {digest(v) for _,v in old["train"]+old["validation"]}
    room = min(MAX_NEW,MAX_SOURCES-len(seen))
    if room<MIN_NEW:
        return None
    additions=[]
    for sha,values in sorted(rows,key=lambda row:row[0]):
        if sha in seen or digest(values) in signatures:
            continue
        seen.add(sha)
        signatures.add(digest(values))
        additions.append([sha,values])
        if len(additions)>=room:
            break
    if len(additions)<MIN_NEW:
        return None
    result=deepcopy(old)
    result["train"]=[*old["train"],*additions]
    old_meta=old.get("incremental",{})
    result["incremental"]={"generation":old_meta.get("generation",0)+1,
        "baseTrainCount":old_meta.get("baseTrainCount",len(old["train"])),
        "parentDatasetSha256":digest(old),"baseValidationSha256":digest(old["validation"])}
    validate(result)
    return result


def check_extension(old,new):
    from .neural import digest
    validate(old)
    validate(new)
    if digest(old)==digest(new):
        return
    prefix=len(old["train"])
    meta=new.get("incremental",{})
    additions=new["train"][prefix:]
    if not MIN_NEW<=len(additions)<=MAX_NEW:
        raise ValueError("Invalid incremental batch")
    expected=extend(old,additions)
    if expected is None or digest(expected)!=digest(new):
        raise ValueError("Not an append-only successor")


def indices(data, step, batch):
    meta=data.get("incremental")
    if not meta:
        return [(step*batch+i)%len(data["train"]) for i in range(batch)]
    # Keep replaying the initial training corpus; the second half samples all additions.
    base=meta["baseTrainCount"]
    extra=len(data["train"])-base
    half=batch//2
    return ([(step*half+i)%base for i in range(half)]
            +[base+(step*(batch-half)+i)%extra for i in range(batch-half)])


def acceptable(result, previous, expanded):
    if not previous or "retentionBaselineMSE" not in result:
        return True
    baseline=result["retentionBaselineMSE"]
    current=result["validationMSE"]
    if not math.isfinite(current) or current>baseline+RETENTION_TOLERANCE:
        return False
    if expanded:
        # New-source MSE is training loss, not a held-out generalization claim.
        return (current<=result["previousValidationMSE"]+RETENTION_TOLERANCE
                and result["newTrainingMSE"]<=result["previousNewTrainingMSE"]+1e-9)
    return True
