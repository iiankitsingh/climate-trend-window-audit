"""Independent exact rational calculations and HAC matrix check."""
import argparse
import csv
import math
from fractions import Fraction as F
from pathlib import Path
import numpy as np

def audit(root,results):
    data={}
    for prefix,names in (("nasa",("global","north","south")),("noaa",("global","north","south","land","ocean","arctic","antarctic"))):
        for name in names:
            path=root/"data"/f"{prefix}_{name}.{('csv' if prefix=='nasa' else 'asc')}"
            lines=path.read_text().strip().splitlines()
            if prefix=="nasa":
                fields=lines[1].split(",");idx=fields.index("J-D");pairs=[(int(s.split(",")[0]),s.split(",")[idx]) for s in lines[2:]]
            else:pairs=[(int(s.split()[0]),s.split()[1]) for s in lines]
            data[f"{prefix}_{name}"]={y:F(v) for y,v in pairs if 1880<=y<=2025}
    ylist=list(range(1880,2026));assert all(sorted(x)==ylist for x in data.values())
    with (results/"annual_rebased.csv").open(newline="") as f:
        seen=0
        for r in csv.DictReader(f):
            y=int(r["year"]);assert y==1880+seen
            for key,vals in data.items():
                base=sum(vals[t] for t in range(1991,2021))/30
                assert math.isclose(float(r[key]),float(vals[y]-base),abs_tol=1e-12)
            seen+=1
        assert seen==146
    def dif(a,b):return {y:data[a][y]-data[b][y] for y in ylist}
    for s in ("global","north","south"):data[f"noaa_minus_nasa_{s}"]=dif(f"noaa_{s}",f"nasa_{s}")
    for name,a,b in (("land_minus_ocean","noaa_land","noaa_ocean"),("arctic_minus_global","noaa_arctic","noaa_global"),("antarctic_minus_global","noaa_antarctic","noaa_global")):data[name]=dif(a,b)
    def rational(name,start,end):
        xs=list(range(start,end+1));n=len(xs);vals=[data[name][x] for x in xs]
        return 10*(n*sum(x*v for x,v in zip(xs,vals))-sum(xs)*sum(vals))/(n*sum(x*x for x in xs)-sum(xs)**2)
    def close(a,b):assert math.isclose(float(a),float(b),rel_tol=1e-9,abs_tol=1e-11),(a,b)
    trends=0
    with (results/"trends.csv").open(newline="") as f:
        for r in csv.DictReader(f):
            name=r["series"];start=int(r["start"]);end=int(r["end"]);lag=int(r["hac_lag"])
            close(r["slope_c_per_decade"],rational(name,start,end))
            xs=np.arange(end-start+1,dtype=float);ys=np.array([float(data[name][y]) for y in range(start,end+1)])
            X=np.column_stack((np.ones(len(xs)),xs));bread=np.linalg.inv(X.T@X)
            beta=bread@(X.T@ys);res=ys-X@beta;U=X*res[:,None]
            mech=U.T@U
            for j in range(1,lag+1):
                cross=U[j:].T@U[:-j];mech+=(1-j/(lag+1))*(cross+cross.T)
            v=bread@mech@bread*len(xs)/(len(xs)-2)
            se=10*math.sqrt(max(0.,v[1,1]));close(r["se"],se)
            close(r["lo95"],beta[1]*10-1.96*se);close(r["hi95"],beta[1]*10+1.96*se)
            trends+=1
    rows=0
    with (results/"rolling_30y.csv").open(newline="") as f:
        for r in csv.DictReader(f):
            s=int(r["start"]);e=int(r["end"]);region=r["region"]
            n=rational(f"nasa_{region}",s,e);o=rational(f"noaa_{region}",s,e)
            close(r["nasa_slope"],n);close(r["noaa_slope"],o);close(r["noaa_minus_nasa"],o-n)
            rows+=1
    assert trends==96 and rows==351
    print(f"Independent checks: {seen*10} rebased values; {trends} exact slope and matrix HAC intervals; {rows*2} rolling-window exact slopes and {rows} differences.")

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--source",type=Path,default=Path(__file__).parent);p.add_argument("--out",type=Path,required=True);a=p.parse_args();audit(a.source,a.out)
