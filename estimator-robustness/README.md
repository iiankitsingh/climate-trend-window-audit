# Are recent warming trends sensitive to the choice of estimator or a single year?

Companion reproducibility analysis to the parent [climate trend-window audit](../README.md). We compare all 24 recent time-window combinations per series: 20, 30, 40 or 50 years ending in each of 2020–2025. The same periods are evaluated with ordinary least squares (OLS), Theil–Sen median pairwise slopes, and every leave-one-year-out OLS refit. Years retain their actual calendar spacing. Protocol fixed before calculation; no additional source data or model fitting beyond these estimators.

## Findings

- **The sign of recent global warming is robust across this grid.** Both NASA and NOAA have positive slopes in all 24 windows using either estimator, and all 1,680 individual global leave-one-year-out refits remain positive. Across the entire grid, their OLS rates range from 0.183 to 0.318 °C/decade (rounded).
- The NOAA Arctic band warms faster than the global series in all 48 matched estimator/window comparisons: the rate ratio ranges from **2.14 to 3.74**. NOAA land warms faster than the ocean in all 48 comparisons: ratio **1.52 to 2.86**. These are descriptive ranges over selected recent observation windows, not confidence intervals or projections.
- The Antarctic band's trend has both signs across recent windows. Its sign is positive in 19 of 24 windows for both estimators and remains positive under every leave-one-year-out refit in 18 windows. Regional trends differ; neither regional series is a substitute for the global one.

| Series | Full-window OLS range (°C/decade) | Theil–Sen range | All leave-one-out OLS range |
|---|---:|---:|---:|
| NASA global | +0.190 to +0.314 | +0.190 to +0.312 | +0.187 to +0.332 |
| NOAA global | +0.183 to +0.318 | +0.182 to +0.310 | +0.179 to +0.335 |
| NOAA land | +0.314 to +0.448 | +0.319 to +0.431 | +0.308 to +0.482 |
| NOAA ocean | +0.123 to +0.259 | +0.120 to +0.265 | +0.120 to +0.275 |
| NOAA 60–90°N | +0.550 to +0.904 | +0.539 to +0.869 | +0.531 to +0.956 |
| NOAA 60–90°S | −0.074 to +0.061 | −0.069 to +0.073 | −0.107 to +0.075 |

Largest absolute OLS vs Theil–Sen difference for the global products is approximately 0.010 °C/decade; largest one-year deletion effect for those products is 0.033 °C/decade. Variation in estimated slope magnitude therefore remains important even when sign is stable. The selected recent windows overlap heavily and the two data products share observations; these are neither independent tests nor evidence of causation. No inference about future trends, official uncertainty, or acceleration breakpoint is made.

## Reproduce

Source data, citations and agency attribution are unchanged from the parent repository. Original software is covered by the parent's MIT license; no new license is granted over source data. The underlying global products are NASA GISTEMP v4 and NOAA GlobalTemp v6.1. Source metadata and hashes: [data/SOURCES.md](../data/SOURCES.md), [SOURCES.sha256](../SOURCES.sha256). Prepared with automated development assistance; not peer reviewed or agency-endorsed.

Use Python 3.12+ standard library only:

```sh
python robust.py --source .. --out fresh-results
python audit.py .. fresh-results
python -m unittest -v
```

CSV outputs contain exact rational values; read them with Python's Fraction class to avoid rounding. Verified 240 windows, 480 full-window slopes, 8,400 single-year omission slopes, 96 matched contrasts and 10 summaries; six tests passed. Independent arithmetic reconstruction uses the parent's rebased input and Python statistics.linear_regression, with tolerance 2e-12 °C/decade. A second run reproduced every report byte-for-byte.
