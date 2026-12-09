import json
import unittest
from copy import deepcopy
from a7_runtime import neural_incremental as inc
from a7_runtime.neural import dataset,digest


def rows(start,end):
    result=[]
    for i in range(start,end):
        v=[0.0]*36
        v[i]=1.0
        result.append([f"{i:064x}",v])
    return result


class IncrementalTests(unittest.TestCase):
    def test_append_and_replay(self):
        old=dataset(rows(0,20))
        new=inc.extend(old,rows(18,28))
        self.assertEqual(len(new["train"]),24)
        self.assertEqual(new["validation"],old["validation"])
        self.assertEqual(new["train"][:16],old["train"])
        self.assertEqual(new["incremental"]["parentDatasetSha256"],digest(old))
        inc.check_extension(old,new)
        self.assertEqual(inc.extend(new,rows(20,28)),None)
        self.assertEqual(inc.extend(new,rows(28,30)),None)
        idx=inc.indices(new,19,8)
        self.assertEqual(len(idx),8)
        self.assertTrue(all(i<16 for i in idx[:4]))
        self.assertTrue(all(16<=i<24 for i in idx[4:]))
        newer=inc.extend(new,rows(28,36))
        inc.check_extension(new,newer)
        self.assertEqual(newer["incremental"]["generation"],2)
        self.assertEqual(newer["incremental"]["baseTrainCount"],16)

    def test_no_changed_validation_or_old_rows(self):
        old=dataset(rows(0,20))
        new=inc.extend(old,rows(20,28))
        corrupt=deepcopy(new)
        corrupt["validation"][0]=rows(30,31)[0]
        with self.assertRaises(ValueError):
            inc.check_extension(old,corrupt)
        corrupt=deepcopy(new)
        corrupt["train"][0]=rows(30,31)[0]
        with self.assertRaises(ValueError):
            inc.check_extension(old,corrupt)

    def test_retention_gate(self):
        result={"retentionBaselineMSE":.1,"validationMSE":.101,
                "previousValidationMSE":.1,"newTrainingMSE":.08,
                "previousNewTrainingMSE":.09}
        self.assertTrue(inc.acceptable(result,{"step":10},True))
        self.assertFalse(inc.acceptable({**result,"validationMSE":.103},{"step":10},True))
        self.assertFalse(inc.acceptable({**result,"newTrainingMSE":.1},{"step":10},True))
        self.assertFalse(inc.acceptable({**result,"validationMSE":.103},{"step":10},False))


if __name__=="__main__":
    unittest.main()
