from fractions import Fraction
import unittest
from study import slope, overlap, exact_rank, summarize, SCALE

class Controls(unittest.TestCase):
    def test_linear(self):
        for n in (20,30,40,50,60):
            self.assertEqual(slope([i*15000 for i in range(n)]),Fraction(3,20))
    def test_constant_and_offset(self):
        self.assertEqual(slope([9_000_000]*20),0)
        self.assertEqual(slope([12000,70000,-43000]),slope([12000+1000000,70000+1000000,-43000+1000000]))
    def test_overlap_boundaries(self):
        self.assertEqual(overlap(1880,1909,1910,1939),0)
        self.assertEqual(overlap(1880,1909,1909,1938),1)
        self.assertEqual(overlap(1996,2025,1996,2025),30)
    def test_exact_ties(self):
        self.assertEqual(exact_rank([Fraction(2),Fraction(3),Fraction(2)],Fraction(2)),2)
        rows=[(s,s+19,Fraction(1)) for s in range(1880,1920)]
        a=summarize(rows)
        self.assertEqual((a[6],a[7],a[12],a[13],a[-2],a[-1]),(1,40,1,21,40,20))
    def test_invalid_slope(self):
        with self.assertRaises(ValueError):slope([1])

if __name__=='__main__':unittest.main()
