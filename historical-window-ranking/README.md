# Historical trend ranks across window lengths: why overlap matters

This extension of the existing historical climate-trend study asks a narrow, descriptive question: how does the latest complete-window trend rank change when the window length changes, or when we restrict earlier comparison windows to those that do not share observations with the latest window? It uses the same December 26, 2026 source snapshots, fixes the annual cohort at 1880–2025, and retains the agency-published annual values and source attribution. It is not a new data collection, independent model replication, formal uncertainty analysis or attribution study.

## Results

The table gives the latest trend in °C/decade, its rank among all equal-length windows (1 = largest), and its rank after replacing the earlier comparison set with windows that end strictly before the latest window starts. Each pair is NASA / NOAA. Window lengths and comparison rules are fixed in [PROTOCOL.md](PROTOCOL.md), whose hash was recorded before computing the study outputs.

| Region | Length (years) | Latest slope NASA / NOAA | Rank all NASA / NOAA | Rank latest + disjoint NASA / NOAA |
|---|---:|---:|---:|---:|
| Global | 20 | 0.314 / 0.318 | 1 / 1 | 1 / 1 |
| Global | 30 | 0.250 / 0.246 | 1 / 1 | 1 / 1 |
| Global | 40 | 0.224 / 0.218 | 1 / 1 | 1 / 1 |
| Global | 50 | 0.207 / 0.198 | 1 / 1 | 1 / 1 |
| Global | 60 | 0.196 / 0.188 | 1 / 1 | 1 / 1 |
| Northern | 20 | 0.425 / 0.437 | 1 / 1 | 1 / 1 |
| Northern | 30 | 0.346 / 0.351 | 1 / 1 | 1 / 1 |
| Northern | 40 | 0.317 / 0.316 | 2 / 2 | 1 / 1 |
| Northern | 50 | 0.294 / 0.289 | 1 / 1 | 1 / 1 |
| Northern | 60 | 0.266 / 0.261 | 1 / 1 | 1 / 1 |
| Southern | 20 | 0.205 / 0.199 | 8 / 6 | 8 / 6 |
| Southern | 30 | 0.153 / 0.140 | 10 / 10 | 10 / 10 |
| Southern | 40 | 0.130 / 0.119 | 19 / 17 | 1 / 1 |
| Southern | 50 | 0.120 / 0.108 | 21 / 21 | 1 / 1 |
| Southern | 60 | 0.127 / 0.115 | 1 / 2 | 1 / 1 |

Three descriptive observations follow:

- The latest global trend is the largest historical equal-length OLS slope for both products at all five prespecified lengths. The latest global slope decreases across these five lengths. That pattern describes this chosen historical cohort; it does not establish acceleration, a breakpoint or a future warming rate.
- The comparison set matters, particularly for Southern Hemisphere windows. For example, the latest NASA 40-year trend ranks nineteenth of 107 windows in the full historical set, but first among the latest plus 67 earlier windows disjoint from it. The latest slope exceeds the strongest disjoint earlier slope by only 0.000844 °C/decade. The corresponding NOAA latest slope ranks seventeenth and first, with a disjoint margin of 0.006925 °C/decade. These small descriptive margins are not measurement-uncertainty bounds. At 20 and 30 years, neither product's latest Southern Hemisphere slope is maximal even in the disjoint comparison set.
- Adjacent windows reuse observations. At 30–60 years, all ten top-ranked global windows overlap the latest window in both products. At 20 years nine of ten do. Similarly, all ten top-ranked Northern Hemisphere windows overlap latest at 30–60 years in both products. This is an explicit overlap count, not an independent-trial count or estimate of effective sample size. Earlier windows disjoint from latest can still overlap each other and share serial dependence with latest. The two agency products also use overlapping underlying observations.

There are 127, 117, 107, 97 and 87 windows in the five full grids, respectively. There are 107, 87, 67, 47 and 27 strictly earlier disjoint windows, respectively (add latest for the restricted ranking). Exact ties receive the same best rank, and top-ten comparisons include all windows tied at the tenth cutoff. [Summary table](results/summary.csv) contains exact slopes/margins and all maxima start years. [Window-level aggregates](results/historical_windows.csv) contain calculated trend estimates and overlap counts, not raw annual observations; they make the entire fixed grid inspectable.

## Reproducibility

From this extension directory in the parent checkout (pinned baseline `5be0541cca992504193e86bd6d1eefb9bae1f70d`):

```sh
python3 -m unittest -v
python3 study.py --out fresh-results
python3 audit.py --out fresh-results
cmp results/summary.csv fresh-results/summary.csv
cmp results/historical_windows.csv fresh-results/historical_windows.csv
```

Standard-library only (tested on Python 3.12). The runner verifies the parent source-manifest fingerprint and all 11 source files before using the six annual series. It computes exact rational OLS slopes using centered integer weights and original decimal precision, without changing source data. An independent implementation reparses the original annual fields into rational/integer values and computes the OLS slope through the all-pair time and value difference identity; every 3,210 slope, overlap, rank and latest-minus-window margin matched exactly. All 30 summaries were independently checked. The 702 earlier published NASA/NOAA 30-year slopes matched within 5.55e-17 °C/decade (floating-point representation only). Five unit tests passed. A second calculation reproduced both result CSVs byte for byte. No new source files are included in this extension.

Sources: original parent [data inventory](../data/SOURCES.md), [source checksums](../SOURCES.sha256), [NASA GISTEMP v4](https://data.giss.nasa.gov/gistemp/data_v4.html), and [NOAA GlobalTemp 6.1.0](https://www.ncei.noaa.gov/products/land-based-station/noaa-global-temp) November 2026 snapshot, [DOI 10.25921/vvaa-wq11](https://doi.org/10.25921/vvaa-wq11). Source attribution and all original usage conditions remain unchanged; existing code license applies. This independent extension was prepared with automated development assistance. No peer review, agency affiliation/endorsement, causal inference, formal significance or forecast is claimed.
