"""Independent rank/gap validation from original decimal strings using least-squares."""
import argparse,csv,json
from pathlib import Path
import numpy as np
from study import VARIANTS,YEARS,WINDOWS,PREFIX,COLS

def main(data,out):
    with (out/"recent_ranks.csv").open() as f:
        reported={(r["variant"],int(r["realization"])):r for r in csv.DictReader(f)}
    total=0;maxdelta=0.
    for variant in VARIANTS:
        with (data/(PREFIX+variant+".ensemble_series.global.annual.csv")).open() as f:
            selected={int(r["Time"]):[float(r[c]) for c in COLS] for r in csv.DictReader(f) if int(r["Time"]) in YEARS}
        values=np.array([selected[y] for y in YEARS])
        X=np.column_stack([np.ones(30),np.arange(30)])
        slopes=np.vstack([np.linalg.lstsq(X,values[s-1880:e-1880+1],rcond=None)[0][1]*10 for s,e in WINDOWS])
        for m in range(200):
            s=slopes[:,m];recent=s[-1];rank=1+int(np.sum(s[:-1]>recent))
            maximum=float(np.max(s));winners=";".join(str(WINDOWS[j][0]) for j,x in enumerate(s) if abs(x-maximum)<1e-12)
            row=reported[(variant,m+1)]
            assert rank==int(row["recent_rank"]);assert winners==row["max_window_starts"]
            difference=abs(recent-np.max(s[:-1])-float(row["recent_gap_to_other_max"]))
            assert difference<1e-10;maxdelta=max(maxdelta,difference);total+=1
    (out/"rank-audit.json").write_text(json.dumps({"independent_rank_and_gap_checks":total,"max_absolute_rounded_gap_delta":maxdelta},indent=2,sort_keys=True)+"\n")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("data",type=Path);p.add_argument("out",type=Path)
    a=p.parse_args();main(a.data,a.out)
