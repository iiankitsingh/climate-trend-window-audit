"""Independent floating-point reconstruction from the parent's rebased observations."""
import csv, sys, math, statistics as st
from collections import defaultdict
from fractions import Fraction
from pathlib import Path

def read(p):
    with p.open(newline="") as f:return list(csv.DictReader(f))
def f(s):return float(Fraction(s))
def close(a,b):assert math.isclose(a,b,abs_tol=2e-12,rel_tol=0),(a,b)
def fit(x,y):return st.linear_regression(x,y).slope*10
def audit(parent,results):
    annual=read(parent/"results/annual_rebased.csv")
    names=list(annual[0])[1:]
    data={s:{int(r["year"]):float(r[s]) for r in annual} for s in names}
    assert len(annual)==146 and len(names)==10
    rows=read(results/"windows.csv");jack=read(results/"leave_one_out.csv")
    keys={(s,n,e) for s in names for n in (20,30,40,50) for e in range(2020,2026)}
    assert len(rows)==len(keys)==240 and {(r["series"],int(r["years"]),int(r["end"])) for r in rows}==keys
    jack_expected={};lookup={}
    for r in rows:
        s=r["series"]; n=int(r["years"]);end=int(r["end"]);start=end-n+1
        assert int(r["start"])==start
        x=list(range(start,end+1));y=[data[s][t] for t in x]
        a=fit(x,y)
        slopes=sorted(10*(data[s][b]-data[s][a])/(b-a) for a in x for b in x if b>a)
        mid=len(slopes)//2;b=slopes[mid] if len(slopes)%2 else (slopes[mid-1]+slopes[mid])/2
        close(a,f(r["ols"]));close(b,f(r["theil_sen"]))
        lookup[s,n,end,"ols"]=a;lookup[s,n,end,"theil_sen"]=b
        values=[]
        for omit in x:
            z=[t for t in x if t!=omit];val=fit(z,[data[s][t] for t in z])
            jack_expected[s,n,end,omit]=val;values.append(val)
        close(min(values),f(r["loo_min"]));close(max(values),f(r["loo_max"]));close(max(abs(v-a) for v in values),f(r["max_loo_deviation"]))
        close(abs(jack_expected[s,n,end,int(r["max_loo_year"])]-a),f(r["max_loo_deviation"]))
    assert len(jack)==len(jack_expected)==8400
    actual={}
    for r in jack:
        key=(r["series"],int(r["years"]),int(r["end"]),int(r["omitted_year"]))
        assert key not in actual and int(r["start"])==key[2]-key[1]+1
        actual[key]=f(r["ols"])
    assert set(actual)==set(jack_expected)
    for key,val in actual.items():close(val,jack_expected[key])
    contrasts=read(results/"contrasts.csv")
    mapping={"arctic_minus_global":("noaa_arctic","noaa_global"),"land_minus_ocean":("noaa_land","noaa_ocean")}
    seen=set()
    for r in contrasts:
        key=r["contrast"],int(r["years"]),int(r["end"]),r["estimator"]
        assert key not in seen;seen.add(key)
        sa,sb=mapping[key[0]]
        a,b=lookup[(sa,*key[1:])],lookup[(sb,*key[1:])]
        close(a,f(r["slope_a"]));close(b,f(r["slope_b"]));close(a-b,f(r["difference"]))
        if b>0:close(a/b,f(r["ratio_if_denominator_positive"]))
        else:assert not r["ratio_if_denominator_positive"]
    assert len(seen)==96
    # Verify summaries against exact output rather than rounding near-zero statistics.
    sums=read(results/"summary.csv")
    assert len(sums)==10 and {r["series"] for r in sums}==set(names)
    for r in sums:
        group=[g for g in rows if g["series"]==r["series"]]; assert int(r["windows"])==len(group)
        for k,which,fun in (("ols_min","ols",min),("ols_max","ols",max),("sen_min","theil_sen",min),("sen_max","theil_sen",max),("loo_min","loo_min",min),("loo_max","loo_max",max),("max_loo_deviation","max_loo_deviation",max)):
            assert Fraction(r[k])==fun(Fraction(g[which]) for g in group)
        assert int(r["ols_positive"])==sum(Fraction(g["ols"])>0 for g in group)
        assert int(r["sen_positive"])==sum(Fraction(g["theil_sen"])>0 for g in group)
        assert int(r["all_loo_positive"])==sum(Fraction(g["loo_min"])>0 for g in group)
        assert int(r["strict_estimator_sign_flips"])==sum(Fraction(g["ols"])*Fraction(g["theil_sen"])<0 for g in group)
        assert Fraction(r["max_estimator_difference"])==max(abs(Fraction(g["ols"])-Fraction(g["theil_sen"])) for g in group)
    print("Verified 480 slopes, 8,400 leave-one-out estimates, 96 contrasts, 10 summaries against independent reconstruction.")
if __name__=="__main__":audit(Path(sys.argv[1]),Path(sys.argv[2]))
