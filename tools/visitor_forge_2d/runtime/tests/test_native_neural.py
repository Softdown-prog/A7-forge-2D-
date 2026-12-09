import unittest
from copy import deepcopy
from a7_runtime import native_neural as n


def fixture():
    rows=[]
    for i in range(15):
        source=f"{i:064x}"
        receipt={"contract":n.REVIEW,"sourceSha256":source,"extractorVersion":n.VERSION,
                 "descriptorOrigin":n.ORIGIN,"reportSha256":"a"*64,"maskSha256":"b"*64,
                 "annotationSha256":None,"passedMetrics":True,"artApproved":False,
                 "metrics":{"iou":1.,"boundaryF1":1.,"enclosedDifferencePixels":0}}
        rows.append({"sourceSha256":source,"family":f"family-{i}",
                     "split":"train" if i<9 else "validation" if i<12 else "test",
                     "review":receipt,"reviewSha256":n.digest(receipt),
                     "vector":[float(j==i) for j in range(36)]})
    return n.hashed({"contract":n.CORPUS,"extractorVersion":n.VERSION,"descriptorOrigin":n.ORIGIN,
                     "descriptorModel":n.MODEL,"examples":rows,"counts":{"train":9,"validation":3,"test":3},
                     "familyCount":15,"reviewedForOfflineExperiment":True,
                     "runtimePromotion":False,"artApproved":False},"corpusSha256")


def rehash(corpus):
    return n.hashed({k:v for k,v in corpus.items() if k!="corpusSha256"},"corpusSha256")


class NativeNeuralTests(unittest.TestCase):
    def test_resume_and_evaluate(self):
        corpus=fixture()
        sha=corpus["corpusSha256"]
        first=n.advance(corpus,sha,4,2,backend="python")
        self.assertNotIn("test",first)
        with self.assertRaisesRegex(ValueError,"completed"):
            n.evaluate(corpus,sha,first,first["checkpointSha256"])
        second=n.advance(corpus,sha,4,2,first,backend="python")
        direct=n.advance(corpus,sha,4,4,backend="python")
        self.assertEqual(second["weights"],direct["weights"])
        self.assertEqual(second["parentCheckpointSha256"],first["checkpointSha256"])
        report=n.evaluate(corpus,sha,second,second["checkpointSha256"])
        self.assertEqual(report["metrics"]["test"]["trained"]["sources"],3)
        self.assertFalse(report["artApproved"])
        self.assertFalse(report["runtimePromotion"])
        with self.assertRaises(ValueError):
            n.advance(corpus,sha,5,1,second,backend="python")

    def test_test_vectors_do_not_change_training(self):
        corpus=fixture()
        cp=n.advance(corpus,corpus["corpusSha256"],4,4,backend="python")
        modified=deepcopy(corpus)
        modified["examples"][-1]["vector"]=[float(j==25) for j in range(36)]
        modified=rehash(modified)
        other=n.advance(modified,modified["corpusSha256"],4,4,backend="python")
        self.assertEqual(cp["weights"],other["weights"])
        self.assertEqual(cp["validation"],other["validation"])
        with self.assertRaises(ValueError):
            n.advance(modified,modified["corpusSha256"],4,1,cp,backend="python")

    def test_reject_invalid_corpus(self):
        for mutate in (lambda c:c["examples"][-1].update(family="family-0"),
                       lambda c:c["examples"][-1].update(vector=c["examples"][0]["vector"]),
                       lambda c:c["examples"][-1]["review"].update(passedMetrics=False),
                       lambda c:c.update(descriptorOrigin="legacy")):
            corpus=fixture()
            mutate(corpus)
            corpus=rehash(corpus)
            with self.assertRaises(ValueError):
                n.validate(corpus,corpus["corpusSha256"])
        corpus=fixture()
        with self.assertRaises(ValueError):
            n.validate(corpus,"f"*64)

    def test_reject_tampered_checkpoint(self):
        corpus=fixture()
        sha=corpus["corpusSha256"]
        cp=n.advance(corpus,sha,4,2,backend="python")
        cp["weights"][0][0][0]+=1
        with self.assertRaises(ValueError):
            n.advance(corpus,sha,4,2,cp,backend="python")
