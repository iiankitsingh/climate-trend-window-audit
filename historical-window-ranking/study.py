"""Exact descriptive historical OLS rankings using existing pinned annual sources."""
import argparse
import csv
import hashlib
from fractions import Fraction
from pathlib import Path

START, END = 1880, 2025
LENGTHS = (20, 30, 40, 50, 60)
REGIONS = ('global', 'north', 'south')
PRODUCTS = ('nasa', 'noaa')
ROOT = Path(__file__).resolve().parents[1]
SCALE = 1_000_000


def verify_sources(root):
    manifest = (root / 'SOURCES.sha256').read_bytes()
    if hashlib.sha256(manifest).hexdigest() != '2deac3e77cdb41778d8e72fa9ccd4c83e4555fb025c5a1498796ab7fec72d673':
        raise ValueError('Original pinned source manifest changed')
    lines = manifest.decode('utf-8').splitlines()
    if len(lines) != 11:
        raise ValueError('Expected original 11-file source manifest')
    for line in lines:
        digest, name = line.split()
        if hashlib.sha256((root / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f'Source digest mismatch: {name}')


def scaled(value):
    n = Fraction(value) * SCALE
    if n.denominator != 1:
        raise ValueError('Source precision exceeds fixed scale')
    return n.numerator


def load(root, product, region):
    data = {}
    path = root / 'data' / (f'{product}_{region}.csv' if product == 'nasa' else f'{product}_{region}.asc')
    with path.open(newline='') as f:
        if product == 'nasa':
            next(f)
            rows = ((int(row['Year']), row['J-D'], [row[m] for m in 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()]) for row in csv.DictReader(f))
        else:
            rows = ((int(parts[0]), parts[1], []) for parts in (line.split() for line in f))
        for year, value, months in rows:
            if not START <= year <= END:
                continue
            if year in data or scaled(value) == -999*SCALE or any(scaled(m) == -999*SCALE for m in months):
                raise ValueError(f'Invalid or duplicate year {year} in {path}')
            data[year] = scaled(value)
    if set(data) != set(range(START, END+1)):
        raise ValueError(f'Missing source years in {path}')
    return data


def slope(values):
    n = len(values)
    if n < 2:
        raise ValueError('At least two consecutive years required')
    weights = [2*i-(n-1) for i in range(n)]
    return Fraction(20*sum(w*v for w,v in zip(weights, values)), SCALE*sum(w*w for w in weights))


def overlap(start, end, other_start, other_end):
    return max(0, min(end, other_end)-max(start, other_start)+1)


def exact_rank(values, value):
    return 1+sum(x > value for x in values)


def summarize(rows):
    latest_start,latest_end,latest=rows[-1]
    earlier=rows[:-1]
    disjoint=[r for r in earlier if r[1] < latest_start]
    all_values=[r[2] for r in rows]
    before=[r[2] for r in earlier]
    before_disjoint=[r[2] for r in disjoint]
    threshold=sorted(all_values,reverse=True)[min(9,len(all_values)-1)]
    top=[r for r in rows if r[2] >= threshold]
    def maxima(subset):
        high=max(r[2] for r in subset)
        return ';'.join(str(r[0]) for r in subset if r[2] == high)
    return [len(rows), len(earlier), latest_start, latest_end, str(latest), f'{float(latest):.12f}', exact_rank(all_values, latest), sum(v==latest for v in all_values), maxima(rows), str(latest-max(before)), f'{float(latest-max(before)):.12f}', len(disjoint), exact_rank(before_disjoint+[latest],latest), sum(v==latest for v in before_disjoint)+1, maxima(disjoint), str(latest-max(before_disjoint)), f'{float(latest-max(before_disjoint)):.12f}', len(top), sum(overlap(r[0],r[1],latest_start,latest_end)>0 for r in top)]


def write(path,header,rows):
    with path.open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow(header);w.writerows(rows)


def build(root,out):
    verify_sources(root)
    out.mkdir(parents=True,exist_ok=True)
    windows=[];summary=[]
    for product in PRODUCTS:
        for region in REGIONS:
            data=load(root, product, region)
            for length in LENGTHS:
                rows=[(s,s+length-1,slope([data[y] for y in range(s,s+length)])) for s in range(START,END-length+2)]
                latest_start,latest_end,latest=rows[-1]
                all_values=[r[2] for r in rows]
                for start,end,value in rows:
                    shared=overlap(start,end,latest_start,latest_end)
                    windows.append([product,region,length,start,end,str(value),f'{float(value):.12f}',shared,exact_rank(all_values,value),str(latest-value)])
                summary.append([product,region,length,*summarize(rows)])
    write(out/'historical_windows.csv',['product','region','length','start','end','slope_exact_c_per_decade','slope_c_per_decade','years_shared_with_latest','rank_all','latest_minus_window_exact'],windows)
    write(out/'summary.csv',['product','region','length','windows_including_latest','earlier_windows','latest_start','latest_end','latest_slope_exact','latest_slope','rank_all','ties_all','maxima_start_all','latest_minus_max_earlier_exact','latest_minus_max_earlier','disjoint_earlier_windows','rank_latest_plus_disjoint','ties_latest_plus_disjoint','maxima_start_disjoint_earlier','latest_minus_max_disjoint_exact','latest_minus_max_disjoint','top_ten_including_ties','top_ten_overlapping_latest'],summary)


if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--source',type=Path,default=ROOT);p.add_argument('--out',type=Path,required=True);a=p.parse_args();build(a.source,a.out)
