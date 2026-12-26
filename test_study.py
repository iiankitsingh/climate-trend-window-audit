import unittest
import math
import tempfile
from pathlib import Path
import study

class Tests(unittest.TestCase):
    def test_linear_slope_and_hac(self):
        x=list(range(1970,2026));y=[.017*(t-1970)+.2 for t in x]
        b,se,lo,hi=study.fit(x,y,3)
        self.assertAlmostEqual(b,.17,places=12)
        self.assertLess(se,1e-13)

    def test_offset_invariance(self):
        x=list(range(1980,2026));y=[.02*t+math.sin(t) for t in range(len(x))]
        a=study.fit(x,y,5);b=study.fit(x,[u+1000 for u in y],5)
        for z,w in zip(a,b):self.assertAlmostEqual(z,w,places=10)

    def test_source_cohort(self):
        raw,rebase=study.series(Path(__file__).parent)
        self.assertEqual(len(raw),10)
        for v in rebase.values():
            self.assertEqual(set(v),set(range(1880,2026)))
            self.assertNotIn(2026,v)
            self.assertAlmostEqual(sum(v[y] for y in range(1991,2021))/30,0,places=12)

    def test_positive_and_negative_window(self):
        years=list(range(30));values=list(range(30))
        self.assertAlmostEqual(study.fit(years,values,3)[0],10)
        self.assertAlmostEqual(study.fit(years,[-x for x in values],3)[0],-10)

    def test_output_rows(self):
        import csv
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);study.build(Path(__file__).parent,p)
            for name,count in (('rolling_30y.csv',351),('trends.csv',96),('annual_rebased.csv',146)):
                with (p/name).open(newline='') as f:
                    self.assertEqual(len(list(csv.DictReader(f))),count)

if __name__=="__main__":unittest.main()
