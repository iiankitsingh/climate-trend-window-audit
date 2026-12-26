"""Independent float and rank checks, no implementation import."""
from pathlib import Path
from fractions import Fraction as F
import csv, hashlib, io, math, sys
import numpy as np
from scipy.stats import theilslopes

def source_files(data_dir=Path('data')):
    # Independently enumerate exact version-pinned references.
    sources=(
        ('analysis','HadCRUT.5.2.0.0.analysis.ensemble_series.global.annual.csv','ba35e8f16580a1b88f830c54df4c4976474af004e20802f56225f3b3cabd23e4'),
        ('noninfilled','HadCRUT.5.2.0.0.noninfilled.ensemble_series.global.annual.csv','c3cf4728deec6bf95569c4a781496534ea4c0ec935df9cd67674f3f8f0512810'),
    )
    snapshots=[]
    for variant,name,digest in sources:
        path=Path(data_dir)/name
        data=path.read_bytes()
        if hashlib.sha256(data).hexdigest()!=digest:
            raise ValueError(f'Frozen audit source SHA-256 differs: {path}')
        snapshots.append((variant,data))
    return snapshots

def main():
    snapshots=source_files()
    records=list(csv.DictReader(open("member_slopes.csv")))
    lookup={(r['variant'],int(r['member']),int(r['start']),int(r['end']),r['estimator']):F(r['exact_slope']) for r in records}
    assert len(lookup)==94400
    ranks=list(csv.DictReader(open("recent_ranks.csv")))
    count=0; loo=0
    def cmp(a,b): assert math.isclose(float(a),float(b),rel_tol=0,abs_tol=1e-10),(a,b)
    for var,data in snapshots:
        source={int(r['Time']):r for r in csv.DictReader(io.StringIO(data.decode('utf-8'),newline=''))}
        for member in range(1,201):
            for year,end in [(i,i+29) for i in range(1880,1997,10)]+[(1996,2025),(1970,2025)]:
                if member%10 and (year,end) not in ((1996,2025),(1970,2025)): continue
                x=np.arange(year,end+1,dtype=float)
                y=np.array([float(source[int(t)][f'Realization {member}']) for t in x])
                a=np.linalg.lstsq(np.column_stack((x-x.mean(),np.ones(len(x)))),y,rcond=None)[0][0]*10
                b=theilslopes(y,x).slope*10
                cmp(a,lookup[var,member,year,end,'ols']); cmp(b,lookup[var,member,year,end,'sen'])
                count+=2
                if member%10==0 and (year,end) in ((1996,2025),(1970,2025)):
                    sub={r['estimator']:r for r in csv.DictReader(open('leave_one_out.csv')) if r['variant']==var and int(r['member'])==member and int(r['start'])==year}
                    for meth,full in [('ols',a),('sen',b)]:
                        vals=[]
                        for i in range(len(x)):
                            xx=np.delete(x,i); yy=np.delete(y,i)
                            v=np.linalg.lstsq(np.column_stack((xx-xx.mean(),np.ones(len(xx)))),yy,rcond=None)[0][0]*10 if meth=='ols' else theilslopes(yy,xx).slope*10
                            vals.append(v); loo+=1
                        cmp(min(vals),sub[meth]['minimum']); cmp(max(vals),sub[meth]['maximum']); cmp(max(abs(v-full) for v in vals),sub[meth]['max_abs_change'])
            for meth in ('ols','sen'):
                r=next(r for r in ranks if r['variant']==var and int(r['member'])==member and r['estimator']==meth)
                window={s:lookup[var,member,s,s+29,meth] for s in range(1880,1997)}
                recent=window[1996]; ordered=sorted(window.values(),reverse=True)
                assert ordered.index(recent)+1==int(r['rank'])
                assert ordered.count(recent)==int(r['ties'])
                assert sorted(s for s,v in window.items() if v==ordered[0])==list(map(int,r['max_start_years'].split(';')))
                cmp(recent-max(v for s,v in window.items() if s!=1996),r['gap_to_other_max'])
    prior=0
    if len(sys.argv)>1:
        for r in csv.DictReader(open(sys.argv[1])):
            key=(r['variant'],int(r['realization']),int(r['start']),int(r['end']),'ols')
            cmp(r['slope'],lookup[key]); prior+=1
    print(f'Independent checks PASS: {count} SciPy/NumPy slopes, {loo} leave-year-out slopes; 800 exact rank cross-checks; {prior} prior OLS slopes.')
if __name__=='__main__': main()
