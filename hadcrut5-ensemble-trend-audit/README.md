# How stable is the steepest historical warming window across HadCRUT5 observational uncertainty realizations?

An extension to the [NASA/NOAA climate trend-window audit](../README.md). The prior study found the 1996–2025 30-year window had the largest fitted warming trend across the 117 overlapping windows between 1880 and 2025 in both NASA GISTEMP and NOAA GlobalTemp. This study introduces a third temperature-analysis product from the Met Office Hadley Centre and University of East Anglia's Climatic Research Unit, HadCRUT5 version 5.2.0.0, and asks whether the same window ranks first across its uncertainty ensemble, both with and without statistical infilling of data-sparse regions.

## Results

![HadCRUT5 ensemble trend-window sensitivity](results/trend-ensemble.svg)

| Global series | 1996–2025 mean slope, °C/decade | Member slope 2.5th–97.5th percentiles | Recent window ranked first | 1970–2025 mean slope |
|---|---:|---:|---:|---:|
| HadCRUT5 analysis (infilled) | +0.237535 | +0.229148 to +0.247337 | 200/200 (100%) | +0.206713 |
| HadCRUT5 non-infilled | +0.215669 | +0.210203 to +0.220707 | 182/200 (91%) | +0.197890 |

Both variant ensemble-mean curves rank the most recent window first, consistent with the earlier NASA (+0.250) and NOAA (+0.246 °C/decade; their own published-study snapshot) point estimates. The HadCRUT5 analysis ensemble's recent-minus-best-other-window slope gap remains positive in every member (minimum +0.001188, median +0.008494 °C/decade). In the non-infilled ensemble, 18 members rank 1974–2003 first and 1996–2025 second; the gap ranges from −0.005451 to +0.009740 °C/decade. Thus recent-window first-place rank is consistent across the infilled ensemble but **not universal in the non-infilled product**. There are no ties for first in either tested ensemble. This rank comparison is specifically about the fixed 1880–2025 window universe used by the earlier study, not a result over all time periods or alternative trend estimators.

All 200 members of each variant yield positive slopes in both selected recent periods. The recent ensemble-mean slope is +0.021866 °C/decade larger in the infilled analysis than in non-infilled. This comparison shows sensitivity to the **product variant**; combined methodological/coverage differences mean it is not an isolated causal estimate of infilling's effect. No matching of member numbers across variants is assumed.

## Design and validation

[PROTOCOL.md](PROTOCOL.md) fixed the study before computing outcomes. Four original official annual global CSVs were retrieved and checksum-pinned: 146 complete years × 200 realizations × two variants = 58,400 used member-year values. Compute ordinary least-squares slopes on the exact published decimal values using integer centered-year weights and rational arithmetic. Evaluate all 117 30-year windows plus the fixed 1970–2025 window for each of the 400 members. Percentiles use linear interpolation; rank and ties are computed in exact arithmetic. The raw archive includes source-published years outside this analysis but excludes 2026 from calculations.

47,200 member-window slopes were independently verified using NumPy least-squares with an intercept and floating-point year design (maximum absolute discrepancy 1.95e-16 °C/decade). 292 annual ensemble means independently match the agency's reported summary anomaly series (maximum discrepancy 7.65e-8 °C, consistent with printed precision). Six focused unit tests passed. A separate added rank audit independently checks all 400 recent ranks, winning window starts and rounded gaps (maximum absolute gap discrepancy 5.0e-11 °C/decade). Both full runs produced byte-identical result CSVs, JSON and SVG. Figure and rank cross-check were added after the frozen calculation as verification/presentation only.

The [Met Office download documentation](https://hadleyserver.metoffice.gov.uk/hadcrut5/data/HadCRUT.5.2.0.0/download.html) describes how ensemble members sample modeled uncertainties. The infilled ensemble does not encode additional regional coverage uncertainty, and non-infilled realizations omit separate observational measurement and sampling uncertainty components. The ranges in this audit are **spread across an ensemble**, not complete observational confidence intervals, regression sampling uncertainty, or future forecast uncertainty. Ensembles represent alternative reconstructions of largely the same measurements, not independent experimental replicates. NASA, NOAA and HadCRUT5 also use overlapping historical observations. Overlapping windows are dependent and no multiple-testing claim, causal attribution, acceleration-breakpoint inference or forecast is made.

## Reproduction

Python 3.12.16, NumPy 2.3.5, Linux x86-64. Source files are included under [their own attribution terms](data/SOURCES.md), so the calculation requires no network.

```sh
(cd data && sha256sum -c SOURCES.sha256)
sha256sum -c FROZEN.sha256
python -m unittest -v test_study
python study.py data fresh-results
python rank_audit.py data fresh-results
python figure.py fresh-results
diff -r results fresh-results
sha256sum -c ARTIFACTS.sha256
```

Outputs: [window summaries](results/windows.csv), [realization slopes](results/member_slopes.csv), [recent ranks](results/recent_ranks.csv), [rank summary](results/rank_summary.json), [primary audit](results/audit.json), [independent rank audit](results/rank-audit.json).

Sources: HadCRUT.5.2.0.0 data were obtained from http://www.metoffice.gov.uk/hadobs/hadcrut5 on 26 December 2026 (UTC) and are © British Crown Copyright, Met Office 2026, provided under an Open Government License, http://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/. Exact source URLs, version, terms, and hashes are in [data/SOURCES.md](data/SOURCES.md) and [SOURCES.sha256](data/SOURCES.sha256). Morice et al. (2021), [An updated assessment of near-surface temperature change from 1850: the HadCRUT5 data set](https://doi.org/10.1029/2019JD032361), JGR Atmospheres 126, e2019JD032361. The existing repository's code license applies to the analysis implementation; original agency data remain subject to their source terms. No Met Office, UEA, NASA or NOAA affiliation or endorsement is claimed. This independent descriptive extension is not a peer-reviewed publication or claim of scientific novelty.
