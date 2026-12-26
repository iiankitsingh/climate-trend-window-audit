import unittest
from fractions import Fraction as F
from robust import ols,sen,leave_one_out
class Controls(unittest.TestCase):
    def test_linear(self):
        x=[2000,2001,2005,2010];y=[F(i-2000,50) for i in x]
        self.assertEqual(ols(x,y),F(1,5));self.assertEqual(sen(x,y),F(1,5))
    def test_rebase(self):
        x=[1990,1992,2005];y=list(map(F,[".2",".7",".4"]))
        for method in (ols,sen):self.assertEqual(method(x,y),method(x,[i+1000 for i in y]))
    def test_constant(self):
        for method in (ols,sen):self.assertEqual(method([1,3,5],[F(1)]*3),0)
    def test_outlier(self):
        x=[0,1,2,3,4];y=list(map(F,[0,1,2,3,1000]))
        self.assertEqual(sen(x,y),10);self.assertNotEqual(ols(x,y),10)
    def test_omission_keeps_year_gaps(self):
        x=[2000,2001,2005,2010];y=[F(t-2000,10) for t in x]
        self.assertEqual(leave_one_out(x,y),[(t,F(1)) for t in x])
    def test_duplicate_year_rejected(self):
        with self.assertRaises(ValueError):ols([1,1],[F(1),F(2)])
        with self.assertRaises(AssertionError):sen([1,1],[F(1),F(2)])
if __name__=="__main__":unittest.main()
