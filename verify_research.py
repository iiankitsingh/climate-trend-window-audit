"""Recompute all seven archived studies without rewriting the checkout."""
from pathlib import Path
import hashlib
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
ENV = dict(os.environ, PYTHONOPTIMIZE="", PYTHONDONTWRITEBYTECODE="1")
for variable in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    ENV[variable] = "1"


def run(cwd, *args):
    print(f"[{cwd.name}] {' '.join(map(str, args))}", flush=True)
    subprocess.run([sys.executable, *map(str, args)], cwd=cwd, env=ENV, check=True)


def exact_files(expected, actual, names=None):
    if names is None:
        names = sorted(p.name for p in expected.iterdir() if p.is_file())
        if set(names) != {p.name for p in actual.iterdir() if p.is_file()}:
            raise ValueError(f"Output inventory differs: {actual}")
    for name in names:
        if (expected / name).read_bytes() != (actual / name).read_bytes():
            raise ValueError(f"Byte mismatch: {expected.name}/{name}")
    return len(names)


def audit_json(expected, actual, thresholds):
    want = json.loads(expected.read_text())
    got = json.loads(actual.read_text())
    if set(want) != set(got):
        raise ValueError(f"Audit field inventory mismatch: {actual.name}")
    for key in want:
        if key in thresholds:
            for v in (want[key], got[key]):
                if type(v) not in (float, int) or not math.isfinite(v) or not 0 <= v < thresholds[key]:
                    raise ValueError(f"Audit bound exceeded: {actual.name}/{key}={v}")
        elif got[key] != want[key]:
            raise ValueError(f"Audit field mismatch: {actual.name}/{key}")


def digest_check(base, manifest):
    for line in manifest.read_text().splitlines():
        digest, name = line.split(maxsplit=1)
        path = base / name
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Checksum mismatch: {path}")


def main():
    if not __debug__:
        raise RuntimeError("Run without -O: original regression audits contain assertions.")
    with tempfile.TemporaryDirectory(prefix="climate-replay-") as tmp:
        out = Path(tmp)
        exact_count = 0
        digest_check(ROOT, ROOT / "SOURCES.sha256")
        digest_check(ROOT, ROOT / "FROZEN.sha256")
        orig = out / "original"
        run(ROOT, "-m", "unittest", "-v")
        run(ROOT, "study.py", "--source", ROOT, "--out", orig)
        run(ROOT, "audit.py", "--source", ROOT, "--out", orig)
        run(ROOT, "figure.py", orig, orig / "climate-trends.svg")
        run(ROOT, "audit_strict.py", "--source", ROOT, "--out", orig)
        exact_count += exact_files(ROOT / "results", orig)
        for study_dir, runner, audit_args in [
            ("estimator-robustness", "robust.py", lambda dest: (ROOT, dest)),
            ("calendar-month-decomposition", "study.py", lambda dest: ("--source", ROOT, "--out", dest)),
            ("historical-window-ranking", "study.py", lambda dest: ("--out", dest)),
        ]:
            cwd = ROOT / study_dir
            dest = out / study_dir
            run(cwd, "-m", "unittest", "-v")
            args = ("--out", dest) if study_dir == "historical-window-ranking" else ("--source", ROOT, "--out", dest)
            run(cwd, runner, *args)
            run(cwd, "audit.py", *audit_args(dest))
            exact_count += exact_files(cwd / "results", dest)
        ensemble = ROOT / "hadcrut5-ensemble-trend-audit"
        dest = out / ensemble.name
        digest_check(ensemble / "data", ensemble / "data/SOURCES.sha256")
        run(ensemble, "-m", "unittest", "-v", "test_study")
        run(ensemble, "study.py", ensemble / "data", dest)
        run(ensemble, "rank_audit.py", ensemble / "data", dest)
        run(ensemble, "figure.py", dest)
        expected = ensemble / "results"
        if {p.name for p in expected.iterdir() if p.is_file()} != {p.name for p in dest.iterdir() if p.is_file()}:
            raise ValueError("Ensemble output inventory differs")
        exact_count += exact_files(expected, dest, ["windows.csv", "member_slopes.csv", "recent_ranks.csv", "rank_summary.json", "trend-ensemble.svg"])
        audit_json(expected / "audit.json", dest / "audit.json", {"max_abs_slope_delta": 1e-10, "max_abs_summary_delta": 1e-6})
        audit_json(expected / "rank-audit.json", dest / "rank-audit.json", {"max_absolute_rounded_gap_delta": 1e-10})
        # The estimator runner writes fixed output names; isolate its entire study.
        source = ROOT / "hadcrut-estimator-sensitivity"
        copied = out / source.name
        shutil.copytree(source, copied)
        digest_check(copied, copied / "SOURCE.sha256")
        for name in ("member_slopes.csv", "recent_ranks.csv", "leave_one_out.csv"):
            (copied / name).unlink()
        run(copied, "-m", "unittest", "-v")
        run(copied, "study.py")
        run(copied, "audit.py", dest / "member_slopes.csv")
        digest_check(copied, copied / "replay.sha256")
        exact_count += exact_files(source, copied, ["member_slopes.csv", "recent_ranks.csv", "leave_one_out.csv"])
        paired = ROOT / "paired-trend-covariance"
        paired_out = out / paired.name
        digest_check(paired, paired / "PROTOCOL.sha256")
        run(paired, "-m", "unittest", "-v")
        run(paired, "analyze.py", "--source", ROOT, "--out", paired_out)
        exact_count += exact_files(paired / "results", paired_out)
        print(f"PASS: seven studies; {exact_count} byte-identical outputs; two ensemble audit JSON reports meet their original numerical bounds.", flush=True)


if __name__ == "__main__":
    main()
