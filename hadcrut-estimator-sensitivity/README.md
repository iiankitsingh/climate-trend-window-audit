# Sensitivity of HadCRUT5 trend-window ranking to slope estimator

Prepared for Ankit Singh with automated development assistance. This is a method-validation extension of the existing HadCRUT5 observational ensemble trend audit. It uses the same exact published HadCRUT.5.2.0.0 annual global 200-member infilled analysis and 200-member non-infilled datasets, restricted to complete 1880–2025 years. The comparison is descriptive: ordinary least squares (OLS) and Theil–Sen (median pairwise slopes, averaged middle values for even count), on the same 117 30-year windows and a fixed 1970–2025 period. Full protocol frozen SHA-256 7f7b80fcee17393cf9ae0fd36d9793b13c70ed8b2aec752a1ac57769a267740e.

## Main results
| Variant | OLS: recent window maximal | Theil–Sen: recent window maximal | Median recent OLS | Median recent Sen |
|---|---:|---:|---:|---:|
| Analysis (infilled) | 200/200 | 195/200 | 0.23761 | 0.23311 |
| Non-infilled | 182/200 | 191/200 | 0.21597 | 0.21045 |

Slopes in °C per decade. Recent window means 1996–2025; maximal includes ties. In the analysis ensemble five of 200 members change from rank one with OLS to lower rank with Sen (one rank 2 and four rank 3). In non-infilled, 182 members rank first with both estimators, nine move from rank below first with OLS to first with Sen, and nine rank below first with both. The methods disagree on whether the recent period is maximal for some members but the overwhelming majority rank it first under both. Descriptive proportions of modeled ensemble members are not independent-trial probabilities. Exact rank ties retained, no float tie-breaking.

Median 1970–2025 slopes: analysis 0.20668 OLS versus 0.20468 Sen; non-infilled 0.19786 versus 0.19491. Median per-member recent Sen-minus-OLS slope difference is −0.00438 °C/decade (analysis) and −0.00562 (non-infilled). These methods are distinct estimands; neither is an unbiased universal choice.

## Leave-one-year-out sensitivity
For each member and each of two fixed periods, delete each year one at a time while preserving actual year coordinates. Report max absolute change from full-period slope in each member. Median of that maximum (°C/decade):

| Variant and period | OLS | Sen |
|---|---:|---:|
| Analysis, 1996–2025 | 0.01353 | 0.01135 |
| Non-infilled, 1996–2025 | 0.01396 | 0.01635 |
| Analysis, 1970–2025 | 0.00453 | 0.00336 |
| Non-infilled, 1970–2025 | 0.00429 | 0.00371 |

The rank-based robust estimator has smaller median deletion sensitivity in three comparisons, but larger in one. Robustness is not uniform. These comparisons reflect deletion sensitivity to actual annual values, not confidence intervals, not a formal influence-function analysis, and not evidence that any specific year is erroneous. No years removed from primary analysis.

## Verification and replay
Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0. Two byte-identical full runs. All 94,400 estimator/window/member rows and 68,800 leave-one-year-out estimator calculations use exact decimal input and rational arithmetic after certified median rank; pairwise exact integer cross-products certify the candidate median positions, including ties. Independent SciPy/NumPy cross-checks: 2,560 full-period slopes, 6,880 leave-year-out slopes, 800 exact rank cross-checks. All 47,200 prior OLS rows matched within 1e-10 °C/decade. Seven tests and a complete exact Mac replay passed (including time gaps, exact ties, small-value precision, and synthetic outlier behavior).
Run:
```
sha256sum -c SOURCE.sha256
python -m unittest -v
python study.py
python audit.py
sha256sum -c replay.sha256
```
The study and independent audit explicitly read only the two named 5.2.0.0 ensemble files and check their pinned SHA-256 digests before starting. An unrelated or duplicate download in the same data folder does not become another ensemble; a missing or different required file fails explicitly. This source-selection correction leaves original inputs, protocol and numerical outputs unchanged.

Optional: `python audit.py ../hadcrut5-ensemble-trend-audit/results/member_slopes.csv` reproduces the prior OLS comparison if prior output is available; the fresh study and other audit checks do not depend on it. All exact slopes are included as Fraction strings in `member_slopes.csv`. `recent_ranks.csv` gives member-level rank, tie count and maximum-window starts; `leave_one_out.csv` contains min/max deletion slopes and maximum perturbations by member and period.

## Scope and limitations
These are modeled observational-uncertainty realizations, not independent observations; do not use ensemble member proportions as independent-trial probabilities. Overlapping windows strongly dependent. Neither these slopes nor ensemble summaries constitute complete observational uncertainty, inference on climate mechanisms, or future projections. Source-specific coverage and measurement uncertainty components outside the ensemble remain outside this analysis. No causal, novelty, forecast or statistical significance claim. The exact raw sources bundled here are only the two annual ensemble CSV files; the copied attribution also documents the prior audit's optional summary files, which are not needed here. Source data not altered.
Please cite Morice et al. (2021), *An updated assessment of near-surface temperature change from 1850: the HadCRUT5 data set*, DOI 10.1029/2019JD032361. Data © British Crown Copyright, Met Office 2026, Open Government Licence v3.0; original attribution and exact download URLs in data/SOURCES.md. Code follows existing project license upon integration; no new data license is granted.
