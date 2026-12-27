import unittest
import numpy as np
from analyze import calculate

class CovarianceTests(unittest.TestCase):
    def setUp(self):
        self.t=list(range(2000,2020))
        self.a=[(i%5)**2/7 + i/10 for i in range(20)]
        self.b=[(i%3)**2/8 - i/12 for i in range(20)]

    def test_identical(self):
        for lag in (0,1,3,5,10):
            r=calculate(self.t,self.a,self.a,lag)
            self.assertAlmostEqual(r[4],0)
            self.assertGreater(r[5],0)
            self.assertAlmostEqual(r[1],r[3])

    def test_negated(self):
        for lag in (0,1,3,5,10):
            r=calculate(self.t,self.a,[-x for x in self.a],lag)
            self.assertAlmostEqual(r[4],2*r[1]**0.5)
            self.assertAlmostEqual(r[10],2**0.5)

    def test_offset_invariant(self):
        r=calculate(self.t,self.a,self.b,3)
        s=calculate(self.t,[x+10 for x in self.a],[x-5 for x in self.b],3)
        np.testing.assert_allclose(r,s,rtol=1e-10,atol=1e-12)

    def test_swap(self):
        r=calculate(self.t,self.a,self.b,5)
        s=calculate(self.t,self.b,self.a,5)
        self.assertAlmostEqual(r[0],-s[0])
        self.assertAlmostEqual(r[1],s[2])
        np.testing.assert_allclose(r[3:6],s[3:6])

    def test_flat(self):
        r=calculate(self.t,[0.]*20,[2.]*20,3)
        self.assertEqual(r[:6],(0.,)*6)
        self.assertIsNone(r[10]); self.assertIsNone(r[11])

    def test_nonoverlap_scores_lag_zero(self):
        a=[1.,-2.,1.]+[0.]*17
        b=[0.]*5+[1.,-2.,1.]+[0.]*12
        r=calculate(self.t,a,b,0)
        self.assertAlmostEqual(r[3],0)
        self.assertAlmostEqual(r[10],1)

    def test_reject_unmatched(self):
        with self.assertRaises(ValueError): calculate(self.t,self.a,self.b[:-1],3)
        with self.assertRaises(ValueError): calculate(self.t[:-1]+[2021],self.a,self.b,3)
        with self.assertRaises(ValueError): calculate(self.t,self.a,[float('nan')]*20,3)

if __name__=='__main__': unittest.main()
