# Paired climate-trend covariance audit

**An independent, retrospective reproducibility extension** using the same NASA GISTEMP v4 and NOAA GlobalTemp v6.1 published annual snapshots as the parent study. No observations were added, edited, or re-licensed.

## Results

Across eight aligned temperature-series contrasts, three historical periods and five pre-specified Bartlett HAC lags (120 combinations), the paired trend-difference regression interval was narrower than a counterfactual zero-covariance calculation in **115/120**, and wider in five. The ratio of interval widths ranged from 0.050 to 1.191. These settings are overlapping sensitivity checks, not independent replicates.

For the 1996–2025 period, lag 3:

| Difference (left minus right) | Slope difference (°C/decade) | Paired approximate 95% interval | Zero-covariance interval | Paired width / zero-covariance width |
|---|---:|---:|---:|---:|
| NOAA global − NASA global | −0.0046 | [−0.0169, 0.0077] | [−0.0648, 0.0556] | 0.204 |
| NOAA north − NASA north | +0.0052 | [−0.0103, 0.0207] | [−0.0646, 0.0750] | 0.221 |
| NOAA south − NASA south | −0.0133 | [−0.0261, −0.0005] | [−0.0719, 0.0453] | 0.218 |
| NOAA land − ocean | +0.2365 | [0.1970, 0.2761] | [0.1728, 0.3003] | 0.621 |
| NOAA Arctic − global | +0.5442 | [0.4304, 0.6580] | [0.4345, 0.6538] | 1.038 |
| NOAA Antarctic − global | −0.1972 | [−0.2792, −0.1153] | [−0.2792, −0.1153] | 1.000 |
| NOAA north − south | +0.2112 | [0.1860, 0.2364] | [0.1514, 0.2710] | 0.422 |
| NASA north − south | +0.1927 | [0.1573, 0.2281] | [0.1240, 0.2625] | 0.514 |

A paired comparison of two series with shared variability is not equivalent to subtracting two estimates assumed independent. In the recent global cross-product contrast the estimated residual-score correlation is 0.963; ignoring it makes the interval about 4.9 times as wide. In the NOAA Arctic/global contrast the estimated correlation is negative (−0.112), so ignoring covariance instead makes the interval slightly too narrow. These are illustrative consequences of the particular estimator and data; they are not measurements of independent observational uncertainty, causal attribution, forecasts, or formal evidence of agency disagreement.

## Method

The protocol was frozen before computing results ([PROTOCOL.md](PROTOCOL.md), SHA-256 recorded in PROTOCOL.sha256). Let the annual slope influence score for series j be the centered year multiplied by its fitted OLS residual, divided by the centered-year sum of squares, and multiplied by 10. Apply the Bartlett kernel with the same n/(n−2) correction used in the original study. The variance of the paired slope difference equals V_left + V_right − 2 C_left,right. The zero-covariance counterfactual removes only that last term. The correlation is C / sqrt(V_left V_right), defined for positive marginal variances. The code checks the variance identity, direct HAC on the paired difference and a separate full-design NumPy least-squares/Bartlett matrix computation. All 144 values of existing archived paired slopes, standard errors and interval endpoints at lags 3 and 5 were reproduced to absolute tolerance 1e-12.

See [full results](results/contrasts.csv). Variance units are squared °C/decade. Lag choice is reported as sensitivity, not chosen for significance; normal intervals are approximate regression summaries and omit published agencies' observational uncertainty. Product histories overlap, windows overlap, and no correction for multiple comparisons is applied.

## Reproduce

From the repository root, using Python 3.12 and the existing NumPy dependency:

```sh
(cd paired-trend-covariance && python -m unittest -v)
python paired-trend-covariance/analyze.py --out /tmp/paired-trend-replay
cmp paired-trend-covariance/results/contrasts.csv /tmp/paired-trend-replay/contrasts.csv
```

Verified on Apple Silicon with Python 3.12 and NumPy 2.3.5: seven unit tests, 120 direct and full-matrix checks, 144 existing archival-field checks, and two byte-identical CSV replays. Original data, inputs, source attribution, protocol and reports are unchanged. Original analysis software follows the root MIT code license. Prepared with automated development assistance; not peer-reviewed or endorsed by either agency.

The root one-command checker also replayed the now seven-study portfolio: 61 tests passed, 27 archived result files reproduced byte-for-byte, and both legacy ensemble audit JSON files met their original bounds.
