"""Temporary-copy controls for the original historical report completeness."""
import contextlib
import csv
import hashlib
import io
import json
from pathlib import Path
import shutil
import tempfile
import unittest

import audit
import audit_strict as strict


class StrictAuditTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.out = Path(self.temp.name) / "results"
        shutil.copytree(strict.ROOT / "results", self.out)

    def change_csv(self,name,change):
        path=self.out/name
        with path.open(newline="",encoding="utf-8") as f:
            reader=csv.DictReader(f); records=list(reader); fields=reader.fieldnames
        change(records)
        with path.open("w",newline="",encoding="utf-8") as f:
            writer=csv.DictWriter(f,fieldnames=fields,lineterminator="\n"); writer.writeheader(); writer.writerows(records)

    def old_passes(self):
        with contextlib.redirect_stdout(io.StringIO()): audit.audit(strict.ROOT,self.out)

    def fails(self,message,root=strict.ROOT):
        with self.assertRaisesRegex(ValueError,message): strict.verify(root,self.out)

    def test_original_read_only(self):
        before={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in self.out.iterdir()}
        with contextlib.redirect_stdout(io.StringIO()) as output: strict.verify(strict.ROOT,self.out)
        self.assertIn("96 exact slope and matrix HAC intervals",output.getvalue())
        self.assertIn("6 contrasts and 3 rolling summaries",output.getvalue())
        self.assertEqual(before,{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in self.out.iterdir()})

    def test_duplicate_trend_replaces_group(self):
        self.change_csv("trends.csv",lambda r:r.__setitem__(-1,r[0].copy()))
        self.old_passes(); self.fails("Duplicate trend key")

    def test_duplicate_rolling_replaces_region_window(self):
        self.change_csv("rolling_30y.csv",lambda r:r.__setitem__(-1,r[0].copy()))
        self.old_passes(); self.fails("Duplicate rolling key")

    def test_sample_size_drift(self):
        self.change_csv("trends.csv",lambda r:r[0].update(n="55"))
        self.old_passes(); self.fails("Wrong sample size")

    def test_missing_hac_protocol_lag(self):
        self.change_csv("trends.csv",lambda r:r[0].update(hac_lag="4"))
        self.fails("Missing or unexpected trend keys")

    def test_missing_annual_year(self):
        self.change_csv("annual_rebased.csv",lambda r:r.pop())
        self.fails("Missing or unexpected annual keys")

    def test_duplicate_contrast_replaces_group(self):
        self.change_csv("contrasts.csv",lambda r:r.__setitem__(-1,r[0].copy()))
        self.old_passes(); self.fails("Duplicate contrast key")

    def test_incorrect_contrast_ratio(self):
        self.change_csv("contrasts.csv",lambda r:r[0].update(ratio="1"))
        self.old_passes(); self.fails("Numerical mismatch: contrast")

    def test_summary_wrong_rank(self):
        path=self.out/"rolling_summary.json"; values=json.loads(path.read_text())
        values["south"]["latest_ordinal_leq"][0]=117; path.write_text(json.dumps(values))
        self.old_passes(); self.fails("Summary count/rank mismatch: south/latest_ordinal_leq")

    def test_summary_wrong_correlation(self):
        path=self.out/"rolling_summary.json"; values=json.loads(path.read_text())
        values["global"]["slope_correlation"]=0.9; path.write_text(json.dumps(values))
        self.old_passes(); self.fails("Numerical mismatch: global/slope_correlation")

    def test_source_identity_and_frozen_manifest(self):
        # Existing public files are copied to isolated local test directories only.
        root=Path(self.temp.name)/"source"
        shutil.copytree(strict.ROOT/"data",root/"data")
        for name in ("SOURCES.sha256","FROZEN.sha256","PROTOCOL.md","study.py"): shutil.copyfile(strict.ROOT/name,root/name)
        self.assertEqual(strict.verify_original_source(root),13)
        path=root/"SOURCES.sha256"; path.write_text(path.read_text()+"\n")
        self.fails("Original manifest identity mismatch: SOURCES.sha256",root)
        shutil.copyfile(strict.ROOT/"SOURCES.sha256",path)
        path=root/"data"/"nasa_global.csv";path.write_text(path.read_text()+"\n")
        self.fails("Original source/frozen file mismatch: data/nasa_global.csv",root)
        shutil.copyfile(strict.ROOT/"data"/"nasa_global.csv",path)
        path=root/"FROZEN.sha256";path.write_text(path.read_text()+"\n")
        self.fails("Original manifest identity mismatch: FROZEN.sha256",root)

    def test_original_numeric_check_preserved(self):
        self.change_csv("trends.csv",lambda r:r[0].update(se="0.5"))
        with self.assertRaises(AssertionError): strict.verify(strict.ROOT,self.out)

    def test_exact_ties_and_zero_sign(self):
        from fractions import Fraction as F
        result=strict.paired_summary([(F(-1),F(-2)),(F(0),F(0)),(F(2),F(1)),(F(2),F(1))])
        self.assertEqual(result["latest_ordinal_leq"],[4,4])
        self.assertEqual(result["same_sign"],4)
        self.assertEqual(result["both_positive"],2)


if __name__=="__main__": unittest.main()
