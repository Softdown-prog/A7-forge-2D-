import json
from pathlib import Path
import tempfile
import unittest

import numpy as np

from visitor_forge_2d import staff_edit_training as t


def row(case):
    cx,cy,r,h=[500,250,40,50]
    if case=="translate":
        cx-=20
    if case=="resize":
        r+=10
    return {"question":"Ajuste o ornamento.","grid":1000000,
            "recipe":{"shaft_grid":[[400,100],[600,100],[600,550],[400,550]],
                      "crown_grid":[[400,90],[600,90],[500,50]],
                      "ornament_grid":[[cx,cy-h],[cx+r,cy],[cx,cy+h],[cx-r,cy]]},
            "goal":{"anchor":"shaft_center_at_one_third","half_extents_grid":[40,50],
                    "locked_parts":["crown","shaft"]}}


def fixture(root):
    spec={"schema":"A7_SHARD_PLAN_V1","generator":"staff_edits","shard_size":3,
          "request":{"schema":"A7_STAFF_EDIT_REQUEST_V1","train_seeds":[1],
                     "validation_seeds":[2],"test_seeds":[3],"per_family_per_seed":3}}
    token=t.sha(t.canonical(spec)); pkg="a"*64
    corpus=root/"corpus"; corpus.mkdir(); (corpus/"shards").mkdir()
    idn={"plan":spec,"families":list(t.FAMILY),"plan_sha256":token,"package_sha256":pkg}
    (corpus/"plan.json").write_bytes(t.canonical(idn))
    counts={"test":6}
    for split,types in t.TOPOLOGIES.items():
        counts[split]=0
        seed=spec["request"][split+"_seeds"][0]
        for family in t.FAMILY:
            if t.FAMILY[family] not in types:
                continue
            d=dict(split=split,seed_group=seed,family=family,start=0,stop=3)
            d["id"]=t.sha(t.canonical(d)); folder=corpus/"shards"/d["id"]; folder.mkdir()
            records=[]
            for i,action in enumerate(t.ACTIONS):
                inp=row(action);_,_,edit,target=t.staff_features(inp)
                records.append(t.canonical(dict(schema=t.ROW,split=split,input=inp,
                    target=dict(edit=edit,ornament_grid=target),art_approved=False,
                    training_approved=False,provenance=dict(family=family,seed_group=seed,
                      index=i,crown_topology=t.FAMILY[family])))+b"\n")
            raw=b"".join(records);(folder/"data.jsonl").write_bytes(raw)
            rec=dict(schema="A7_SHARD_RECEIPT_V1",descriptor=d,count=3,bytes=len(raw),
                     sha256=t.sha(raw),plan_sha256=token,package_sha256=pkg)
            (folder/"receipt.json").write_bytes(t.canonical(rec));counts[split]+=3
    report={"no_png":True,"no_training":True,"revision":"f"*40,"audit":{
        "schema":"A7_SHARD_AUDIT_V1","scope":"complete_plan","cross_split_duplicates_checked":True,
        "plan_sha256":token,"package_sha256":pkg,"counts":counts}}
    path=root/"run-report.json"; raw=t.canonical(report); path.write_bytes(raw)
    return corpus,path,t.sha(raw)


class StaffTrainerTests(unittest.TestCase):
    def test_features_distinguish_only_observed_geometry(self):
        for a in t.ACTIONS:
            _,action,edit,corrected=t.staff_features(row(a))
            self.assertEqual(action,a)
            self.assertEqual(edit["operation"],a)
            self.assertEqual(corrected,[[500,200],[540,250],[500,300],[460,250]])

    def test_200_updates_without_any_held_out_files(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); corpus,report,sha=fixture(root)
            out=root/"weights"
            result=t.run(corpus,report,sha,out,200,16,729)
            self.assertEqual(result["steps"],200)
            self.assertFalse(result["test_accessed"])
            self.assertFalse(result["runtime_promotion"])
            self.assertLess(result["validation"]["loss"],result["validation_initial"]["loss"])
            self.assertEqual(result["analytic_baseline"]["validation"],1)
            self.assertEqual(result["model_sha256"],t.sha((out/"model.json").read_bytes()))
            stored=json.loads((out/"model.json").read_bytes())
            self.assertEqual(np.array(stored["weights"]).shape,(4,3))
            with self.assertRaises(ValueError):
                t.run(corpus,report,sha,out,200,16,729)

    def test_audit_and_shard_integrity_checks(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); corpus,report,sha=fixture(root)
            with self.assertRaisesRegex(ValueError,"report hash"):
                t.load_corpus(corpus,report,"0"*64)
            p=next(corpus.glob("shards/*/data.jsonl"))
            p.write_bytes(p.read_bytes()+b"{}\n")
            with self.assertRaisesRegex(ValueError,"trailing"):
                t.load_corpus(corpus,report,sha)
