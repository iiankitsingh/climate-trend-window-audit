"""Strict read-only coverage and summary audit of the original historical study."""
import argparse
import csv
from fractions import Fraction as F
import hashlib
from itertools import product
import json
import math
from pathlib import Path

import audit

ROOT = Path(__file__).resolve().parent
REGIONS = ("global", "north", "south")
NASA = tuple("nasa_" + r for r in REGIONS)
NOAA = tuple("noaa_" + r for r in (*REGIONS, "land", "ocean", "arctic", "antarctic"))
ORIGINAL = (*NASA, *NOAA)
DIFFERENCES = {"noaa_minus_nasa_" + r: ("noaa_" + r, "nasa_" + r) for r in REGIONS}
DIFFERENCES.update(land_minus_ocean=("noaa_land", "noaa_ocean"), arctic_minus_global=("noaa_arctic", "noaa_global"), antarctic_minus_global=("noaa_antarctic", "noaa_global"))
PERIODS = ((1970, 2025), (1996, 2025), (1880, 2025))
CONTRASTS = dict(land_over_ocean=("noaa_land", "noaa_ocean"), arctic_over_global=("noaa_arctic", "noaa_global"), antarctic_over_global=("noaa_antarctic", "noaa_global"))
YEARS = tuple(range(1880, 2026))
MANIFESTS = {
    "SOURCES.sha256": "2deac3e77cdb41778d8e72fa9ccd4c83e4555fb025c5a1498796ab7fec72d673",
    "FROZEN.sha256": "23bf0d142d60d28df19949fc708e086c0ddc81ff6301efd8faa8eefedc7759af",
}
HEADERS = {
    "annual_rebased.csv": ("year", *ORIGINAL),
    "trends.csv": ("series", "start", "end", "n", "hac_lag", "slope_c_per_decade", "se", "lo95", "hi95"),
    "rolling_30y.csv": ("region", "start", "end", "nasa_slope", "noaa_slope", "noaa_minus_nasa"),
    "contrasts.csv": ("contrast", "start", "end", "numerator_slope", "denominator_slope", "difference", "ratio"),
}


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_original_source(root):
    count = 0
    for name, expected in MANIFESTS.items():
        path = root / name
        require(digest(path) == expected, f"Original manifest identity mismatch: {name}")
        for line in path.read_text(encoding="utf-8").splitlines():
            sha, relative = line.split("  ", 1)
            require(digest(root / relative) == sha, f"Original source/frozen file mismatch: {relative}")
            count += 1
    return count


def rows(out, name):
    with (out / name).open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        require(reader.fieldnames == list(HEADERS[name]), f"Unexpected header: {name}")
        result = list(reader)
    require(all(None not in r and None not in r.values() for r in result), f"Malformed row: {name}")
    return result


def keyed(records, fields, expected, label):
    keys = [tuple(row[field] for field in fields) for row in records]
    require(len(keys) == len(set(keys)), f"Duplicate {label} key")
    require(set(keys) == expected, f"Missing or unexpected {label} keys")
    return dict(zip(keys, records))


def source(root):
    data = {}
    for name in ORIGINAL:
        values = {}
        if name.startswith("nasa_"):
            with (root / "data" / (name + ".csv")).open(newline="", encoding="utf-8") as f:
                next(f)
                pairs = [(int(r["Year"]), r["J-D"], [r[m] for m in "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()]) for r in csv.DictReader(f)]
        else:
            lines = (root / "data" / (name + ".asc")).read_text(encoding="utf-8").splitlines()
            pairs = [(int(cols[0]), cols[1], None) for cols in (line.split() for line in lines) if cols]
        for year, val, months in pairs:
            if year not in YEARS:
                continue
            require(year not in values, f"Duplicate source year: {name}")
            value = F(val)
            require(value != -999, f"Missing source measurement: {name}")
            if months is not None:
                require(len(months) == 12 and all(F(x) != -999 for x in months), f"Incomplete monthly coverage: {name}")
            values[year] = value
        require(set(values) == set(YEARS), f"Source year coverage: {name}")
        data[name] = values
    return data


def slope(data, start, end):
    n = end - start + 1
    # Center relative years exactly; constant rebasing cancels from OLS.
    center = F(n - 1, 2)
    xs = [i - center for i in range(n)]
    return 10 * sum(x * data[start + i] for i, x in enumerate(xs)) / sum(x*x for x in xs)


def close(actual, expected, label):
    require(math.isfinite(float(actual)) and math.isclose(float(actual), float(expected), rel_tol=1e-12, abs_tol=1e-12), f"Numerical mismatch: {label}")


def sign(value):
    return (value > 0) - (value < 0)


def paired_summary(pairs):
    a, b = zip(*pairs)
    n = len(a)
    d = [abs(x-y) for x,y in pairs]
    ac = [x-sum(a)/n for x in a]
    bc = [y-sum(b)/n for y in b]
    corr = float(sum(x*y for x,y in zip(ac,bc))) / math.sqrt(float(sum(x*x for x in ac)*sum(y*y for y in bc)))
    return dict(windows=n, same_sign=sum(sign(x)==sign(y) for x,y in pairs), both_positive=sum(x>0 and y>0 for x,y in pairs),
                mean_absolute_slope_difference=sum(d)/n, max_absolute_slope_difference=max(d), slope_correlation=corr,
                nasa_range=[min(a),max(a)], noaa_range=[min(b),max(b)], latest_slopes=[a[-1],b[-1]],
                latest_ordinal_leq=[sum(x<=a[-1] for x in a),sum(y<=b[-1] for y in b)])


def summary_check(actual, expected, label):
    require(isinstance(actual, dict) and actual.keys()==expected.keys(), f"Summary fields mismatch: {label}")
    for key, val in expected.items():
        actual_value = actual[key]
        full = f"{label}/{key}"
        if type(val) is int or (isinstance(val,list) and all(type(x) is int for x in val)):
            require(json.dumps(actual_value)==json.dumps(val), f"Summary count/rank mismatch: {full}")
        elif isinstance(val,list):
            require(isinstance(actual_value,list) and len(actual_value)==len(val), f"Summary list mismatch: {full}")
            for got,want in zip(actual_value,val): close(got,want,full)
        else:
            close(actual_value,val,full)


def verify(root=ROOT, out=None):
    root = Path(root)
    out = root / "results" if out is None else Path(out)
    require(__debug__, "Run without Python -O: the original independent audit uses assertions.")
    files = verify_original_source(root)
    data = source(root)
    annual = keyed(rows(out,"annual_rebased.csv"),("year",),{(str(y),) for y in YEARS},"annual")
    trend_keys = {(s,str(a),str(b),str(lag)) for s,(a,b),lag in product((*ORIGINAL,*DIFFERENCES),PERIODS,(3,5))}
    trends = keyed(rows(out,"trends.csv"),("series","start","end","hac_lag"),trend_keys,"trend")
    for (name,start,end,lag), record in trends.items():
        require(record["n"]==str(int(end)-int(start)+1), f"Wrong sample size: {name}/{start}/{end}/{lag}")
    rolling = keyed(rows(out,"rolling_30y.csv"),("region","start","end"),{(r,str(y),str(y+29)) for r in REGIONS for y in range(1880,1997)},"rolling")
    contrasts = keyed(rows(out,"contrasts.csv"),("contrast","start","end"),{(c,str(a),str(b)) for c,(a,b) in product(CONTRASTS,PERIODS[:2])},"contrast")
    for (name,start,end), record in contrasts.items():
        a,b = CONTRASTS[name]
        x,y = slope(data[a],int(start),int(end)),slope(data[b],int(start),int(end))
        for k,v in (("numerator_slope",x),("denominator_slope",y),("difference",x-y)):
            close(record[k],v,f"contrast {name}/{start}/{k}")
        if abs(y)>F(1,10**9):
            close(record["ratio"],x/y,f"contrast {name}/{start}/ratio")
        else:
            require(record["ratio"]=="",f"Expected undefined ratio: {name}/{start}")
    summaries = json.loads((out/"rolling_summary.json").read_text(encoding="utf-8"))
    require(isinstance(summaries,dict) and set(summaries)==set(REGIONS), "Rolling summary region coverage mismatch")
    for region in REGIONS:
        pairs = [(slope(data["nasa_"+region],year,year+29),slope(data["noaa_"+region],year,year+29)) for year in range(1880,1997)]
        summary_check(summaries[region], paired_summary(pairs), region)
    # Preserve every originally published independent annual, slope, lagged
    # matrix-HAC and interval calculation; this supplements it, not replaces it.
    audit.audit(root,out)
    print(f"Strict protocol audit passed: {files} pinned source/frozen files; {len(annual)} annual keys, {len(trends)} trend keys, {len(rolling)} rolling keys, {len(contrasts)} contrasts and {len(summaries)} rolling summaries.")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source",type=Path,default=ROOT)
    parser.add_argument("--out",type=Path,help="Existing original-format report folder (default: source/results)")
    args=parser.parse_args()
    try:
        verify(args.source,args.out)
    except (OSError,ValueError,KeyError,TypeError,AssertionError) as exc:
        parser.exit(1,f"Strict audit failed: {exc or 'original numerical audit assertion'}\n")


if __name__ == "__main__":
    main()
