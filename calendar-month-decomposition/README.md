# Do calendar-month coverage and seasonal weighting change historical temperature trend estimates?

A reproducible companion to the [climate trend-window audit](../README.md), using its three checksum-pinned NASA GISTEMP v4 monthly snapshots (global and Northern/Southern Hemispheres). The parent study used the official annual J-D series directly. This extension asks whether arithmetic from the published monthly values reproduces those annual trends, how warming rates vary across calendar months and seasons, and whether a matched Jan–Nov average preserves historical rankings. This is an independent descriptive data audit, not peer reviewed or endorsed by NASA.

## Results

All 438 series-years (three series × 146 complete years in 1880–2025) have twelve valid monthly observations and an official J-D value. The largest absolute difference between the equal-month reconstruction and the agency annual value is 0.005833 °C in each series; all 438 gaps are within 0.01 °C. These tiny differences are empirically consistent with printed precision but this does not establish NASA's internal weighting/rounding algorithm. No incomplete 2026 values enter any calculation.

| 1996–2025 series | Mean of 12 months / equivalent slope | Published J-D slope | Matched Jan–Nov slope | Range of 12 monthly slopes |
|---|---:|---:|---:|---:|
| Global | 0.24981 | 0.25028 | 0.25004 | 0.21471–0.28843 |
| North | 0.34616 | 0.34607 | 0.34400 | 0.28398–0.40741 |
| South | 0.15325 | 0.15337 | 0.15588 | 0.10699–0.18011 |

Units °C/decade, OLS on calendar year. Exact rational arithmetic verifies averaging twelve calendar-month slopes gives the same slope as annual equal-month means for all nine series/period combinations; published J-D is a separate comparison. All thirty-six fixed seasonal slopes are positive across the three periods, although magnitude differs (e.g., Northern Hemisphere SON 0.38681 vs JJA 0.31048 °C/decade in 1996–2025). DJF uses December of the preceding year. Season analysis uses common complete seasons 1881–2025, 1970–2025, 1996–2025; the 1880 DJF cannot be reconstructed without December 1879.

## Partial-year comparability

All three series rank 2024 first by equal-month, Jan–Nov and official J-D values across the fixed 1880–2025 historical universe. That does not mean rankings are generally identical: median absolute rank changes from omitting December were one position for all three series, with maximum changes of 8, 12 and 7 positions (global, north, south). The maximum absolute slope change across the nine fixed series/periods after removing December was 0.00263 °C/decade (southern 1996–2025). Competition ranking handles exact ties; rank ≤10 can contain more than ten years. This analysis uses matched months within already complete historical years. It neither estimates nor assigns a full-year rank to incomplete 2026. Partial-year averages should be compared with matching calendar-month windows, not relabeled as observed annual values.

## Reproducibility

The protocol was frozen before outcomes (SHA256 in FROZEN.sha256). Original calculations use Python standard-library Fraction arithmetic. Source data remain in the parent repository; source commit e59118410363689ba63a59f2c999149e4f95f0a4. Run from this extension's directory in a fresh parent checkout:

```sh
(cd .. && sha256sum -c SOURCES.sha256)
sha256sum -c FROZEN.sha256
python -m unittest -v
python study.py --source .. --out fresh-results
python audit.py --source .. --out fresh-results
diff -r results fresh-results
```

CPython 3.12.16 on cloud Linux x86-64, no third-party dependencies. Six unit tests passed; independent Decimal/integer reconstruction of all 438 series-years, 1,314 ranks and six rank comparisons, plus independent statistics.linear_regression calculation of 108 monthly, 36 seasonal and 27 annual slopes, maximum absolute slope discrepancy 5.55e-17 °C/decade. A second full run regenerated all six result CSVs byte-identically. Exact rational CSV entries may be parsed with Fraction. The calculation preserves source files and verifies exact hashes.

Source: NASA GISTEMP Team (2026), GISS Surface Temperature Analysis (GISTEMP), v4, [NASA GISS download page](https://data.giss.nasa.gov/gistemp/data_v4.html), parent extraction December 26, 2026. See parent [source inventory](../data/SOURCES.md) and [manifest](../SOURCES.sha256). Original snapshots use NASA's 1951–1980 reference baseline; constant offsets do not alter slopes or ranks. No new source data, re-licensing, or agency affiliation. Original source code falls under the parent MIT license. Prepared with automated development assistance.

Limitations: monthly slopes share observations/temporal dependence and are not independent tests; three series share data. No statistical significance, causal attribution, official observational uncertainty or future trend inference is made. Omitting only December is one fixed retrospective coverage experiment, not a guarantee for other patterns of missing data or extreme events.
