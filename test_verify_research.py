import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from verify_research import audit_json, digest_check, exact_files


class VerificationControls(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.a, self.b = self.root / "a", self.root / "b"
        self.a.mkdir()
        self.b.mkdir()

    def test_exact_inventory_and_bytes(self):
        for d in (self.a, self.b):
            (d / "one.csv").write_text("1\n")
        self.assertEqual(exact_files(self.a, self.b), 1)
        (self.b / "one.csv").write_text("2\n")
        with self.assertRaises(ValueError):
            exact_files(self.a, self.b)
        (self.b / "one.csv").unlink()
        with self.assertRaises(ValueError):
            exact_files(self.a, self.b)

    def test_extra_output_rejected(self):
        (self.b / "extra.csv").touch()
        with self.assertRaises(ValueError):
            exact_files(self.a, self.b)

    def test_audit_roundoff_allowed_only_for_declared_fields(self):
        x, y = self.a / "audit.json", self.b / "audit.json"
        x.write_text(json.dumps({"count": 400, "delta": 1e-12}))
        y.write_text(json.dumps({"count": 400, "delta": 2e-12}))
        audit_json(x, y, {"delta": 1e-10})
        for bad in (1e-10, -1e-12, float("nan"), float("inf"), True):
            y.write_text(json.dumps({"count": 400, "delta": bad}))
            with self.assertRaises(ValueError):
                audit_json(x, y, {"delta": 1e-10})
        y.write_text(json.dumps({"count": 399, "delta": 1e-12}))
        with self.assertRaises(ValueError):
            audit_json(x, y, {"delta": 1e-10})

    def test_missing_audit_field_rejected(self):
        x, y = self.a / "audit.json", self.b / "audit.json"
        x.write_text('{"count": 1, "delta": 0}')
        y.write_text('{"count": 1}')
        with self.assertRaises(ValueError):
            audit_json(x, y, {"delta": 1e-10})

    def test_manifest_rejects_changed_source(self):
        src = self.a / "source.csv"
        src.write_bytes(b"123")
        manifest = self.a / "manifest"
        manifest.write_text(f"{hashlib.sha256(b'123').hexdigest()}  source.csv\n")
        digest_check(self.a, manifest)
        src.write_bytes(b"124")
        with self.assertRaises(ValueError):
            digest_check(self.a, manifest)


if __name__ == "__main__":
    unittest.main()
