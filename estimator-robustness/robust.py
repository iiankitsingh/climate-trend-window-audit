"""Exact arithmetic sensitivity of recent annual temperature trends."""
import argparse,csv
from fractions import Fraction as F
from statistics import median
from pathlib import Path

NAMES=("nasa_global","nasa_north","nasa_south","noaa_global","noaa_north","noaa_south","noaa_land","noaa_ocean","noaa_arctic","noaa_antarctic")
LENGTHS=(20,30,40,50)
ENDS=range(2020,2026)
def read(root):
    series={}
    for key in NAMES:
        d={}
        if key.startswith("nasa_"):
            with (root/"data"/(key+".csv")).open(newline="") as f:
                f.readline()
                for row in csv.DictReader(f):
                    y=int(row["Year"])
                    if 1880<=y<=2025:
                        assert y not in d
                        assert all(row[m]!="***" for m in "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split())
                        d[y]=F(row["J-D"])
        else:
            for line in (root/"data"/(key+".asc")).read_text().splitlines():
                y,val,*_=line.split();y=int(y)
                if 1880<=y<=2025:
                    assert y not in d and F(val)!=-999
                    d[y]=F(val)
        assert set(d)==set(range(1880,2026))
        series[key]=d
    return series
def ols(x,y):
    n=len(x);assert n==len(y) and n>=2
    sx=sum(x);sy=sum(y);sxx=sum(i*i for i in x);sxy=sum(i*j for i,j in zip(x,y))
    den=n*sxx-sx*sx
    if den==0:raise ValueError("coincident years")
    return 10*(n*sxy-sx*sy)/den
def sen(x,y):
    assert len(x)==len(y) and len(x)>=2 and len(set(x))==len(x)
    return 10*median((y[j]-y[i])/(x[j]-x[i]) for i in range(len(x)) for j in range(i+1,len(x)))
def leave_one_out(x,y):
    return [(year,ols(x[:i]+x[i+1:],y[:i]+y[i+1:])) for i,year in enumerate(x)]
def write(path,header,rows):
    with path.open("w",newline="") as f:
        w=csv.writer(f,lineterminator="\n");w.writerow(header);w.writerows(rows)
def generate(root,out):
    data=read(root);out.mkdir(parents=True,exist_ok=True)
    output=[];jack=[];summaries=[];lookup={}
    for s in NAMES:
        group=[]
        for n in LENGTHS:
            for end in ENDS:
                x=list(range(end-n+1,end+1));y=[data[s][year] for year in x]
                a,b=ols(x,y),sen(x,y);subset=leave_one_out(x,y)
                far=max(subset,key=lambda v:abs(v[1]-a))
                row=(s,n,x[0],end,a,b,min(r[1] for r in subset),max(r[1] for r in subset),abs(far[1]-a),far[0])
                group.append(row);lookup[s,n,end]=(a,b)
                jack.extend((s,n,x[0],end,year,value) for year,value in subset)
        output+=group
        summaries.append((s,len(group),min(r[4] for r in group),max(r[4] for r in group),min(r[5] for r in group),max(r[5] for r in group),min(r[6] for r in group),max(r[7] for r in group),sum(r[4]>0 for r in group),sum(r[5]>0 for r in group),sum(r[6]>0 for r in group),sum(r[4]*r[5]<0 for r in group),max(abs(r[4]-r[5]) for r in group),max(r[8] for r in group)))
    contrasts=[]
    for name,sa,sb in (("arctic_minus_global","noaa_arctic","noaa_global"),("land_minus_ocean","noaa_land","noaa_ocean")):
        for n in LENGTHS:
            for end in ENDS:
                for k,est in enumerate(("ols","theil_sen")):
                    a,b=lookup[sa,n,end][k],lookup[sb,n,end][k]
                    contrasts.append((name,n,end,est,a,b,a-b,a/b if b>0 else ""))
    write(out/"windows.csv",["series","years","start","end","ols","theil_sen","loo_min","loo_max","max_loo_deviation","max_loo_year"],output)
    write(out/"leave_one_out.csv",["series","years","start","end","omitted_year","ols"],jack)
    write(out/"summary.csv",["series","windows","ols_min","ols_max","sen_min","sen_max","loo_min","loo_max","ols_positive","sen_positive","all_loo_positive","strict_estimator_sign_flips","max_estimator_difference","max_loo_deviation"],summaries)
    write(out/"contrasts.csv",["contrast","years","end","estimator","slope_a","slope_b","difference","ratio_if_denominator_positive"],contrasts)
    print(f"{len(output)} windows, {len(jack)} leave-one-out estimates, {len(contrasts)} matched contrasts")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--source",required=True,type=Path);p.add_argument("--out",required=True,type=Path);a=p.parse_args();generate(a.source,a.out)
