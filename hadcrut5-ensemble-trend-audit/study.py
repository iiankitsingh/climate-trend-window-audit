import argparse,csv,hashlib,json,math,statistics
from collections import Counter
from decimal import Decimal
from fractions import Fraction as F
from pathlib import Path
import numpy as np

VARIANTS=("analysis","noninfilled"); YEARS=tuple(range(1880,2026))
WINDOWS=tuple((s,s+29) for s in range(1880,1997));RECENT=(1996,2025);FIXED=(1970,2025)
COLS=[f"Realization {i}" for i in range(1,201)]
PREFIX="HadCRUT.5.2.0.0."

def load(path):
    with path.open(newline="") as f:
        reader=csv.DictReader(f)
        assert all(reader.fieldnames.count(c)==1 for c in ["Time",*COLS])
        assert len([c for c in reader.fieldnames if c.startswith("Realization ")])==200
        data={}
        for row in reader:
            y=int(row["Time"])
            assert y not in data
            raw=[Decimal(row[c]) for c in COLS] if y in YEARS else None
            if raw is not None:assert all(v.is_finite() for v in raw)
            data[y]=raw
    assert all(y in data for y in YEARS)
    dec=[data[y] for y in YEARS]
    places=max(0,max(-v.as_tuple().exponent for row in dec for v in row))
    scale=10**places
    exact=[[int(v*scale) for v in row] for row in dec]
    # Conversion must preserve each decimal exactly, regardless of Decimal context.
    assert all(F(v)==F(i,scale) for row,erow in zip(dec,exact) for v,i in zip(row,erow))
    return exact,scale,np.array([[float(v) for v in row] for row in dec])

def exact_slopes(rows,scale):
    n=len(rows);w=[2*i-(n-1) for i in range(n)];den=sum(v*v for v in w)*scale
    return [F(20*sum(i*j for i,j in zip(w,col)),den) for col in zip(*rows)]

def independent_slopes(rows):
    n=len(rows);x=np.arange(n,dtype=float)
    design=np.column_stack([np.ones(n),x])
    return np.linalg.lstsq(design,np.asarray(rows),rcond=None)[0][1]*10

def pct(values,p):
    s=sorted(values);i=(len(s)-1)*p;lo=math.floor(i);r=i-lo
    return s[lo]*(1-r)+s[min(lo+1,len(s)-1)]*r

def rank_gap(series,ix):
    target=series[ix];others=[v for j,v in enumerate(series) if j!=ix]
    return 1+sum(v>target for v in others),sum(v==target for v in series),target-max(others)

def fmt(x):return f"{float(x):.10f}"

def write_csv(path,rows):
    with path.open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator="\n");w.writeheader();w.writerows(rows)

def verify_hashes(data):
    entries={}
    for line in (data/"SOURCES.sha256").read_text().splitlines():
        sha,name=line.split(None,1);name=name.strip("* ")
        assert Path(name).name==name
        assert hashlib.sha256((data/name).read_bytes()).hexdigest()==sha
        entries[name]=sha
    for v in VARIANTS:assert PREFIX+v+".ensemble_series.global.annual.csv" in entries
    return entries

def run(data,out):
    out.mkdir(parents=True,exist_ok=True)
    source=verify_hashes(data)
    windows=[];ranks=[];members=[];overall=[];audit={"ols_checks":0,"max_abs_slope_delta":0.,"mean_checks":0,"max_abs_summary_delta":0.,"summaries_available":[]}
    for variant in VARIANTS:
        es=PREFIX+variant+".ensemble_series.global.annual.csv"
        ss=PREFIX+variant+".summary_series.global.annual.csv"
        ints,scale,floats=load(data/es)
        if ss in source:
            with (data/ss).open(newline="") as f:
                r=csv.DictReader(f);summ={int(row["Time"]):Decimal(row["Anomaly (deg C)"]) for row in r if int(row["Time"]) in YEARS}
            assert set(summ)==set(YEARS)
            for i,y in enumerate(YEARS):
                delta=abs(float(F(sum(ints[i]),200*scale)-F(summ[y])))
                audit["max_abs_summary_delta"]=max(audit["max_abs_summary_delta"],delta)
                assert delta<1e-6,(variant,y,delta)
                audit["mean_checks"]+=1
            audit["summaries_available"].append(variant)
        all_slopes=[]
        for start,end in (*WINDOWS,FIXED):
            idx0=start-YEARS[0];idx1=end-YEARS[0]+1
            s=exact_slopes(ints[idx0:idx1],scale)
            ind=independent_slopes(floats[idx0:idx1])
            delta=float(np.max(np.abs(np.array([float(v) for v in s])-ind)))
            assert delta<1e-10
            audit["ols_checks"]+=len(s);audit["max_abs_slope_delta"]=max(audit["max_abs_slope_delta"],delta)
            all_slopes.append(s)
            windows.append(dict(variant=variant,start=start,end=end,n=len(s),mean=fmt(sum(s)/len(s)),
                median=fmt(statistics.median(s)),p025=fmt(pct(s,F(1,40))),p975=fmt(pct(s,F(39,40))),
                minimum=fmt(min(s)),maximum=fmt(max(s)),positive=sum(v>0 for v in s)))
            members.extend(dict(variant=variant,start=start,end=end,realization=j,slope=fmt(x)) for j,x in enumerate(s,1))
        winners=Counter();rank_hist=Counter();gap=[];ties=0
        for j in range(200):
            s=[row[j] for row in all_slopes[:-1]]
            rank,nties,g=rank_gap(s,len(WINDOWS)-1);gap.append(g);ties+=rank==1 and nties>1
            mx=max(s);winners.update(WINDOWS[k][0] for k,v in enumerate(s) if v==mx);rank_hist[rank]+=1
            ranks.append(dict(variant=variant,realization=j+1,recent_rank=rank,recent_ties=nties,
                recent_gap_to_other_max=fmt(g),max_window_starts=";".join(str(WINDOWS[k][0]) for k,v in enumerate(s) if v==mx)))
        central=[sum(s)/len(s) for s in all_slopes[:-1]]
        rank,nties,g=rank_gap(central,len(WINDOWS)-1)
        central_float=np.array([float(v) for v in central]);assert central.index(max(central))==int(np.argmax(central_float))
        overall.append(dict(variant=variant,realizations=200,windows=117,recent_rank1=rank_hist[1],recent_rank1_tied=ties,
            recent_rank_histogram=dict(sorted(rank_hist.items())),winner_start_histogram=dict(sorted(winners.items())),
            min_gap=fmt(min(gap)),median_gap=fmt(statistics.median(gap)),max_gap=fmt(max(gap)),
            central_max_start=WINDOWS[central.index(max(central))][0],central_recent_rank=rank,central_recent_gap=fmt(g)))
    write_csv(out/"windows.csv",windows);write_csv(out/"member_slopes.csv",members);write_csv(out/"recent_ranks.csv",ranks)
    (out/"rank_summary.json").write_text(json.dumps(overall,sort_keys=True,indent=2)+"\n")
    (out/"audit.json").write_text(json.dumps(audit,sort_keys=True,indent=2)+"\n")

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("data",type=Path);p.add_argument("out",type=Path)
    a=p.parse_args();run(a.data,a.out)
