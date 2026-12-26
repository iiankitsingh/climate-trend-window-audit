"""Exact-arithmetic decomposition of frozen monthly GISTEMP values."""
import argparse
import csv
import hashlib
from fractions import Fraction as F
from pathlib import Path
from statistics import median

SERIES = ("global", "north", "south")
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
PERIODS = (1880, 1970, 1996)
END = 2025
HASHES = dict(zip(SERIES, (
    "013cf13e48b738c7a15e702c780d85bcc35bb16903e3ad98e88c74850d739b6a",
    "095f44855891bd8fecd5c62cfb8046e37f9894318ae63df2cc8b3d81ebd008e4",
    "8b7e4622c0533fe198473691f040838ac30ae6433b3bc3342b90aded401eec75",
)))


def mean(v):
    return sum(v, F(0)) / len(v)


def slope(x, y):
    xc, yc = mean(x), mean(y)
    return 10 * sum((i-xc)*(j-yc) for i,j in zip(x,y)) / sum((i-xc)**2 for i in x)


def load(source, name):
    path = source / "data" / f"nasa_{name}.csv"
    if hashlib.sha256(path.read_bytes()).hexdigest() != HASHES[name]:
        raise ValueError(f"unexpected source hash: {name}")
    with path.open() as f:
        next(f)
        rows = {}
        for r in csv.DictReader(f):
            year = int(r["Year"])
            if 1880 <= year <= END:
                if year in rows:
                    raise ValueError(f"duplicate year {year}")
                rows[year] = tuple(F(r[m]) for m in MONTHS+["J-D"])
    if sorted(rows) != list(range(1880, END+1)):
        raise ValueError("missing calendar year")
    return rows


def rank(values):
    return {y: 1+sum(v>w for v in values.values()) for y,w in values.items()}


def season_value(rows, year, season):
    r = rows[year]
    if season == "DJF":
        return mean((rows[year-1][11],r[0],r[1]))
    m = {"MAM": 2,"JJA":5,"SON":8}[season]
    return mean(r[m:m+3])


def write(path, fields, rows):
    with path.open("w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(fields.split(","))
        writer.writerows(rows)


def main(source, out):
    out.mkdir(parents=True, exist_ok=True)
    slopes, decomposition, yearly, ranks, comparison, seasons = [], [], [], [], [], []
    for name in SERIES:
        rows = load(source,name)
        years = sorted(rows)
        equal = {y:mean(rows[y][:12]) for y in years}
        jn = {y:mean(rows[y][:11]) for y in years}
        ann = {y:rows[y][12] for y in years}
        for y in years:
            yearly.append((name,y,equal[y],jn[y],ann[y],equal[y]-ann[y]))
        rr = [rank(d) for d in (equal,jn,ann)]
        for y in years:
            ranks.append((name,y,*(d[y] for d in rr)))
        for idx, ref in [(1,"jan_nov"),(2,"published_jd")]:
            d = rr[idx]
            diffs = [abs(d[y]-rr[0][y]) for y in years]
            tops = [{y for y in years if a[y]<=10} for a in (rr[0],d)]
            comparison.append((name,ref,";".join(str(y) for y in years if rr[0][y]==1),
                               ";".join(str(y) for y in years if d[y]==1), len(tops[0]-tops[1]),len(tops[1]-tops[0]),max(diffs),median(diffs)))
        diffs=[equal[y]-ann[y] for y in years]
        for start in PERIODS:
            ys=list(range(start,END+1))
            msl=[slope(ys,[rows[y][i] for y in ys]) for i in range(12)]
            es,js,as_= [slope(ys,[v[y] for y in ys]) for v in (equal,jn,ann)]
            assert mean(msl)==es
            slopes.extend((name,start,END,m,s) for m,s in zip(MONTHS,msl))
            decomposition.append((name,start,END,es,js,as_,js-es,as_-es,mean(msl),min(msl),max(msl),
                                  *([mean(diffs),max(map(abs,diffs)),sum(abs(x)<=F(1,100) for x in diffs)] if start==1880 else ["","",""])))
            sy=list(range(max(start,1881),END+1))
            seasons.extend((name,sy[0],END,sea,slope(sy,[season_value(rows,y,sea) for y in sy])) for sea in ("DJF","MAM","JJA","SON"))
    write(out/"monthly_slopes.csv","series,start,end,month,slope_c_per_decade",slopes)
    write(out/"decomposition.csv","series,start,end,equal_month_slope,jan_nov_slope,published_JD_slope,jan_nov_minus_equal,published_minus_equal,mean_month_slopes,min_month_slope,max_month_slope,all_years_mean_equal_minus_published,all_years_maxabs_equal_minus_published,all_years_count_abs_difference_le_0_01",decomposition)
    write(out/"annual_reconstruction.csv","series,year,equal_month,jan_nov,published_JD,equal_minus_published",yearly)
    write(out/"ranks.csv","series,year,equal_month_rank,jan_nov_rank,published_JD_rank",ranks)
    write(out/"rank_comparison.csv","series,comparison,equal_first_year,comparison_first_year,equal_top10_not_comparison,comparison_top10_not_equal,max_abs_rank_change,median_abs_rank_change",comparison)
    write(out/"seasonal_slopes.csv","series,start,end,season,slope_c_per_decade",seasons)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--source",type=Path,default=Path(".."))
    p.add_argument("--out",type=Path,default=Path("results"))
    a=p.parse_args(); main(a.source,a.out)
