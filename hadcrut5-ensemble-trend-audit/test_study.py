import tempfile,unittest
from pathlib import Path
from fractions import Fraction as F
import numpy as np
from study import exact_slopes,independent_slopes,rank_gap,pct,load
class Tests(unittest.TestCase):
    def test_known_slopes(self):
        rows=[[i*3+5,42-i*2,1] for i in range(30)]
        self.assertEqual(exact_slopes(rows,10),[3,-2,0])
    def test_translation(self):
        rows=[[i*i,2*i] for i in range(30)]
        self.assertEqual(exact_slopes(rows,100),exact_slopes([[a+3377,b-894] for a,b in rows],100))
    def test_tie(self):
        self.assertEqual(rank_gap([F(2),F(1),F(2)],2),(1,2,0))
        self.assertEqual(rank_gap([F(2),F(1),F(2)],1),(3,1,-1))
    def test_quantile(self):
        self.assertEqual(pct([F(0),F(1),F(2),F(3)],F(1,4)),F(3,4))
    def test_independent(self):
        rng=np.random.default_rng(3287)
        rows=rng.integers(-1000,2000,size=(30,20))
        np.testing.assert_allclose([float(v) for v in exact_slopes(rows.tolist(),10)],independent_slopes(rows/10),atol=1e-10,rtol=0)
    def test_bad_schema(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"bad.csv";p.write_text("Time,Realization 1\n1880,1.0\n")
            with self.assertRaises(AssertionError):load(p)
