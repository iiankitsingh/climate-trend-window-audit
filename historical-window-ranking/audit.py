"""Independent exact pairwise-product numerical and historical archive audit."""
import argparse
import csv
from collections import defaultdict
from fractions import Fraction
from itertools import combinations
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]


def source(root,p,r):
    if p=='nasa':
        with (root/'data'/f'nasa_{r}.csv').open(newline='') as f:
            next(f); cols=csv.reader(f); header=next(cols); pos=header.index('J-D')
            values={int(row[0]):Fraction(row[pos]) for row in cols if 1880<=int(row[0])<=2025}
    else:
        values={int(x[0]):Fraction(x[1]) for x in (line.split() for line in (root/'data'/f'noaa_{r}.asc').read_text().splitlines()) if 1880<=int(x[0])<=2025}
    assert sorted(values)==list(range(1880,2026))
    # Independent common integer representation using fractional source denominators.
    from math import lcm
    scale=lcm(*(v.denominator for v in values.values()))
    return {y:int(v*scale) for y,v in values.items()},scale


def pairwise(annual,scale,start,end):
    numerator=denominator=0
    for i,j in combinations(range(start,end+1),2):
        dt=j-i
        numerator+=dt*(annual[j]-annual[i]);denominator+=dt*dt
    return Fraction(10*numerator,scale*denominator)


def audit(root,out):
    with (out/'historical_windows.csv').open() as f:rows=list(csv.DictReader(f))
    with (out/'summary.csv').open() as f:summaries=list(csv.DictReader(f))
    groups=defaultdict(list); cache={}; seen=set(); expected={(p,r,L,s) for p in ('nasa','noaa') for r in ('global','north','south') for L in (20,30,40,50,60) for s in range(1880,2027-L)}
    for row in rows:
        p,r,L,s,e=row['product'],row['region'],int(row['length']),int(row['start']),int(row['end'])
        k=(p,r,L,s);assert k in expected and k not in seen and e==s+L-1;seen.add(k)
        if (p,r) not in cache:cache[p,r]=source(root,p,r)
        val=pairwise(*cache[p,r],s,e)
        assert val==Fraction(row['slope_exact_c_per_decade'])
        assert abs(float(val)-float(row['slope_c_per_decade']))<1e-12
        shared=len(set(range(s,e+1))&set(range(2026-L,2026)))
        assert shared==int(row['years_shared_with_latest'])
        groups[p,r,L].append((s,e,val,shared,row))
    assert seen==expected and len(rows)==3210
    seen_summary=set()
    for summary in summaries:
        p,r,L=summary['product'],summary['region'],int(summary['length']);k=(p,r,L);assert k in groups and k not in seen_summary;seen_summary.add(k)
        vals=sorted(groups[k]); latest=vals[-1]; latest_val=latest[2]; prior=vals[:-1]
        disjoint=[x for x in prior if x[3]==0]; assert len(disjoint)==147-2*L
        ranked=sorted((x[2] for x in vals),reverse=True)
        ranked_subset=sorted([x[2] for x in disjoint]+[latest_val],reverse=True)
        top=[x for x in vals if x[2]>=ranked[9]]
        for s,e,v,shared,row in vals:
            assert int(row['rank_all'])==ranked.index(v)+1
            assert Fraction(row['latest_minus_window_exact'])==latest_val-v
        expected_int={'windows_including_latest':len(vals),'earlier_windows':len(prior),'latest_start':latest[0],'latest_end':latest[1],'rank_all':ranked.index(latest_val)+1,'ties_all':ranked.count(latest_val),'disjoint_earlier_windows':len(disjoint),'rank_latest_plus_disjoint':ranked_subset.index(latest_val)+1,'ties_latest_plus_disjoint':ranked_subset.count(latest_val),'top_ten_including_ties':len(top),'top_ten_overlapping_latest':sum(x[3]>0 for x in top)}
        for field,value in expected_int.items():assert int(summary[field])==value,(k,field)
        expected_exact={'latest_slope_exact':latest_val,'latest_minus_max_earlier_exact':latest_val-max(x[2] for x in prior),'latest_minus_max_disjoint_exact':latest_val-max(x[2] for x in disjoint)}
        for field,value in expected_exact.items():assert Fraction(summary[field])==value
        for a,b in [('latest_slope_exact','latest_slope'),('latest_minus_max_earlier_exact','latest_minus_max_earlier'),('latest_minus_max_disjoint_exact','latest_minus_max_disjoint')]:assert abs(float(Fraction(summary[a]))-float(summary[b]))<1e-12
        assert summary['maxima_start_all']==';'.join(str(x[0]) for x in vals if x[2]==ranked[0])
        high=max(x[2] for x in disjoint);assert summary['maxima_start_disjoint_earlier']==';'.join(str(x[0]) for x in disjoint if x[2]==high)
    assert seen_summary==set(groups) and len(summaries)==30
    archive_count=0; max_error=0
    indexed={(p,r,L,s):val for (p,r,L),items in groups.items() for s,e,val,shared,row in items}
    with (root/'results'/'rolling_30y.csv').open() as f:
        for row in csv.DictReader(f):
            r,s=row['region'],int(row['start'])
            for p in ('nasa','noaa'):
                err=abs(float(indexed[p,r,30,s])-float(row[f'{p}_slope']));assert err<1e-12;archive_count+=1;max_error=max(max_error,err)
    assert archive_count==702
    print(f'PASS: {len(rows)} exact pair-product slope, overlap, rank and margin checks; {len(summaries)} complete summaries; {archive_count} archived 30-year slopes, max abs difference {max_error:.3g} °C/decade')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--source',type=Path,default=ROOT);p.add_argument('--out',type=Path,required=True);a=p.parse_args();audit(a.source,a.out)
