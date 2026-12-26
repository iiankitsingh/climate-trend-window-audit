from collections import Counter
from decimal import Decimal
from fractions import Fraction as F
from pathlib import Path
import csv, hashlib, io, json, math
import numpy as np

SCALE=10**12
START=1880; END=2025
WINDOWS=[(s,s+29) for s in range(1880,1997)] + [(1970,2025)]
RECENT=(1996,2025); LONG=(1970,2025)
SOURCES=(
    ('analysis','HadCRUT.5.2.0.0.analysis.ensemble_series.global.annual.csv','ba35e8f16580a1b88f830c54df4c4976474af004e20802f56225f3b3cabd23e4'),
    ('noninfilled','HadCRUT.5.2.0.0.noninfilled.ensemble_series.global.annual.csv','c3cf4728deec6bf95569c4a781496534ea4c0ec935df9cd67674f3f8f0512810'),
)
def load(data_dir=Path('data')):
    # Select exactly the two frozen sources, not every similarly named download.
    # Validate both byte snapshots before yielding the first variant.
    inputs=[]
    for variant,name,digest in SOURCES:
        path=Path(data_dir)/name
        data=path.read_bytes()
        if hashlib.sha256(data).hexdigest()!=digest:
            raise ValueError(f'Frozen source SHA-256 differs: {path}')
        inputs.append((variant,data))
    for variant,data in inputs:
        rows=[r for r in csv.DictReader(io.StringIO(data.decode('utf-8'),newline='')) if START<=int(r['Time'])<=END]
        assert [int(r['Time']) for r in rows]==list(range(START,END+1))
        cols=[f'Realization {i}' for i in range(1,201)]
        values=[]
        for r in rows:
            vals=[Decimal(r[c])*SCALE for c in cols]
            assert all(v==int(v) for v in vals)
            values.append([int(v) for v in vals])
        yield variant,np.array(values,dtype=np.int64).T
def ols(x,y):
    x=list(map(int,x)); y=list(map(int,y)); n=len(x)
    return F(10*(n*sum(a*b for a,b in zip(x,y))-sum(x)*sum(y)),SCALE*(n*sum(a*a for a in x)-sum(x)**2))
def sen(x,y):
    x=np.asarray(x,dtype=np.int64); y=np.asarray(y,dtype=np.int64)
    i,j=np.triu_indices(len(x),1)
    n=y[j]-y[i]; d=x[j]-x[i]; assert (d>0).all()
    maxn=max(abs(int(n.min())),abs(int(n.max())))
    assert 2*maxn*int(d.max())<2**63
    k=[(len(n)-1)//2,len(n)//2]
    idx=np.argpartition(n/d,k)
    out=[]
    for a in k:
        kidx=idx[a]; diff=n*d[kidx]-n[kidx]*d
        # Exact rank certificate including ties, guards float candidate selection.
        assert int((diff<0).sum())<=a<int((diff<=0).sum())
        out.append(F(int(n[kidx]),int(d[kidx])))
    return 10*(out[0]+out[1])/(2*SCALE)
def textf(v): return f'{float(v):.12f}'
def save(name,rows):
    with open(name,'w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
def calc():
    slopes=[]; ranks=[]; sensitivity=[]
    for variant,data in load():
        for m,obs in enumerate(data,1):
            vectors={'ols':[],'sen':[]}
            for a,b in WINDOWS:
                x=np.arange(a,b+1); y=obs[a-START:b-START+1]
                values={'ols':ols(x,y),'sen':sen(x,y)}
                for key,v in values.items():
                    vectors[key].append(v)
                    slopes.append(dict(variant=variant,member=m,start=a,end=b,estimator=key,exact_slope=str(v),slope=textf(v)))
            for meth,vec in vectors.items():
                thirty=vec[:-1]; recent=thirty[-1]; best=max(thirty)
                ranks.append(dict(variant=variant,member=m,estimator=meth,rank=1+sum(v>recent for v in thirty),ties=sum(v==recent for v in thirty),max_start_years=';'.join(str(a) for (a,b),v in zip(WINDOWS,thirty) if v==best),gap_to_other_max=textf(recent-max(thirty[:-1])),recent=textf(recent),long=textf(vec[-1])))
            for a,b in (RECENT,LONG):
                x=np.arange(a,b+1); y=obs[a-START:b-START+1]
                for key,func in [('ols',ols),('sen',sen)]:
                    orig=func(x,y); deleted=[]
                    for h,t in enumerate(x):
                        v=func(np.delete(x,h),np.delete(y,h))
                        deleted.append(v)
                    influence=[abs(v-orig) for v in deleted]; worst=max(influence)
                    sensitivity.append(dict(variant=variant,member=m,start=a,end=b,estimator=key,original=textf(orig),minimum=textf(min(deleted)),maximum=textf(max(deleted)),max_abs_change=textf(worst),worst_years=';'.join(str(x[h]) for h,v in enumerate(influence) if v==worst)))
    return slopes,ranks,sensitivity

def main():
    slopes,ranks,sensitivity=calc()
    save('member_slopes.csv',slopes); save('recent_ranks.csv',ranks); save('leave_one_out.csv',sensitivity)
if __name__=='__main__': main()
