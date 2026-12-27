# Fixed-knot temperature trend sensitivity

A descriptive sensitivity analysis of two source products, three geographical series, two historical starting years and eight preselected knot years. A knot is the point where the fitted slope is allowed to change; it is not a detected physical event. The source snapshots, annual coverage and original licenses/attribution are those of the parent study.

## Findings

| Region | First year | Lowest residual SSE knot, NASA / NOAA | Continuous slope-change sign agreement (of 8) | NASA slope-change range (°C/decade) | NOAA range (°C/decade) |
|---|---:|---|---:|---:|---:|
| Global | 1880 | 1975 / 1975 | 8 | +0.158 to +0.364 | +0.147 to +0.350 |
| Global | 1950 | 1975 / 1975 | 8 | +0.143 to +0.208 | +0.143 to +0.205 |
| Northern hemisphere | 1880 | 1985 / 1985 | 8 | +0.192 to +0.500 | +0.188 to +0.501 |
| Northern hemisphere | 1950 | 1975 / 1975 | 8 | +0.286 to +0.406 | +0.285 to +0.403 |
| Southern hemisphere | 1880 | 1970 / 1970 | 8 | +0.124 to +0.227 | +0.106 to +0.199 |
| Southern hemisphere | 1950 | 2005 / 2005 | 7 | −0.010 to +0.036 | −0.009 to +0.037 |

For the two global series, the post-knot fitted trend is steeper than the pre-knot trend for every one of the 32 source/start/knot combinations, in both continuous and separate-line models. However, the estimated change depends substantially on the start year and knot. The same minimum-SSE knot appears across the two products for all six region/start comparisons, but changes with region or start year. For the Southern Hemisphere from 1950, the continuous change can be either positive or negative; allowing a level discontinuity changes the sign for two NASA cases and one NOAA case. The candidate minima at the endpoints of the knot grid (1970, 2005) should not be treated as located breakpoints.

The two products share historical observations, candidate fits overlap, and all results are in-sample. There are no p-values, confidence intervals, predictive claims, data-driven changepoint tests, causal interpretations or agency endorsements. The separate-line model allows a jump at the knot and uses one additional parameter; its lower residual SSE is not evidence that this model is preferred.

## Reproduction

From this directory, with Python 3.12 and the parent repository's frozen data present:

```sh
(cd .. && shasum -a 256 -c SOURCES.sha256)
python3 -m unittest -v
python3 audit.py
python3 analyze.py --out /tmp/fixed-knot-replay
diff -r results /tmp/fixed-knot-replay
```

The frozen [protocol](PROTOCOL.md) precedes computation. All 96 comparisons fit three models, totaling 288 model fits. All coefficients and SSEs in JSON are exact rational strings; CSV rounds to 12 decimal places for readability. The independent centered-residual oracle verified 1,248 model fields, 96 SSE ranks, 60 summary fields, and 96 CSV rows. Six tests passed, including synthetic linear, piecewise-continuous, level-shift and baseline-invariance checks. Two replays on Apple silicon matched all three result files byte-for-byte. No new third-party dependencies, external data, or changes to original datasets. Original code remains MIT; see parent README for NASA/NOAA attribution and data terms. Prepared with automated development assistance; not peer reviewed.

This extension has its own replay command and is not yet part of the parent's six-study checker.
