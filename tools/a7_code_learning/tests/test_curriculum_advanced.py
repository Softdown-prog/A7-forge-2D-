"""Independent exact/linear-algebra checks and profile interoperability."""
from collections import Counter
from fractions import Fraction
import math
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import numpy as np

from tools.a7_code_learning import curriculum as c, corpus, campaign
from tools.a7_code_learning.curriculum_math_advanced import SKILLS, advanced_turn
from tools.a7_code_learning import instruction_data, tokenizer
from .test_curriculum import PENDING, APPROVED


def p(x,y):
    return f"({x}, {y})"


def mat(m):
    return "[["+", ".join(str(v) for v in m[0])+"], ["+", ".join(str(v) for v in m[1])+"]]"


class ExactMathTests(unittest.TestCase):
    def test_algebra_and_functions(self):
        for i in (1,6,17,250,1001,1031,2001,2031,3000):
            n,a,b,d=i+2,2+i%7,i%11-5,1+i%5
            # Solve by substitution / exact arithmetic, including negative coefficients.
            self.assertTrue(advanced_turn("linear-equation",i)[1].endswith(f"x = {n}."))
            solved=np.linalg.solve([[1,1],[1,2]],[n+b,n+2*b])
            self.assertTrue(advanced_turn("linear-system",i)[1].endswith(p(*(int(x) for x in solved))+"."))
            for root in (n,-a):
                self.assertEqual((root-n)*(root+a),0)
                self.assertIn(f"x = {root}",advanced_turn("factored-quadratic",i)[1])
            self.assertTrue(advanced_turn("distributive",i)[1].endswith(f"({a+b})x + {a*n}."))
            self.assertGreater(-a*(n-1)+b,-a*n+b)
            self.assertLess(-a*(n+1)+b,-a*n+b)
            self.assertTrue(advanced_turn("linear-inequality",i)[1].endswith(f"x < {n}."))
            terms=[b+j*a for j in range(n)]
            self.assertTrue(advanced_turn("arithmetic-progression",i)[1].endswith(f"= {terms[-1]}."))
            self.assertTrue(advanced_turn("affine-value",i)[1].endswith(f"= {a*n+b}."))
            root=Fraction(n,a)
            self.assertEqual(a*root-n,0)
            self.assertTrue(advanced_turn("affine-zero",i)[1].endswith(f"= {root}."))
            inv=Fraction(n-b,a)
            self.assertEqual(a*inv+b,n)
            self.assertTrue(advanced_turn("inverse-function",i)[1].endswith(f"= {inv}."))
            self.assertTrue(advanced_turn("composition",i)[1].endswith(f"= {a*(n-d)+b}."))
            self.assertTrue(advanced_turn("quadratic-vertex",i)[1].endswith(p(n,b)+"."))
            x=-n if i%2 else n
            self.assertTrue(advanced_turn("piecewise",i)[1].endswith(f": {x+b if x<0 else a*x}."))

    def test_matrix_operations(self):
        for i in (1,6,55,1001,2001,3000):
            n,a,b,d=i+2,2+i%7,i%11-5,1+i%5
            A=np.array([[n,a],[b,d]],dtype=np.int64)
            B=np.array([[1,b],[a,d]],dtype=np.int64)
            self.assertTrue(advanced_turn("matrix-add",i)[1].endswith(mat(A+[[b,d],[a,1]])+"."))
            self.assertTrue(advanced_turn("matrix-multiply",i)[1].endswith(mat(A@B)+"."))
            self.assertTrue(advanced_turn("matrix-determinant",i)[1].endswith(f"= {round(np.linalg.det(A))}."))
            inv=np.array([[Fraction(1,a),Fraction(-n,a)],[0,1]],dtype=object)
            np.testing.assert_array_equal(np.array([[a,n],[0,1]],dtype=object)@inv,np.eye(2))
            self.assertTrue(advanced_turn("matrix-inverse",i)[1].endswith(mat(inv)+"."))
            self.assertTrue(advanced_turn("matrix-transpose",i)[1].endswith(mat(A.T)+"."))
            mv=np.array([[a,b],[d,1]])@np.array([n,b])
            self.assertTrue(advanced_turn("matrix-vector",i)[1].endswith(p(*mv)+"."))

    def test_vectors_and_coordinate_conventions(self):
        for i in (1,6,55,1001,2001,3000):
            n,a,b,d=i+2,2+i%7,i%11-5,1+i%5
            u,v=np.array([n,b]),np.array([a,d])
            self.assertTrue(advanced_turn("vector-add",i)[1].endswith(p(*(u+v))+"."))
            self.assertTrue(advanced_turn("vector-subtract",i)[1].endswith(p(*(u-v))+"."))
            self.assertTrue(advanced_turn("vector-dot",i)[1].endswith(f": {u@v}."))
            self.assertTrue(advanced_turn("vector-cross-2d",i)[1].endswith(f"= {round(np.linalg.det([u,v]))}."))
            self.assertTrue(advanced_turn("vector-norm",i)[1].endswith(f"= {int(math.hypot(3*n,-4*n))}."))
            w=np.array([a,1],dtype=object)
            projection=w*Fraction(int(u@w),int(w@w))
            self.assertEqual((u-projection)@w,0)
            self.assertTrue(advanced_turn("vector-projection",i)[1].endswith(p(*projection)+"."))
            mid=[Fraction(int(x),2) for x in u+v]
            self.assertTrue(advanced_turn("point-midpoint",i)[1].endswith(p(*mid)+"."))
            self.assertTrue(advanced_turn("point-distance",i)[1].endswith(f"é {int(math.dist((b,d),(b+3*n,d+4*n)))}."))
            self.assertTrue(advanced_turn("point-translation",i)[1].endswith(p(*(u+[a,-d]))+"."))
            center=np.array([1,-1])
            expected=center+np.diag([a,d])@(u-center)
            self.assertTrue(advanced_turn("point-scale-center",i)[1].endswith(p(*expected)+"."))
            rotation=np.array([[0,-1],[1,0]])
            self.assertTrue(advanced_turn("point-rotation",i)[1].endswith(p(*(rotation@u))+"."))
            # Screen coordinates invert mathematical y; clockwise visual rotation.
            flip=np.diag([1,-1])
            screen=flip@rotation.T@flip@u
            self.assertTrue(advanced_turn("canvas-rotation",i)[1].endswith(p(*screen)+"."))
            reflected=np.diag([-1,1])@u+[2*a,0]
            self.assertTrue(advanced_turn("point-reflection",i)[1].endswith(p(*reflected)+"."))
            S=np.diag([a,a,1])
            T=np.array([[1,0,d],[0,1,1],[0,0,1]])
            pos=(T@S@np.array([n,b,1]))[:2]
            self.assertTrue(advanced_turn("affine-order",i)[1].endswith(p(*pos)+"."))


class ProfilesTests(unittest.TestCase):
    def test_capacity_and_coverage(self):
        rows=c.records(250,PENDING,profile="advanced")
        counts=Counter()
        seen=set()
        ids=set()
        families={}
        for row in rows:
            c.validate(row)
            counts[row["subject"],row["split"]]+=1
            self.assertNotIn(row["id"],ids)
            ids.add(row["id"])
            self.assertEqual(families.setdefault(row["family"],row["split"]),row["split"])
            prompt=row["messages"][0]["text"]
            self.assertNotIn(prompt,seen)
            seen.add(prompt)
        self.assertEqual(len(SKILLS),32)
        self.assertEqual(len(ids),9984)
        self.assertEqual(len(families),96)
        self.assertEqual(set(counts),{(s,t) for s in c.ADVANCED_SUBJECTS for t in corpus.SPLITS})

    def test_profile_export_verification_and_old_default(self):
        with TemporaryDirectory() as tmp:
            root=Path(tmp)
            basic=c.export(root/"basic",2,APPROVED)
            old=list(c.verified_rows(root/"basic",basic["sha256"]))
            explicit=list(c.records(2,APPROVED,profile="basic"))
            self.assertEqual(old,explicit)
            self.assertEqual(len(old),101)
            self.assertEqual(basic["manifest"]["generator"],c.GENERATOR)
            for profile,n in (("advanced",128),("combined",229)):
                path=root/profile
                r=c.export(path,2,APPROVED,profile=profile)
                rows=list(c.verified_rows(path,r["sha256"]))
                self.assertEqual(len(rows),n)
                self.assertEqual(r["manifest"]["generator"],c.PROFILES[profile])
                if profile=="combined":
                    self.assertEqual(rows[:len(old)],old)
            doc=r["manifest"]
            doc["generator"]=c.GENERATOR
            path=root/"combined"/"manifest.json"
            path.unlink()
            pin=campaign.save(path,doc)
            with self.assertRaises(ValueError):
                next(c.verified_rows(root/"combined",pin))

    def test_instruction_windows_and_tamper(self):
        row=next(c.records(1,PENDING,profile="advanced"))
        pieces=list(instruction_data.response_windows(row,context=32))
        supervised=[t for _,y,mask in pieces for t,m in zip(y,mask) if m]
        self.assertEqual(supervised,tokenizer.encode(" "+row["messages"][1]["text"],boundaries=False)+[tokenizer.EOS])
        changed=dict(row,generator=c.GENERATOR)
        with self.assertRaises(ValueError):
            c.validate(changed)
        changed=dict(row,split="test")
        with self.assertRaises(ValueError):
            c.validate(changed)
        with self.assertRaises(ValueError):
            list(c.records(1,PENDING,profile="unknown"))
