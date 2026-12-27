import unittest
from fractions import Fraction as F
from analyze import fit, run, ROOT
from audit import oracle, check


class TestFits(unittest.TestCase):
    def test_straight_line(self):
        data={t:F(t,10) for t in range(1880,2026)}
        r=fit(data,1950,1980)
        self.assertEqual(r["single_slope"],1)
        self.assertEqual(r["continuous_change"],0)
        self.assertEqual(r["separate_change"],0)
        self.assertEqual(r["continuous_sse"],0)

    def test_known_continuous_hinge(self):
        data={t:F(t-1980,10)+F(max(t-1980,0),5) for t in range(1880,2026)}
        r=fit(data,1950,1980)
        self.assertEqual(r["continuous_pre"],1)
        self.assertEqual(r["continuous_post"],3)
        self.assertEqual(r["continuous_sse"],0)
        self.assertEqual(r["separate_intercept_jump"],0)
        self.assertEqual(r,oracle(data,1950,1980))

    def test_level_shift_is_not_a_hinge(self):
        data={t:F(t-1980,10)+5*(t>1980) for t in range(1880,2026)}
        r=fit(data,1950,1980)
        self.assertEqual(r["separate_change"],0)
        self.assertEqual(r["separate_sse"],0)
        self.assertEqual(r["separate_intercept_jump"],5)
        self.assertGreater(r["continuous_sse"],0)
        self.assertEqual(r,oracle(data,1950,1980))

    def test_baseline_invariant(self):
        data={t:F((t%7)**2,17)+F(t,10) for t in range(1880,2026)}
        self.assertEqual(fit(data,1880,2005),fit({t:y+F(137,9) for t,y in data.items()},1880,2005))

    def test_full_matrix(self):
        r,s=run(ROOT.parent/"data")
        self.assertEqual(len(r),96)
        self.assertEqual(len(s),6)
        for x in r:
            self.assertLessEqual(x["separate_sse"],x["continuous_sse"])
            self.assertLessEqual(x["continuous_sse"],x["single_sse"])

    def test_frozen_audit(self):
        check(ROOT.parent/"data",ROOT/"results")


if __name__=="__main__":
    unittest.main()
