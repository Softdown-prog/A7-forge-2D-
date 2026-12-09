"""No network: exercise the real checkpoint codec and simulated R2/PG boundary."""
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from a7_runtime import neural_backup as b
from a7_runtime.neural import Schedule,dataset,digest,MODEL,SEED,LR
from a7_runtime.queue import Queue


def fixture():
    rows=[]
    for i in range(20):
        v=[0.0]*36
        v[i]=1.0
        rows.append((f"{i:064x}",v))
    data=json.loads(json.dumps(dataset(rows)))
    def zero(d):
        return [zero(d[1:]) for _ in range(d[0])] if d else 0.0
    cp={"model":MODEL,"tensorflow":"2.21.0","datasetSha256":digest(data),
        "step":10,"seed":SEED,"learningRate":LR,"trainSources":16,"validationSources":4,
        "initialValidationMSE":.2,"previousValidationMSE":.2,"validationMSE":.19,
        "weights":[zero(d) for d in b.WEIGHT_SHAPES],"artApproved":False,"runtimePromotion":False}
    return data,cp


class BackupTests(unittest.TestCase):
    def test_roundtrip_and_restore_no_overwrite(self):
        from hashlib import sha256
        data,cp=fixture()
        raw=b.pack(data,cp)
        sha=sha256(raw).hexdigest()
        self.assertEqual(b.unpack(raw,digest(data),sha),(data,cp))
        with self.assertRaises(ValueError):
            b.unpack(raw+b" ",digest(data),sha)
        with self.assertRaises(ValueError):
            b.unpack(raw,"f"*64,sha)
        with tempfile.TemporaryDirectory() as folder:
            q=Queue(Path(folder))
            q.initialize()
            s=Schedule(q,recover=True)
            b.restore(s,data,cp,sha)
            self.assertEqual(s.status()["steps"],10)
            self.assertEqual(s.status()["backupStep"],10)
            self.assertEqual(s.status()["backupSha256"],sha)
            with self.assertRaises(ValueError):
                b.restore(s,data,cp,sha)

    def test_pending_backup_recovery_and_ack(self):
        data,cp=fixture()
        from hashlib import sha256
        sha=sha256(b.pack(data,cp)).hexdigest()
        with tempfile.TemporaryDirectory() as folder:
            q=Queue(Path(folder))
            q.initialize()
            s=Schedule(q,recover=True)
            with q.transaction() as conn:
                conn.execute("UPDATE neural_schedule SET running=1")
            s.checkpoint(data,None,cp)
            s=Schedule(q,recover=True)
            self.assertEqual(s.status()["backupStep"],0)
            with q.transaction() as conn:
                conn.execute("UPDATE neural_schedule SET running=1")
            stored,checkpoint=s.snapshot()
            self.assertEqual((stored,checkpoint),(data,cp))
            s.mark_backup(stored,checkpoint,sha)
            s.finish("checkpointed")
            self.assertEqual(s.status()["backupStep"],10)

    def test_invalid_weights_and_metadata(self):
        data,cp=fixture()
        cp["weights"][0][0].pop()
        with self.assertRaises(ValueError):
            b.pack(data,cp)
        data,cp=fixture()
        cp["artApproved"]=True
        with self.assertRaises(ValueError):
            b.pack(data,cp)


if __name__=="__main__":
    unittest.main()
