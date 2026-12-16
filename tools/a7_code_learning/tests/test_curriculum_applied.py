"""Independent rational and numerical oracles, split coverage, old profile compatibility."""
from collections import Counter
from fractions import Fraction as F
from math import comb
from pathlib import Path
from statistics import mean, median, mode, pvariance
from tempfile import TemporaryDirectory
import unittest

import numpy as np

from tools.a7_code_learning import curriculum as c, corpus, campaign, tokenizer
from tools.a7_code_learning import instruction_data
from tools.a7_code_learning.curriculum_math_applied import SKILLS, applied_turn
from .test_curriculum import PENDING, APPROVED


def point(values):
    return "("+", ".join(map(str,values))+")"


def casteljau(points,t):
    points=[tuple(map(F,p)) for p in points]
    while len(points)>1:
        points=[tuple(x+(y-x)*t for x,y in zip(a,b)) for a,b in zip(points,points[1:])]
    return points[0]


class AppliedOracles(unittest.TestCase):
    def test_probability_and_statistics(self):
        for i in (1,5,11,250,1001,1031,2001,2031,3000):
            n,a,b,d=i+12,2+i%7,i%11-5,1+i%5
            expected={
                "prob-single":F(a,n),
                "prob-complement":F(n-a,n),
                "prob-independent":F(a*d,n*6),
                "prob-without-replacement":F(comb(a,2),comb(n,2)),
                "prob-conditional":F(d,a+d),
                "stats-mean":mean(map(F,[n,n+a,n+b])),
                "stats-median":median([n+a,n-1,n,n+1,n-a]),
                "stats-mode":mode([n,n+a,n,n+d+1,n]),
                "stats-variance":pvariance(map(F,[0,n])),
                "stats-weighted-mean":mean(map(F,[n]*a+[n+b]*d)),
            }
            for skill,value in expected.items():
                with self.subTest(skill=skill,i=i):
                    self.assertTrue(applied_turn(skill,i)[1].endswith(str(value)+"."))

    def test_calculus(self):
        for i in (1,5,11,250,1001,2001,3000):
            n,a,b,d=i+12,2+i%7,i%11-5,1+i%5
            # Different polynomial representation, not the generator's formula.
            h=np.polymul([1,a],[1,0,d])
            chain=np.polymul([a,b],[a,b])
            expected={
                "limit-continuous":np.polyval([a,0,b],n),
                "limit-removable":np.polyval(np.polydiv([1,0,-n*n],[1,-n])[0],n),
                "derivative-power":np.polyval(np.polyder([a,0,b,0]),n),
                "derivative-product":np.polyval(np.polyder(h),n),
                "derivative-chain":np.polyval(np.polyder(chain),n),
                # Area under a straight line = trapezoid (signed).
                "integral-definite":F(n*(b+(a*n+b)),2),
            }
            for skill,value in expected.items():
                if isinstance(value,np.generic):
                    value=int(value)
                self.assertTrue(applied_turn(skill,i)[1].endswith(str(value)+"."),skill)

    def test_physics(self):
        for i in (1,5,11,250,1001,2001,3000):
            n,a,b,d=i+12,2+i%7,i%11-5,1+i%5
            # Average velocity for constant acceleration and discrete units.
            expected={
                "uniform-motion":(b+a*n,"m"),
                "accelerated-position":(b+F(d+(d+a*n),2)*n,"m"),
                "accelerated-velocity":(b+a*n,"m/s"),
                "acceleration":(F((b+a*n)-b,n),"m/s²"),
                "net-force":(sum(a for _ in range(n)),"N"),
                "kinetic-energy":(F(n*a**2,2),"J"),
            }
            for skill,(value,units) in expected.items():
                self.assertTrue(applied_turn(skill,i)[1].endswith(f"{value} {units}."),skill)

    def test_geometry_boundaries(self):
        seen=set()
        for i in (1,2,3,5,6,7,11,1001,2001,3000):
            n,a,b,d=i+12,2+i%7,i%11-5,1+i%5
            det=round(np.linalg.det([[n,0],[a,b]]))
            orientation="anti-horário" if det>0 else "horário" if det<0 else "colinear"
            seen.add(orientation)
            self.assertTrue(applied_turn("orientation-2d",i)[1].endswith("classificação: "+orientation+"."))
            start=n+a+(i%3-1)
            overlap=max(n,start)<=min(n+a,start+a)
            self.assertTrue(applied_turn("aabb-intersection",i)[1].endswith("Resultado: "+("sim." if overlap else "não.")))
            x=n+(i%3-1)
            inside=max(n,x)==x and min(n+a,x)==x
            self.assertTrue(applied_turn("point-in-rectangle",i)[1].endswith("Resultado: "+("sim." if inside else "não.")))
            area=F(abs(round(np.linalg.det([[n,0],[a,d]]))),2)
            self.assertTrue(applied_turn("polygon-area",i)[1].endswith(f"{area} unidades²."))
            hit=x in range(0,n+1)
            result=f"sim, em {point((x,d))}." if hit else "não."
            self.assertTrue(applied_turn("axis-segment-intersection",i)[1].endswith("Resultado: "+result))
        self.assertEqual(seen,{"anti-horário","horário","colinear"})

    def test_bezier_and_easing_independent(self):
        for i in (1,5,11,250,1001,2001,3000):
            n,a,b,d=i+12,2+i%7,i%11-5,1+i%5
            t=F(d,6)
            points=[(n,b),(n+a,b+d),(n+2*a,b-d),(n+3*a,b)]
            for skill,controls in (("lerp-position",points[:2]),("bezier-quadratic",points[:3]),
                                   ("bezier-cubic",points),("de-casteljau",points[:3])):
                expected=casteljau(controls,t)
                self.assertTrue(applied_turn(skill,i)[1].endswith(point(expected)+"."),skill)
                for j in range(2):
                    self.assertLessEqual(min(p[j] for p in controls),expected[j])
                    self.assertGreaterEqual(max(p[j] for p in controls),expected[j])
            # Hermite interpolation with zero endpoint slopes.
            value=n*(2*t**3-3*t**2+1)+(n+a)*(-2*t**3+3*t**2)
            self.assertTrue(applied_turn("smoothstep",i)[1].endswith(str(value)+"."))


class ProfilesTests(unittest.TestCase):
    def test_capacity_and_family_split(self):
        counts=Counter()
        prompts=set()
        families={}
        ids=set()
        for row in c.records(250,PENDING,profile="applied"):
            c.validate(row)
            counts[row["subject"],row["split"]]+=1
            self.assertNotIn(row["id"],ids)
            ids.add(row["id"])
            self.assertEqual(families.setdefault(row["family"],row["split"]),row["split"])
            prompt=row["messages"][0]["text"]
            self.assertNotIn(prompt,prompts)
            prompts.add(prompt)
        self.assertEqual(len(SKILLS),32)
        self.assertEqual(len(ids),9984)
        self.assertEqual(len(families),96)
        self.assertEqual(set(counts),{(s,t) for s in c.APPLIED_SUBJECTS for t in corpus.SPLITS})

    def test_full_profile_pinned_compatibility(self):
        with TemporaryDirectory() as tmp:
            root=Path(tmp)
            prev=c.export(root/"combined",2,APPROVED,profile="combined")
            old=list(c.verified_rows(root/"combined",prev["sha256"]))
            full=c.export(root/"full",2,APPROVED,profile="full")
            rows=list(c.verified_rows(root/"full",full["sha256"]))
            self.assertEqual(rows[:len(old)],old)
            self.assertEqual(len(rows),357)
            self.assertEqual(len(c.profile_subjects("full")),19)
            self.assertEqual(full["manifest"]["generator"],c.FULL_GENERATOR)
            pending=c.export(root/"applied",1,PENDING,profile="applied")
            with self.assertRaisesRegex(ValueError,"human review"):
                next(c.verified_rows(root/"applied",pending["sha256"]))
            doc=full["manifest"]
            doc["generator"]=c.COMBINED_GENERATOR
            path=root/"full"/"manifest.json"
            path.unlink()
            pin=campaign.save(path,doc)
            with self.assertRaises(ValueError):
                next(c.verified_rows(root/"full",pin))

    def test_mask_and_metadata(self):
        row=next(c.records(1,PENDING,profile="applied"))
        expected=tokenizer.encode(" "+row["messages"][1]["text"],boundaries=False)+[tokenizer.EOS]
        for context in (2,16,64):
            ids=[t for _,y,mask in instruction_data.response_windows(row,context=context)
                 for t,m in zip(y,mask) if m]
            self.assertEqual(ids,expected)
        with self.assertRaises(ValueError):
            c.validate(dict(row,generator=c.ADVANCED_GENERATOR))
        with self.assertRaises(ValueError):
            c.validate(dict(row,variant=2001))
