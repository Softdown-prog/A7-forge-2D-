"""Executed in the installed CPU image with synthetic data and no network."""
import tempfile
from pathlib import Path
from a7_runtime.queue import Queue
from a7_runtime.neural import Schedule, dataset, train

rows=[]
for i in range(20):
    v=[0.0]*36
    v[i]=1.0
    rows.append((f"{i:064x}",v))
assert dataset(rows[:10]) is None
data=dataset(rows)
assert len(data["train"])==16 and len(data["validation"])==4
assert not ({s for s,_ in data["train"]}&{s for s,_ in data["validation"]})
with tempfile.TemporaryDirectory() as directory:
    queue=Queue(Path(directory))
    queue.initialize()
    schedule=Schedule(queue,recover=True)
    with queue.transaction() as conn:
        conn.execute("UPDATE neural_schedule SET running=1")
    assert queue.summary()["running"]==1
    first=train(data,None,2,10)
    schedule.checkpoint(data,None,first)
    # Simulate a process interruption after commit, before acknowledging lease.
    schedule=Schedule(queue,recover=True)
    assert queue.summary()["running"]==0
    assert schedule.status()["steps"]==2
    with queue.transaction() as conn:
        conn.execute("UPDATE neural_schedule SET running=1")
    frozen,previous=schedule.snapshot()
    second=train(frozen,previous,2,10)
    schedule.checkpoint(frozen,previous,second)
    schedule.finish("checkpointed")
    assert second["step"]==4 and second["weights"]!=first["weights"]
    assert second["datasetSha256"]==first["datasetSha256"]
    assert second["artApproved"] is False
    assert schedule.status()["steps"]==4
print("A7 CPU neural checkpoint/resume passed")

# Exercise real weight transfer with the expanded snapshot, not a reset.
from a7_runtime import neural_incremental as inc, neural_backup
extra=[]
for i in range(20,28):
    v=[0.0]*36
    v[i]=1.0
    extra.append((f"{i:064x}",v))
expanded=inc.extend(frozen,extra)
candidate=train(expanded,second,2,10,previous_data=frozen)
assert candidate["step"]==6
assert candidate["datasetSha256"]!=second["datasetSha256"]
assert candidate["retentionBaselineMSE"]==candidate["previousValidationMSE"]
raw=neural_backup.pack(expanded,candidate)
from hashlib import sha256
from a7_runtime.neural import digest
recovered,weights=neural_backup.unpack(raw,digest(expanded),sha256(raw).hexdigest())
assert digest(recovered)==digest(expanded) and weights==candidate
print("A7 incremental CPU weight transfer and backup codec passed")

# Installed image must have both engines, without TensorFlow.
from importlib.util import find_spec
from a7_runtime import neural_engine as eng
import numpy as np
assert find_spec("tensorflow") is None
assert eng.select_backend()=="numpy"
weights=eng.initial_weights(729)
a=eng.make_engine("python",weights)
b=eng.make_engine("numpy",weights)
batch=[v for _,v in frozen["train"][:8]]
assert abs(a.loss(batch)-b.loss(batch))<1e-12
for ga,gb in zip(a.gradients(batch),b.gradients(batch),strict=True):
    np.testing.assert_allclose(ga,gb,rtol=1e-10,atol=1e-12)
for _ in range(10):
    a.step(batch,.05)
    b.step(batch,.05)
for wa,wb in zip(a.export(),b.export(),strict=True):
    np.testing.assert_allclose(wa,wb,rtol=1e-10,atol=1e-12)
switched=train(frozen,second,2,10,backend="python")
assert switched["step"]==6 and switched["backend"]=="python"
print("A7 NumPy/Python gradients, weight updates and backend switch passed")
