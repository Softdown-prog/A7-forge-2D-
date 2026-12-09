import math
import os
import unittest
from copy import deepcopy
from unittest.mock import patch
from a7_runtime import neural_engine as eng
from a7_runtime.neural import train, dataset
from a7_runtime import neural_backup as backup


class EngineTests(unittest.TestCase):
    def test_finite_difference_and_loss(self):
        w=eng.initial_weights(729)
        self.assertEqual(sum(a*b for a,b in zip(eng.WIDTHS,eng.WIDTHS[1:]))+sum(eng.WIDTHS[1:]),2400)
        model=eng.make_engine("python",w)
        rows=[[float(i==j) for i in range(36)] for j in range(8)]
        gradients=model.gradients(rows)
        eps=1e-5
        for k in (0,2,4,6):
            for i,j in ((0,0),(1,1)):
                plus,minus=deepcopy(w),deepcopy(w)
                plus[k][i][j]+=eps
                minus[k][i][j]-=eps
                numeric=(eng.PythonEngine(plus).loss(rows)-eng.PythonEngine(minus).loss(rows))/(2*eps)
                self.assertAlmostEqual(numeric,gradients[k][i][j],places=7)
        for k in (1,3,5,7):
            plus,minus=deepcopy(w),deepcopy(w)
            plus[k][0]+=eps
            minus[k][0]-=eps
            numeric=(eng.PythonEngine(plus).loss(rows)-eng.PythonEngine(minus).loss(rows))/(2*eps)
            self.assertAlmostEqual(numeric,gradients[k][0],places=7)
        before=model.loss(rows)
        for _ in range(10):
            model.step(rows,.05)
        self.assertLess(model.loss(rows),before)

    def test_resume_and_legacy(self):
        data=dataset([(f"{i:064x}",[float(j==i) for j in range(36)]) for i in range(20)])
        first=train(data,None,2,10,backend="python")
        second=train(data,first,2,10,backend="python")
        direct=train(data,None,4,10,backend="python")
        self.assertEqual(second["weights"],direct["weights"])
        self.assertEqual(second["step"],4)
        backup.validate(data,second)
        legacy={k:v for k,v in first.items() if k not in ("engine","backend")}
        legacy["tensorflow"]="2.21.0"
        backup.validate(data,legacy)
        with patch.dict(os.environ,{"A7_NEURAL_ALLOW_LEGACY":"0"}):
            with self.assertRaises(ValueError):
                train(data,legacy,2,10,backend="python")
        with patch.dict(os.environ,{"A7_NEURAL_ALLOW_LEGACY":"1"}):
            migrated=train(data,legacy,2,10,backend="python")
        self.assertEqual(migrated["weights"],second["weights"])
        self.assertEqual(migrated["step"],4)
        backup.validate(data,migrated)

    def test_probe_failure_and_explicit_python(self):
        with patch.dict(os.environ,{"A7_NEURAL_BACKEND":"auto"}):
            with patch("a7_runtime.neural_engine.subprocess.run") as probe:
                probe.return_value.returncode=-4
                self.assertEqual(eng.select_backend(),"python")
        with patch.dict(os.environ,{"A7_NEURAL_BACKEND":"numpy"}):
            with patch("a7_runtime.neural_engine.subprocess.run") as probe:
                probe.return_value.returncode=-4
                with self.assertRaises(ValueError):
                    eng.select_backend()
        with patch.dict(os.environ,{"A7_NEURAL_BACKEND":"python"}):
            with patch("a7_runtime.neural_engine.subprocess.run") as probe:
                self.assertEqual(eng.select_backend(),"python")
                probe.assert_not_called()

    def test_bad_weights(self):
        w=eng.initial_weights(729)
        w[0][0][0]=math.nan
        with self.assertRaises(ValueError):
            eng.make_engine("python",w)
