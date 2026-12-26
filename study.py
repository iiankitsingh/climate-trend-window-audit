"""Reproducible annual temperature trend sensitivity audit, standard library."""
import csv
import math
import statistics as st
from pathlib import Path
import argparse
import hashlib
import json

YEAR_MIN,YEAR_MAX=1880,2025
BASELINE=range(1991,2021)
NASA=("global","north","south")
NOAA=("global","north","south","land","ocean","arctic","antarctic")
PERIODS=((1970,2025),(1996,2025),(1880,2025))

def read_nasa(path):
    out={}
    with path.open(newline="") as f:
        f.readline()
        for row in csv.DictReader(f):
            year=int(row["Year"])
            if not YEAR_MIN<=year<=YEAR_MAX:continue
            assert year not in out
            months=[float(row[m]) for m in "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()]
            assert all(math.isfinite(v) for v in months) and len(months)==12
            out[year]=float(row["J-D"])
    return out

def read_noaa(path):
    out={}
    for line in path.read_text().splitlines():
        columns=line.split();year=int(columns[0])
        if not YEAR_MIN<=year<=YEAR_MAX:continue
        assert len(columns)==6 and year not in out
        v=float(columns[1]);assert math.isfinite(v) and v != -999
        out[year]=v
    return out

def series(root):
    raw={f"nasa_{s}":read_nasa(root/"data"/f"nasa_{s}.csv") for s in NASA}
    raw.update({f"noaa_{s}":read_noaa(root/"data"/f"noaa_{s}.asc") for s in NOAA})
    expected=set(range(YEAR_MIN,YEAR_MAX+1))
    assert all(set(v)==expected for v in raw.values())
    rebased={k:{y:a-st.fmean(v[t] for t in BASELINE) for y,a in v.items()} for k,v in raw.items()}
    return raw,rebased

def fit(years,values,lag):
    n=len(years);assert n>lag+2
    xm=st.fmean(years);ym=st.fmean(values)
    x=[v-xm for v in years];sxx=sum(d*d for d in x)
    b=sum(d*(v-ym) for d,v in zip(x,values))/sxx
    e=[(v-ym)-b*d for d,v in zip(x,values)]
    u=[d*r for d,r in zip(x,e)]
    meat=sum(v*v for v in u)
    for j in range(1,lag+1):
        meat+=2*(1-j/(lag+1))*sum(u[i]*u[i-j] for i in range(j,n))
    se=math.sqrt(max(0.,meat*n/(n-2)))/sxx
    return b*10,se*10,(b-1.96*se)*10,(b+1.96*se)*10

def write_csv(path,header,rows):
    with path.open("w",newline="") as f:
        writer=csv.writer(f,lineterminator="\n");writer.writerow(header);writer.writerows(rows)

def build(root,out):
    raw, rebased=series(root)
    out.mkdir(parents=True,exist_ok=True)
    years=list(range(YEAR_MIN,YEAR_MAX+1))
    write_csv(out/"annual_rebased.csv",["year",*rebased],[[y,*[v[y] for v in rebased.values()]] for y in years])
    trends=[]
    differences={f"noaa_minus_nasa_{region}":{y:rebased[f"noaa_{region}"][y]-rebased[f"nasa_{region}"][y] for y in years} for region in NASA}
    for name,a,b in (("land_minus_ocean","noaa_land","noaa_ocean"),("arctic_minus_global","noaa_arctic","noaa_global"),("antarctic_minus_global","noaa_antarctic","noaa_global")):
        differences[name]={y:rebased[a][y]-rebased[b][y] for y in years}
    for name,v in {**rebased,**differences}.items():
        for start,end in PERIODS:
            yr=list(range(start,end+1));values=[v[y] for y in yr]
            for lag in (3,5):trends.append([name,start,end,len(yr),lag,*fit(yr,values,lag)])
    write_csv(out/"trends.csv",["series","start","end","n","hac_lag","slope_c_per_decade","se","lo95","hi95"],trends)
    windows=[];summaries={}
    for region in NASA:
        for start in range(YEAR_MIN,YEAR_MAX-28):
            yr=list(range(start,start+30));n=fit(yr,[rebased[f"nasa_{region}"][y] for y in yr],3)[0];o=fit(yr,[rebased[f"noaa_{region}"][y] for y in yr],3)[0]
            windows.append([region,start,start+29,n,o,o-n])
        rows=[r for r in windows if r[0]==region];n=[r[3] for r in rows];o=[r[4] for r in rows];d=[r[5] for r in rows]
        summaries[region]={"windows":len(rows),"same_sign":sum((a>0 and b>0) or (a<0 and b<0) or a==b==0 for a,b in zip(n,o)),"both_positive":sum(a>0 and b>0 for a,b in zip(n,o)),"mean_absolute_slope_difference":st.fmean(abs(v) for v in d),"max_absolute_slope_difference":max(abs(v) for v in d),"slope_correlation":st.correlation(n,o),"nasa_range":[min(n),max(n)],"noaa_range":[min(o),max(o)],"latest_slopes":[n[-1],o[-1]],"latest_ordinal_leq":[sum(v<=n[-1] for v in n),sum(v<=o[-1] for v in o)]}
    write_csv(out/"rolling_30y.csv",["region","start","end","nasa_slope","noaa_slope","noaa_minus_nasa"],windows)
    contrasts=[]
    for start,end in PERIODS[:2]:
        yr=list(range(start,end+1))
        for label,a,b in (("land_over_ocean","noaa_land","noaa_ocean"),("arctic_over_global","noaa_arctic","noaa_global"),("antarctic_over_global","noaa_antarctic","noaa_global")):
            aa=fit(yr,[rebased[a][y] for y in yr],3)[0];bb=fit(yr,[rebased[b][y] for y in yr],3)[0]
            contrasts.append([label,start,end,aa,bb,aa-bb,aa/bb if abs(bb)>1e-9 else None])
    write_csv(out/"contrasts.csv",["contrast","start","end","numerator_slope","denominator_slope","difference","ratio"],contrasts)
    (out/"rolling_summary.json").write_text(json.dumps(summaries,indent=2)+"\n")
    return raw,rebased

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--source",type=Path,default=Path(__file__).parent);p.add_argument("--out",type=Path,required=True);a=p.parse_args()
    build(a.source,a.out)
