import unittest
import numpy as np
from fractions import Fraction as F
from study import ols, sen, SCALE
class Tests(unittest.TestCase):
    def test_linear(self):
        x=np.arange(5); y=(2*x+1)*SCALE
        self.assertEqual(ols(x,y),20); self.assertEqual(sen(x,y),20)
    def test_gap(self):
        x=np.array([0,1,4,8]); y=3*x*SCALE
        self.assertEqual(ols(x,y),30); self.assertEqual(sen(x,y),30)
    def test_even_median(self):
        x=np.arange(4); y=np.array([0,3,2,4])*SCALE
        self.assertEqual(sen(x,y),F(35,3))
    def test_ties(self):
        x=np.arange(5); y=np.array([0,0,0,1,1])*SCALE
        self.assertEqual(sen(x,y),F(35,12))
    def test_shift(self):
        x=np.arange(5); y=np.array([3,1,4,1,5])*SCALE
        for f in (ols,sen): self.assertEqual(f(x,y),f(x,y+10*SCALE))
    def test_precision(self):
        x=np.arange(4); y=np.array([0,1,2,3],np.int64)
        self.assertEqual(sen(x,y),F(10,SCALE))
    def test_one_outlier(self):
        x=np.arange(9); y=x*SCALE; y[-1]+=100*SCALE
        self.assertEqual(sen(x,y),10); self.assertGreater(ols(x,y),10)
if __name__=='__main__': unittest.main()
