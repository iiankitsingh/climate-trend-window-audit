import csv
import tempfile
import unittest
from pathlib import Path
from fractions import Fraction as F
from study import mean,slope,rank,season_value,load,main

SOURCE=Path(__file__).resolve().parent.parent / "nasa-monthly-seasonal-source"
if not SOURCE.exists():
    SOURCE=Path(__file__).resolve().parent.parent

class StudyTests(unittest.TestCase):
    def test_exact_slope_with_missing_calendar_year(self):
        self.assertEqual(slope([1990,1992,1995],[F(1,10),F(3,10),F(6,10)]),F(1))
    def test_mean_slope_decomposition_exacts(self):
        x=[2000,2001,2002]; a=[F(0),F(1),F(2)]; b=[F(4),F(3),F(0)]
        self.assertEqual(slope(x,[mean((u,v)) for u,v in zip(a,b)]),mean((slope(x,a),slope(x,b))))
    def test_competition_ranks(self):
        self.assertEqual(rank({1:F(3),2:F(3),3:F(2),4:F(1)}),{1:1,2:1,3:3,4:4})
    def test_cross_year_djf(self):
        rows={2019:tuple(map(F,range(12))),2020:tuple(map(F,range(12,24)))}
        self.assertEqual(season_value(rows,2020,"DJF"),F(12))
        self.assertEqual(season_value(rows,2020,"SON"),F(21))
    def test_source_year_and_hash(self):
        for s in ("global","north","south"):
            self.assertEqual(sorted(load(SOURCE,s)),list(range(1880,2026)))
    def test_all_output_counts(self):
        with tempfile.TemporaryDirectory() as d:
            main(SOURCE,Path(d))
            for file,n in (("monthly_slopes",108),("seasonal_slopes",36),("decomposition",9),("annual_reconstruction",438),("ranks",438),("rank_comparison",6)):
                with open(Path(d)/(file+".csv")) as f:
                    self.assertEqual(len(list(csv.DictReader(f))),n)

if __name__=="__main__": unittest.main()
