"""Variance decomposition for paired OLS trend contrasts, with a matrix oracle."""
from pathlib import Path
import argparse
import csv
import math
import statistics as st
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from study import series, fit

PAIRS = (
    ('noaa_global', 'nasa_global'), ('noaa_north', 'nasa_north'),
    ('noaa_south', 'nasa_south'), ('noaa_land', 'noaa_ocean'),
    ('noaa_arctic', 'noaa_global'), ('noaa_antarctic', 'noaa_global'),
    ('noaa_north', 'noaa_south'), ('nasa_north', 'nasa_south'),
)
PERIODS = ((1880, 2025), (1970, 2025), (1996, 2025))
LAGS = (0, 1, 3, 5, 10)
FIELDS = ('left', 'right', 'start', 'end', 'n', 'lag', 'difference_per_decade',
          'var_left', 'var_right', 'covariance', 'paired_se', 'zero_covariance_se',
          'paired_lo95', 'paired_hi95', 'zero_covariance_lo95',
          'zero_covariance_hi95', 'width_ratio', 'score_correlation')


def scores(years, values):
    x = [t-st.fmean(years) for t in years]
    y = [v-st.fmean(values) for v in values]
    sxx = math.fsum(t*t for t in x)
    slope = math.fsum(t*v for t,v in zip(x,y))/sxx
    return slope*10, [t*(v-slope*t)*10/sxx for t,v in zip(x,y)]


def cross(left, right, lag):
    n = len(left)
    value = math.fsum(a*b for a,b in zip(left,right))
    for k in range(1,lag+1):
        value += (1-k/(lag+1))*math.fsum(
            left[i]*right[i-k]+right[i]*left[i-k] for i in range(k,n))
    return value*n/(n-2)


def calculate(years, left, right, lag):
    n = len(years)
    if len(left)!=n or len(right)!=n or n<=lag+2 or lag<0:
        raise ValueError('paired complete observations and a valid lag required')
    if len(set(years))!=n or any(b-a!=1 for a,b in zip(years,years[1:])):
        raise ValueError('years must be consecutive')
    if not all(math.isfinite(v) for v in (*left,*right)):
        raise ValueError('nonfinite observations')
    a,u=scores(years,left)
    b,v=scores(years,right)
    va, vb, c = cross(u,u,lag), cross(v,v,lag), cross(u,v,lag)
    paired = math.sqrt(max(0,cross([a-b for a,b in zip(u,v)],
                                  [a-b for a,b in zip(u,v)],lag)))
    zero = math.sqrt(max(0,va+vb))
    assert math.isclose(paired**2,va+vb-2*c,rel_tol=1e-10,abs_tol=1e-14)
    difference=a-b
    # Verify against the archived study's direct paired series calculation.
    direct=fit(years,[a-b for a,b in zip(left,right)],lag)
    assert math.isclose(difference,direct[0],abs_tol=1e-12)
    assert math.isclose(paired,direct[1],abs_tol=1e-12)
    # Independently construct the full OLS design, residuals, and Bartlett matrix.
    design=np.column_stack([np.ones(n),np.asarray(years,dtype=float)-years[0]])
    observations=np.column_stack([left,right])
    coef=np.linalg.lstsq(design,observations,rcond=None)[0]
    residual=observations-design@coef
    weights=np.linalg.pinv(design)[1,:,None]*residual*10
    d=np.abs(np.arange(n)[:,None]-np.arange(n)[None,:])
    kernel=np.maximum(0,1-d/(lag+1))
    covariance=weights.T@kernel@weights*n/(n-2)
    np.testing.assert_allclose(covariance,[[va,c],[c,vb]],rtol=1e-9,atol=1e-14)
    np.testing.assert_allclose(10*(coef[1,0]-coef[1,1]),difference,rtol=1e-9,atol=1e-12)
    return (difference,va,vb,c,paired,zero,difference-1.96*paired,difference+1.96*paired,
            difference-1.96*zero,difference+1.96*zero,paired/zero if zero>0 else None,
            c/math.sqrt(va*vb) if va>0 and vb>0 else None)


def run(root,out):
    _, data=series(root)
    with (root/'results/trends.csv').open(newline='') as f:
        archived={(r['series'],int(r['start']),int(r['end']),int(r['hac_lag'])):r
                  for r in csv.DictReader(f)}
    archived_labels=dict(zip(PAIRS[:6],
        ('noaa_minus_nasa_global','noaa_minus_nasa_north','noaa_minus_nasa_south',
         'land_minus_ocean','arctic_minus_global','antarctic_minus_global')))
    records=[]
    checks=0
    for a,b in PAIRS:
        for start,end in PERIODS:
            yrs=list(range(start,end+1))
            for lag in LAGS:
                vals=calculate(yrs,[data[a][y] for y in yrs],[data[b][y] for y in yrs],lag)
                if (a,b) in archived_labels and lag in (3,5):
                    old=archived[archived_labels[a,b],start,end,lag]
                    for i,key in ((0,'slope_c_per_decade'),(4,'se'),(6,'lo95'),(7,'hi95')):
                        assert math.isclose(vals[i],float(old[key]),abs_tol=1e-12)
                        checks+=1
                records.append((a,b,start,end,len(yrs),lag,*vals))
    assert len(records)==120 and checks==144
    out.mkdir(parents=True,exist_ok=True)
    with (out/'contrasts.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(FIELDS)
        for row in records:
            w.writerow([format(x,'.12g') if isinstance(x,float) else x for x in row])
    print(f'{len(records)} paired contrasts; {checks} archived field checks; all direct and matrix oracles pass')
    return records


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--source',type=Path,default=ROOT)
    p.add_argument('--out',type=Path,required=True)
    args=p.parse_args()
    run(args.source,args.out)
