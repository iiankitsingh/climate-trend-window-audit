"""Independent verification from source bytes and results, without importing study."""
import argparse, csv, math, statistics
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from collections import Counter

def audit(source,out):
    def read(n):
        return list(csv.DictReader((out/(n+".csv")).open()))
    def f(s): return Fraction(s)
    data={}
    for name in ("global","north","south"):
        lines=(source/"data"/f"nasa_{name}.csv").read_text().splitlines()[2:]
        data[name]={int(v[0]):tuple(int(Decimal(x)*100) for x in v[1:14]) for line in lines if (v:=line.split(",")) and 1880<=int(v[0])<=2025}
    counts=Counter()
    maxerr=0
    def check_slope(reported,ys,values):
        nonlocal maxerr
        expected=10*statistics.linear_regression(list(ys),list(values)).slope
        err=abs(float(f(reported))-expected)
        assert err<2e-12, (reported,expected)
        maxerr=max(maxerr,err)
    totals={}
    for rec in read("annual_reconstruction"):
        key=(rec["series"],int(rec["year"]))
        v=data[key[0]][key[1]]
        # integer hundredths, common denominator for exact tied ranking
        a,b,c=sum(v[:12]),sum(v[:11]),v[12]
        truth=(Fraction(a,1200),Fraction(b,1100),Fraction(c,100))
        assert tuple(f(rec[k]) for k in ("equal_month","jan_nov","published_JD"))==truth
        assert f(rec["equal_minus_published"])==truth[0]-truth[2]
        totals[key]=(a,b,c)
        counts["annual_reconstructions"]+=1
    assert len(totals)==438
    actual_ranks={}
    for r in read("ranks"):
        s,y=r["series"],int(r["year"])
        vals=[v for (ss,_),v in totals.items() if ss==s]
        rs=[]
        for i,k in enumerate(("equal_month_rank","jan_nov_rank","published_JD_rank")):
            # independently assign ranks via descending ordered list
            rank=sorted([v[i] for v in vals],reverse=True).index(totals[s,y][i])+1
            assert int(r[k])==rank
            rs.append(rank); counts["ranks"]+=1
        actual_ranks[s,y]=rs
    for r in read("rank_comparison"):
        s=r["series"]; i={"jan_nov":1,"published_jd":2}[r["comparison"]]
        rr=[(y,*actual_ranks[s,y]) for y in sorted(data[s])]
        top0={v[0] for v in rr if v[1]<=10}; top1={v[0] for v in rr if v[i+1]<=10}
        delta=[abs(v[1]-v[i+1]) for v in rr]
        assert r["equal_first_year"]==";".join(str(v[0]) for v in rr if v[1]==1)
        assert r["comparison_first_year"]==";".join(str(v[0]) for v in rr if v[i+1]==1)
        assert int(r["equal_top10_not_comparison"])==len(top0-top1)
        assert int(r["comparison_top10_not_equal"])==len(top1-top0)
        assert int(r["max_abs_rank_change"])==max(delta)
        assert float(r["median_abs_rank_change"])==statistics.median(delta)
        counts["rank_comparisons"]+=1
    months="Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
    for r in read("monthly_slopes"):
        ys=range(int(r["start"]),int(r["end"])+1)
        idx=months.index(r["month"])
        check_slope(r["slope_c_per_decade"],ys,[data[r["series"]][y][idx]/100 for y in ys])
        counts["monthly_slopes"]+=1
    seasonal_indices={"DJF":[(-1,11),(0,0),(0,1)],"MAM":[(0,2),(0,3),(0,4)],"JJA":[(0,5),(0,6),(0,7)],"SON":[(0,8),(0,9),(0,10)]}
    for r in read("seasonal_slopes"):
        ys=range(int(r["start"]),int(r["end"])+1)
        vals=[statistics.mean(data[r["series"]][y+dy][idx]/100 for dy,idx in seasonal_indices[r["season"]]) for y in ys]
        check_slope(r["slope_c_per_decade"],ys,vals)
        counts["seasonal_slopes"]+=1
    for r in read("decomposition"):
        s=r["series"]; ys=range(int(r["start"]),int(r["end"])+1)
        for i,(k,denom) in enumerate(zip(("equal_month_slope","jan_nov_slope","published_JD_slope"),(1200,1100,100))):
            check_slope(r[k],ys,[totals[s,y][i]/denom for y in ys]); counts["annual_slopes"]+=1
        assert f(r["mean_month_slopes"])==f(r["equal_month_slope"])
        assert f(r["jan_nov_minus_equal"])==f(r["jan_nov_slope"])-f(r["equal_month_slope"])
        assert f(r["published_minus_equal"])==f(r["published_JD_slope"])-f(r["equal_month_slope"])
        if int(r["start"])==1880:
            d=[Fraction(a,1200)-Fraction(c,100) for (ss,_),(a,b,c) in totals.items() if ss==s]
            assert f(r["all_years_mean_equal_minus_published"])==sum(d)/146
            assert f(r["all_years_maxabs_equal_minus_published"])==max(map(abs,d))
            assert int(r["all_years_count_abs_difference_le_0_01"])==sum(abs(x)<=Fraction(1,100) for x in d)
    assert counts==dict(annual_reconstructions=438,ranks=1314,rank_comparisons=6,monthly_slopes=108,seasonal_slopes=36,annual_slopes=27)
    print("Independent audit:", dict(counts), f"max slope error={maxerr:.3g} C/decade")

if __name__=="__main__":
    p=argparse.ArgumentParser(); p.add_argument("--source",type=Path,default=Path("..")); p.add_argument("--out",type=Path,default=Path("results")); a=p.parse_args(); audit(a.source,a.out)
