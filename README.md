# How much does the choice of time window change measured global warming?

**Independent reproducibility study of official NASA GISS and NOAA NCEI temperature products (1880–2025).** The question is whether the trend estimate depends more on the choice of historical time window or on the choice of analysis product, and whether warming is geographically uniform.

## Main results

- [Estimator and single-year sensitivity extension](estimator-robustness/README.md): 240 matched recent windows, 480 slopes and 8,400 single-year deletion tests.

1. Both products identify **1996–2025 as the steepest warming trend among the 117 overlapping 30-year windows between 1880 and 2025**. NASA GISTEMP estimates +0.250 °C/decade and NOAA GlobalTemp +0.246 °C/decade for that window. Across all 117 windows their slope estimates correlate at 0.996, agree in sign in 115 windows, and differ by just 0.008 °C/decade on average in absolute terms. The NASA 30-year slopes range from −0.060 to +0.250 °C/decade, and the NOAA range is −0.049 to +0.246. Short historical periods can therefore look quite different despite agreement about the overall recent signal. These overlapping windows are **not** 117 independent tests.
2. In NOAA's 1970–2025 data, the land-only trend (+0.325 °C/decade) is about 2.39 times the ocean-only trend (+0.136). The Arctic band 60–90°N (+0.557) warms about 2.87 times as fast as the global land–ocean series (+0.194). For 1996–2025 the corresponding Arctic/global ratio is 3.22. These descriptive ratios are specific to the named product, band and period; they do not establish a causal mechanism or a future rate.
3. Northern and southern hemisphere trends differ: over 1970–2025 NASA reports +0.283 vs +0.122 °C/decade; NOAA reports +0.278 vs +0.111. The NOAA 60–90°S band trend is much smaller, and its approximate HAC interval includes zero in both selected periods. Regional variation does not contradict the global result.

![Trend-window sensitivity and regional trend contrasts](results/climate-trends.svg)

| Temperature product | 1970–2025 slope (°C/decade) | Approx. 95% HAC interval | 1996–2025 slope | Approx. 95% HAC interval |
|---|---:|---:|---:|---:|
| NASA global | 0.202 | [0.180, 0.224] | 0.250 | [0.206, 0.295] |
| NOAA global | 0.194 | [0.172, 0.216] | 0.246 | [0.205, 0.286] |
| NOAA land | 0.325 | [0.290, 0.359] | 0.409 | [0.362, 0.456] |
| NOAA ocean | 0.136 | [0.116, 0.155] | 0.172 | [0.129, 0.216] |
| NOAA 60–90°N | 0.557 | [0.490, 0.624] | 0.790 | [0.688, 0.892] |
| NOAA 60–90°S | 0.016 | [−0.010, 0.042] | 0.048 | [−0.023, 0.120] |

The intervals are approximate regression uncertainty using annual residual autocorrelation corrections, not the agencies' observational uncertainty or formal attribution confidence intervals. Both products use overlapping historical observations, so their agreement is not independent experimental replication; the study concerns consistency between differently processed products. No definitive acceleration breakpoint, prediction, causal conclusion, peer review or endorsement is claimed.

## Method and data

Ten annual series, 146 complete common years, 1,460 aligned series-year values. We retain agency-published annual values, excluding 2026 because only January–November were available at extraction. All three NASA series were checked for twelve valid monthly observations in each included year; no interpolation, synthetic observations or gap filling was done here. Compare identical years, subtract each series' 1991–2020 mean to align published baseline conventions, and compute OLS slopes on the pre-specified periods in [PROTOCOL.md](PROTOCOL.md). Constant rebasing does not affect slope. Regression standard errors use a Bartlett-weighted Newey–West HAC estimator (lag 3; lag 5 sensitivity recorded), finite sample n/(n−2) correction and approximate normal 95% interval. Any missing NOAA variance columns are not interpreted as zero error and are not used; no official observational uncertainty is integrated. Temperature anomalies in kelvin differences and Celsius differences share the same increment.

Source snapshots are preserved unmodified, with original agency attribution and retrieval dates:

- NASA GISTEMP Team (2026), *GISS Surface Temperature Analysis (GISTEMP), v4*, [data downloads](https://data.giss.nasa.gov/gistemp/data_v4.html), accessed December 26, 2026. Global/Northern/Southern Hemisphere L-OTI annual series. Lenssen et al. (2024), [A GISTEMPv4 observational uncertainty ensemble](https://doi.org/10.1029/2023JD040179). NASA GISS uses 1951–1980 anomaly baseline.
- Huang, Yin, Menne and Vose, NOAA Global Surface Temperature Dataset (NOAAGlobalTemp), version 6.1.0, November 2026 snapshot, [NCEI data documentation](https://www.ncei.noaa.gov/products/land-based-station/noaa-global-temp), [data DOI](https://doi.org/10.25921/vvaa-wq11), [time-series source directory](https://www.ncei.noaa.gov/data/noaa-global-surface-temperature/v6.1/access/timeseries/), accessed December 26, 2026. NOAA uses 1991–2020 anomaly baseline. Source readme provides data columns and zone naming.
- Exact download URLs are in `data/SOURCES.md` and SHA-256 identifiers in `SOURCES.sha256`. NOAA explains reuse of agency data [here](https://www.noaa.gov/office-education/outreach-communication/faq); NASA GISS requests source and publication credit. Original data are not claimed as our own; this analysis does not imply NASA or NOAA affiliation/endorsement. Original software code is MIT-licensed; see [LICENSE-CODE](LICENSE-CODE). Agency data retain their source attribution and usage terms; no new license is granted over agency materials.

## Reproduce

Python 3.12, standard library for study; independent HAC matrix audit uses NumPy. Source data are included so no network is required to rerun the analysis.

```sh
sha256sum -c SOURCES.sha256
sha256sum -c FROZEN.sha256
python -m unittest -v
python study.py --source . --out fresh-results
python audit.py --source . --out fresh-results
python figure.py fresh-results fresh-results/climate-trends.svg
```

Five regression tests passed. Independent validation reproduced 1,460 rebased values, 96 exact rational slope and independent matrix-HAC interval calculations, 702 rolling-window exact slopes and 351 differences. A second full computation reproduced results byte for byte. This is a transparent descriptive data-science research artifact based on publicly available historical climate records, not a new peer-reviewed climate paper. Prepared with automated development assistance.

### Optional strict original-report audit

To verify the complete original fixed report without changing any result files (using the same NumPy requirement as the original independent HAC audit):

```sh
python audit_strict.py
python -m unittest -v test_audit_strict.py
```

The optional checker verifies the exact historical `SOURCES.sha256` and `FROZEN.sha256` manifests and their 13 listed files; exact coverage of 146 annual years, 96 unique preset trend keys and sample sizes/HAC lags, and 351 distinct 30-year region/window rows; all six primary/secondary period contrasts from exact rational OLS slopes; and all fields of the three rolling-window summaries, including sign agreement, ranges, mean/max absolute differences, Pearson correlation and the latest rank. Latest ordinal rank is the count of slopes less than or equal to the latest exact rational slope (ties included); zero is treated as its own sign. Correlation is independently reconstructed with rational centered cross-products and a final floating square root. Summary numeric comparisons use absolute/relative tolerance 1e-12; exact counts/ranks and fixed keys have no tolerance. The unchanged original independent annual, slope and matrix-HAC interval audit runs afterward. Use `--source` and `--out` for a separate exact source checkout and original-format fresh report; no files are overwritten. Run without Python `-O` because the original audit uses assertions.

Thirteen new regression checks use only temporary copies and include duplicate/missing keys, altered sample sizes, incorrect contrasts and rolling summaries, source checksum failures, exact ties/zero signs, and retention of original numerical checks. Both full Linux Python 3.12.16/NumPy 2.3.5 replays reproduced all six frozen result files byte for byte. The original source snapshots, protocol, study, audit and result files remain unchanged. `ARTIFACTS.sha256` remains the historical artifact manifest; the living README has changed as extensions were added. This checks fixed-source report consistency only, not new data, future rates, causal attribution, agency endorsement or peer review.

Independent Apple silicon check (27 December 2026): all 13 new and five original unit tests passed, and the full separate replay with the strict audit and regenerated SVG reproduced the six original result files byte-for-byte. The original source and result files were not rewritten.

## Follow-up: HadCRUT5 ensemble and infilling sensitivity

[HadCRUT5 5.2.0.0 ensemble trend audit](hadcrut5-ensemble-trend-audit/README.md) checks 47,200 member-window slopes across the two official annual ensembles. The 1996–2025 window ranked first for 200/200 analysis and 182/200 non-infilled members. Six tests passed; the Mac replay matched every result table and chart byte for byte, with roundoff-only differences in two numerical audit maxima. These are descriptive ensemble results, not full uncertainty intervals or independent experimental replicates. Met Office data retain their source OGL v3 attribution.

## Follow-up: calendar-month decomposition

[Calendar-month coverage and seasonal trend audit](calendar-month-decomposition/README.md) independently reproduces 438 annual reconstructions, 171 fixed slopes, and 1,314 historical ranks from the pinned NASA monthly snapshots. Omitting December changed historical ranks by up to 12 positions; equal-month and official annual trends remain close for the fixed periods. Six tests and an exact Mac result replay passed. Matched complete historical years only; no incomplete-2026 annual inference, causal attribution, or agency endorsement.

## Follow-up: HadCRUT5 slope-estimator sensitivity

[HadCRUT5 OLS versus Theil–Sen](hadcrut-estimator-sensitivity/README.md) verifies 94,400 estimator/window/member slopes and 68,800 deletion calculations. Recent window ranks first in 195/200 infilled and 191/200 non-infilled members with Theil–Sen, vs 200/200 and 182/200 with OLS. Seven tests, independent numerical audits and exact Mac replay passed. Distinct estimands, descriptive ensemble sensitivity, not independent-trial probability or climate attribution.

## Follow-up: historical window-length rankings and overlap

[Historical window ranking and overlap audit](historical-window-ranking/README.md) compares 3,210 exact OLS slopes across five full historical window-length grids and six paired global/hemispheric annual series, contrasting all earlier windows with earlier windows disjoint from the latest. Both products rank the latest global trend first at all five lengths; Southern Hemisphere 40/50-year ranks are sensitive to comparator restriction. Exact pairwise-product oracle, prior 30-year archive agreement, five controls and byte-identical replay verified. These are descriptive ranks and overlap counts, not independent tests, inference or forecast.

## One-command reproducibility check

Run the original analysis and all six follow-up studies in one offline replay, using Python 3.12 and the existing pinned numerical dependencies:

```sh
python -m pip install -r hadcrut-estimator-sensitivity/requirements.txt
python verify_research.py
```

After the dependencies are installed, the checker needs no network. It uses new temporary output directories, isolates the fixed-name estimator outputs, verifies source checksums, runs each study's unit tests and independent audit, and compares the regenerated report inventory and bytes with the archived outputs. The two HadCRUT ensemble audit JSON reports retain exact check counts/other fields and validate only the three floating-point error maxima against their original audit bounds; no byte-identity claim is made for those maxima. Do not use Python's `-O` flag.

Original six-study verification on Apple Silicon, 27 December 2026: 54 tests passed (49 prior tests and five new checker controls); 26 report files reproduced byte-for-byte and both ensemble audit reports met the original bounds, including all 47,200 previous OLS slope comparisons. The checker controls reject changed/missing/extra result files, source-checksum changes, altered counts/fields, and nonfinite or out-of-bound numerical audit values. Original source files, results, protocols and licenses are unchanged. This is an engineering reproducibility check, not a new climate result or independent peer review. Prepared with automated development assistance.

## Follow-up: paired trend covariance

[Paired climate-trend covariance audit](paired-trend-covariance/README.md) decomposes the regression-only uncertainty of eight paired NASA/NOAA and regional differences across three periods and five HAC lags. Ignoring estimated cross-series covariance made the counterfactual interval wider in 115/120 combinations and narrower in five. Seven tests, a separate full-design matrix oracle, 144 archived-field checks and two identical replays passed. These are descriptive estimator sensitivity checks, not independent observations, official uncertainty, or causal attribution.

## Follow-up: fixed-knot trend sensitivity

[Fixed-knot descriptive trend audit](fixed-knot-trend-audit/README.md) compares 288 linear and broken-line fits over 96 prespecified historical cases. The global slope change is positive across the fixed grid in both models, but the Southern Hemisphere 1950-start sign depends on the model and knot; six tests and 1,248 exact model-field checks passed. This is descriptive in-sample sensitivity, not breakpoint detection or causal inference.
