"""Fixed-grid broken-line trend descriptions; all fits use exact fractions."""
import argparse
import csv
import json
from fractions import Fraction as F
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCES = ("nasa_global", "nasa_north", "nasa_south",
           "noaa_global", "noaa_north", "noaa_south")
STARTS = (1880, 1950)
KNOTS = tuple(range(1970, 2006, 5))


def load(name, data):
    result = {}
    if name.startswith("nasa"):
        with (data / (name + ".csv")).open() as stream:
            next(stream)
            for row in csv.DictReader(stream):
                year = int(row["Year"])
                if 1880 <= year <= 2025:
                    # Require valid twelve months, use published annual number.
                    for month in ("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()):
                        F(row[month])
                    if year in result:
                        raise ValueError(f"Duplicate year {year}")
                    result[year] = F(row["J-D"])
    else:
        for line in (data / (name + ".asc")).read_text().splitlines():
            year, value, *_ = line.split()
            year = int(year)
            if 1880 <= year <= 2025:
                if year in result or F(value) == -999:
                    raise ValueError(f"Invalid year {year}")
                result[year] = F(value)
    if set(result) != set(range(1880, 2026)):
        raise ValueError(f"Incomplete annual data for {name}")
    return result


def dot(a, b):
    return sum((x * y for x, y in zip(a, b)), F(0))


def solve(columns, y):
    """Normal-equation elimination in exact rationals, full-column-rank only."""
    n = len(columns)
    a = [[dot(c, d) for d in columns] + [dot(c, y)] for c in columns]
    for i in range(n):
        pivot = next((j for j in range(i, n) if a[j][i]), None)
        if pivot is None:
            raise ValueError("Rank deficient design")
        a[i], a[pivot] = a[pivot], a[i]
        den = a[i][i]
        a[i] = [v / den for v in a[i]]
        for j in range(n):
            if j != i:
                scale = a[j][i]
                a[j] = [u - scale*v for u, v in zip(a[j], a[i])]
    coeff = [r[-1] for r in a]
    residual = [v - sum(t*c for t, c in zip(row, coeff))
                for row, v in zip(zip(*columns), y)]
    return coeff, dot(residual, residual)


def fit(data, start, knot):
    years = list(range(start, 2026))
    y = [data[t] for t in years]
    x = [F(t-knot) for t in years]
    ones = [F(1)] * len(x)
    h = [max(t, F(0)) for t in x]
    linear, sse0 = solve([ones, x], y)
    continuous, sse1 = solve([ones, x, h], y)
    split = years.index(knot) + 1
    left, sl = solve([ones[:split], x[:split]], y[:split])
    right, sr = solve([ones[split:], x[split:]], y[split:])
    a, b, c = continuous
    return {
        "single_slope": 10 * linear[1], "single_sse": sse0,
        "continuous_pre": 10*b, "continuous_post": 10*(b+c),
        "continuous_change": 10*c, "continuous_sse": sse1,
        "continuous_sse_reduction": sse0-sse1,
        "separate_pre": 10*left[1], "separate_post": 10*right[1],
        "separate_change": 10*(right[1]-left[1]), "separate_sse": sl+sr,
        "separate_sse_reduction": sse0-sl-sr,
        "separate_intercept_jump": right[0]-left[0],
    }


def sign(v):
    return (v > 0) - (v < 0)


def run(data):
    rows = []
    for src in SOURCES:
        annual = load(src, data)
        for start in STARTS:
            subset = [fit(annual, start, k) for k in KNOTS]
            for k, r in zip(KNOTS, subset):
                rank = 1 + sum(q["continuous_sse"] < r["continuous_sse"] for q in subset)
                rows.append(dict(source=src, start=start, knot=k,
                                 sse_rank=rank, **r))
    lookup = {(r["source"], r["start"], r["knot"]): r for r in rows}
    summary = []
    for region in ("global", "north", "south"):
        for start in STARTS:
            pairs = [(lookup["nasa_"+region, start, k],
                      lookup["noaa_"+region, start, k]) for k in KNOTS]
            summary.append(dict(region=region, start=start,
                nasa_min_sse_knots=[a["knot"] for a,b in pairs if a["sse_rank"] == 1],
                noaa_min_sse_knots=[b["knot"] for a,b in pairs if b["sse_rank"] == 1],
                continuous_sign_agreement=sum(sign(a["continuous_change"]) == sign(b["continuous_change"]) for a,b in pairs),
                separate_sign_agreement=sum(sign(a["separate_change"]) == sign(b["separate_change"]) for a,b in pairs),
                nasa_model_sign_agreement=sum(sign(a["continuous_change"]) == sign(a["separate_change"]) for a,b in pairs),
                noaa_model_sign_agreement=sum(sign(b["continuous_change"]) == sign(b["separate_change"]) for a,b in pairs),
                nasa_min_change=min(a["continuous_change"] for a,b in pairs),
                nasa_max_change=max(a["continuous_change"] for a,b in pairs),
                noaa_min_change=min(b["continuous_change"] for a,b in pairs),
                noaa_max_change=max(b["continuous_change"] for a,b in pairs)))
    return rows, summary


def encode(v):
    if isinstance(v, F):
        return str(v)
    raise TypeError(type(v))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", type=Path, default=ROOT.parent/"data")
    parser.add_argument("--out", type=Path, default=ROOT/"results")
    args = parser.parse_args()
    rows, summary = run(args.data)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out/"fits.json").write_text(json.dumps(rows, default=encode, indent=2)+"\n")
    (args.out/"summary.json").write_text(json.dumps(summary, default=encode, indent=2)+"\n")
    with (args.out/"fits.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({k: f"{float(v):.12f}" if isinstance(v, F) else v for k,v in row.items()})


if __name__ == "__main__":
    main()
