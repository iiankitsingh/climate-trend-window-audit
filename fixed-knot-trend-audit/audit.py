"""Independent exact centered-moment/projected-hinge oracle for saved fits."""
import argparse
import csv
import json
from fractions import Fraction as F
from pathlib import Path

from analyze import ROOT, SOURCES, STARTS, KNOTS, load


def mean(seq):
    return sum(seq, F(0))/len(seq)


def centered_cross(x, y):
    # Equivalent pairwise identity, evaluated through independent raw moments.
    return sum(a*b for a,b in zip(x,y)) - sum(x)*sum(y)/len(x)


def line(x, y):
    slope = centered_cross(x,y)/centered_cross(x,x)
    intercept = mean(y)-slope*mean(x)
    sse = centered_cross(y,y)-slope*centered_cross(x,y)
    return intercept,slope,sse


def oracle(annual, start, knot):
    x = [F(t-knot) for t in range(start, 2026)]
    y = [annual[t] for t in range(start,2026)]
    hinge = [max(F(0), t) for t in x]
    ay, by, sse0 = line(x,y)
    ah, bh, sh = line(x,hinge)
    ry = [v-ay-by*t for t,v in zip(x,y)]
    rh = [v-ah-bh*t for t,v in zip(x,hinge)]
    c = sum(a*b for a,b in zip(ry,rh))/sh
    b = by-c*bh
    sse1 = sum((r-c*h)**2 for r,h in zip(ry,rh))
    l = [i for i,t in enumerate(x) if t<=0]
    r = [i for i,t in enumerate(x) if t>0]
    al,bl,sl = line([x[i] for i in l],[y[i] for i in l])
    ar,br,sr = line([x[i] for i in r],[y[i] for i in r])
    return dict(single_slope=10*by, single_sse=sse0,
                continuous_pre=10*b, continuous_post=10*(b+c),
                continuous_change=10*c, continuous_sse=sse1,
                continuous_sse_reduction=sse0-sse1,
                separate_pre=10*bl,separate_post=10*br,
                separate_change=10*(br-bl),separate_sse=sl+sr,
                separate_sse_reduction=sse0-sl-sr,
                separate_intercept_jump=ar-al)


def check(data, out):
    rows = json.loads((out/"fits.json").read_text())
    expected_keys = {(s,a,k) for s in SOURCES for a in STARTS for k in KNOTS}
    assert len(rows)==len(expected_keys)==96
    assert {(r["source"],r["start"],r["knot"]) for r in rows}==expected_keys
    annual = {s:load(s,data) for s in SOURCES}
    fits = {}
    count = 0
    for row in rows:
        key = (row["source"],row["start"],row["knot"])
        expected = oracle(annual[key[0]],*key[1:])
        assert set(row)==set(expected)|{"source","start","knot","sse_rank"}
        for field,v in expected.items():
            assert F(row[field])==v,(key,field)
            count+=1
        assert 0<=expected["separate_sse"]<=expected["continuous_sse"]<=expected["single_sse"]
        fits[key]=expected
    for row in rows:
        s,a,k = row["source"],row["start"],row["knot"]
        assert row["sse_rank"]==1+sum(fits[s,a,t]["continuous_sse"]<fits[s,a,k]["continuous_sse"] for t in KNOTS)
    summary=json.loads((out/"summary.json").read_text())
    assert len(summary)==6
    assert {(r["region"],r["start"]) for r in summary}=={(r,a) for r in ("global","north","south") for a in STARTS}
    def sign(x):return (x>0)-(x<0)
    for r in summary:
        region,a=r["region"],r["start"]
        src={s:[fits[s+"_"+region,a,k] for k in KNOTS] for s in ("nasa","noaa")}
        for s,vals in src.items():
            assert r[s+"_min_sse_knots"]==[k for k,v in zip(KNOTS,vals) if v["continuous_sse"]==min(w["continuous_sse"] for w in vals)]
            assert F(r[s+"_min_change"])==min(v["continuous_change"] for v in vals)
            assert F(r[s+"_max_change"])==max(v["continuous_change"] for v in vals)
            assert r[s+"_model_sign_agreement"]==sum(sign(v["continuous_change"])==sign(v["separate_change"]) for v in vals)
        for mode in ("continuous","separate"):
            assert r[mode+"_sign_agreement"]==sum(sign(n[mode+"_change"])==sign(o[mode+"_change"]) for n,o in zip(src["nasa"],src["noaa"]))
    with (out/"fits.csv").open(newline="") as f:
        csv_rows=list(csv.DictReader(f))
    assert len(csv_rows)==len(rows)
    for j,c in zip(rows,csv_rows):
        assert set(c)==set(j)
        for field,v in j.items():
            assert c[field]==(f"{float(F(v)):.12f}" if field in fits[j["source"],j["start"],j["knot"]] else str(v))
    print(f"Independent exact audit: {count} model fields, 96 ranks, 60 summary fields, {len(csv_rows)} CSV rows")


if __name__ == "__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--data",type=Path,default=ROOT.parent/"data")
    p.add_argument("--out",type=Path,default=ROOT/"results")
    a=p.parse_args()
    check(a.data,a.out)
