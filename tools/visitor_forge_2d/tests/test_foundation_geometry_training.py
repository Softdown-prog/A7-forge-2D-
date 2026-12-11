import math
import random
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import numpy as np
try:
    from visitor_forge_2d import foundation_geometry_training as t
except ModuleNotFoundError:
    import foundation_geometry_training as t


def fixture(root,n=12,train=(729,730),validation=(8101,)):
    """Independent synthetic fixture; follows corpus envelope, not upstream replay."""
    root.mkdir();request={"schema":"A7_FOUNDATION_REQUEST_V1","train_seeds":list(train),"validation_seeds":list(validation),"per_family_per_seed":n};splits={}
    for split in ("train","validation"):
        lines=[]
        for g in request[split+"_seeds"]:
            for f in t.FAMILIES:
                for i in range(n):
                    rng=np.random.default_rng(int(t.digest(t.canonical([g,f,i]))[:16],16))
                    if f in t.SUPPORTED:
                        p=t.encode(f,rng.random(len(t.BOUNDS[f])),int(rng.integers(4)) if f=="cubic" else 0)
                    else:
                        x,y=rng.uniform(.4,.6,2);r=float(rng.uniform(.16,.29));a=float(rng.uniform(-math.pi,math.pi));ops=[]
                        def emit(op,*v):ops.append({"op":op,"args":[round(float(k),8) for k in v]})
                        if f=="point":emit("moveTo",x,y)
                        elif f=="segment":emit("moveTo",x-r,y);emit("lineTo",x+r,y)
                        elif f=="polyline":
                            for j in range(4):emit("moveTo" if j==0 else "lineTo",x-r+2*r*j/3,y+float(rng.uniform(-r,r)))
                        elif f=="quadratic":emit("moveTo",x-r,y);emit("quadraticCurveTo",x,y+r,x+r,y)
                        else:
                            k=3 if f=="triangle" else 6
                            for j in range(k):emit("moveTo" if j==0 else "lineTo",x+r*math.cos(a+j*t.TAU/k),y+r*math.sin(a+j*t.TAU/k))
                            emit("closePath")
                        p={"schema":t.PROGRAM,"coordinates":t.COORD,"commands":ops}
                    lines.append(t.canonical({"schema":t.ROW,"sample_id":t.digest(t.canonical(p)),"input":{"family":f,"coordinate_system":t.COORD},"target":p,"properties":{},"measurements":{},"provenance":{"source":"original_analytic_formula","seed_group":g,"index":i},"art_approved":False,"training_approved":False,"split":split})+b"\n")
        raw=b"".join(lines);(root/(split+".jsonl")).write_bytes(raw);splits[split]={"path":split+".jsonl","count":len(lines),"per_family":len(request[split+"_seeds"])*n,"sha256":t.digest(raw)}
    m={"schema":t.CORPUS,"request":request,"request_sha256":t.digest(t.canonical(request)),"families":list(t.FAMILIES),"splits":splits,"count":sum(v["count"] for v in splits.values()),"protocol":"seed_group_in_domain","rgb_rendered":False,"png_written":False,"official_test_accessed":False,"exact_program_duplicates_checked":True,"art_approved":False,"training_approved":False};raw=t.canonical(m)+b"\n";(root/"corpus.json").write_bytes(raw);return t.digest(raw)


class FoundationTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup);self.root=Path(self.temp.name)/"corpus";self.sha=fixture(self.root)
    def test_fit_never_reads_validation(self):
        (self.root/"validation.jsonl").unlink();m=t.fit(self.root,self.sha);self.assertEqual(set(m["families"]),set(t.SUPPORTED));self.assertEqual(m["families"]["circle"]["count"],24)
    def test_sample_reproducible_diverse_valid(self):
        m=t.checked_model(t.fit(self.root,self.sha))
        for f in t.SUPPORTED:
            a=list(t.sample_programs(m,f,40,17));b=list(t.sample_programs(m,f,40,17));self.assertEqual(a,b);self.assertEqual(len({t.digest(t.canonical(p)) for p in a}),40)
            for p in a:t.validate(f,p)
    def test_evaluation_and_baselines(self):
        m=t.fit(self.root,self.sha);r=t.evaluate(self.root,self.sha,m,27)
        self.assertEqual(r["trainingRowsAudited"],240);self.assertEqual(r["validationRowsAudited"],120)
        for f in t.SUPPORTED:
            for k in ("learned","analytic","resample"):
                self.assertEqual(r["families"][f][k]["valid"],12)
                self.assertGreaterEqual(r["families"][f][k]["featureDistances"]["scale"]["ks"],0)
            self.assertEqual(r["families"][f]["resample"]["exactTrainMatches"],12)
    def test_bad_hash(self):
        with self.assertRaisesRegex(ValueError,"corpus hash"):t.fit(self.root,"0"*64)
        with (self.root/"train.jsonl").open("ab") as f:f.write(b"\n")
        with self.assertRaisesRegex(ValueError,"manifest hash"):t.fit(self.root,self.sha)
    def test_cross_split_duplicate_rejected(self):
        m=t.fit(self.root,self.sha);meta=t.metadata(self.root,self.sha);rows=[t.strict(x) for x in (self.root/"validation.jsonl").read_bytes().splitlines()];train=[t.strict(x) for x in (self.root/"train.jsonl").read_bytes().splitlines()];rows[0]["target"]=train[0]["target"];rows[0]["sample_id"]=train[0]["sample_id"];raw=b"".join(t.canonical(r)+b"\n" for r in rows);(self.root/"validation.jsonl").write_bytes(raw);meta["splits"]["validation"]["sha256"]=t.digest(raw);raw=t.canonical(meta)+b"\n";(self.root/"corpus.json").write_bytes(raw);sha=t.digest(raw);m["corpusSha256"]=sha
        with self.assertRaisesRegex(ValueError,"cross-split duplicate"):t.evaluate(self.root,sha,m,1)
    def test_geometry_rejection(self):
        p=t.encode("circle",[.5,.5,.5]);p["commands"][0]["args"][2]=0
        with self.assertRaisesRegex(ValueError,"degenerate"):t.validate("circle",p)
        p=t.encode("circle",[.5,.5,.5]);p["commands"][0]["args"][0]=.02
        with self.assertRaisesRegex(ValueError,"outside_canvas"):t.validate("circle",p)
    def test_seed_group_leakage(self):
        meta=t.metadata(self.root,self.sha);meta["request"]["validation_seeds"]=[729];meta["request_sha256"]=t.digest(t.canonical(meta["request"]));raw=t.canonical(meta);(self.root/"corpus.json").write_bytes(raw)
        with self.assertRaisesRegex(ValueError,"seed leakage"):t.fit(self.root,t.digest(raw))

if __name__=="__main__":unittest.main()
