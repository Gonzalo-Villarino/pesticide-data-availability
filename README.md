# Pesticide data availability and crop classifications

Independent analysis of **existing public Eurostat and MUCF/EUMUDA data**. This is a reproducible work sample, not original field research, a commissioned study or an official MUCF/Eurostat analysis. Source observations and classifications belong to their respective publishers.

## What this answers

Which selected crop-country combinations have accessible pesticide-use records in the same reference year, and what needs checking before comparing them?

The scope is **five crops, seven requested countries, 2010–2024**, with three pesticide major groups: fungicides/bactericides (F), herbicides (H), and insecticides/acaricides (I). The 3,150-row lookup grid includes empty and unreturned combinations; it is not 3,150 independent observations.

## Results

| Collection period | Selected pairs with any numeric KG year | Six returned countries only | Years-with-data distribution (0 / 1 / 2) |
|---|---:|---:|---:|
| 2010–2014 | 13/35 | 13/30 | 22 / 13 / 0 |
| 2015–2019 | 14/35 | 14/30 | 21 / 13 / 1 |
| 2020–2024 | 13/35 | 13/30 | 22 / 10 / 3 |

- **17/35** pairs have numeric KG at least once. **9/35** have it in every collection period.
- Equal first/last totals hide turnover: **10** pairs in both, **3** only first, **3** only last, **19** neither.
- Requiring all three groups to be numeric in the same year changes the latest count to **12/35**. Germany/hops/herbicides/2023 is explicitly confidential; F and I are numeric.
- Switzerland was requested but **not returned in the response geography dimension**. Its five planned pairs remain visible as unreturned, not ordinary zero-use records. Italy is returned but has no numeric values in this selected slice.
- Exact unqualified EUMUDA species matching gives **18 major**, **12 minor**, **4 no exact record**, **1 conflicting**. Current classifications do not describe historical legal status. Netherlands carrots retain both major/minor source records.
- **33 of 315** crop/group/unordered-country-pair combinations have an identical numeric reference year. These are candidates for national-methods review, not approved comparisons or independent studies.

## Why descriptive statistics

The same purposively selected pairs recur across periods and share national collection systems. Survey timing, chosen crops, confidentiality and publication scope affect availability. Counts, distributions, paired transitions and explicit sensitivity analyses answer the practical screening question. ANOVA, rank tests, Fisher/chi-square tests or mixed models do not repair this frame. No p-values, population confidence intervals, causal conclusions, pesticide-risk rankings or dose estimates are reported.

**Zero availability is not zero pesticide use.** Surveys are periodic; more years with data is not a compliance score. Latest-cycle releases may be revised. KG is mass, not toxicity or risk; HA is treated area and is not summed. No KG/ha ratio is published.

## Figures and full report

![Pesticide data availability](04_Report/Pesticide_Data_Availability.png)

![Descriptive statistics](04_Report/Reporting_Statistics.png)

![Paired availability transitions](04_Report/Paired_Availability_Transitions.png)

![Current EUMUDA classification snapshot](04_Report/EUMUDA_Classification.png)

[Full analytical report](04_Report/Pesticide_Analysis_Report.pdf) · [Word version](04_Report/Pesticide_Analysis_Report.docx)

[Open the Tableau workbook](https://public.tableau.com/app/profile/gonzalo.villarino/viz/PesticideDataAvailabilityandCropClassifications/Reportingperiods) — five native tabs: Overview, Reporting periods, Descriptive statistics, Country comparison and Crop classifications. Tableau and the report use the same derived data, with source dates and limitations.

## Reproduce the frozen snapshot

Python 3 standard library is sufficient for the data analysis. R with ggplot2 generates the figures.

```sh
python3 05_Code/build_analysis.py
python3 05_Code/statistical_sensitivity.py
python3 05_Code/comparison_candidates.py
Rscript 05_Code/figures.R
```

`download_sources.py` refreshes public sources and changes the snapshot. Do not refresh when reproducing the retained results. All query URLs, retrieval timestamps and raw-response hashes are in `01_Sources/provenance.json`. The separate acreage snapshot and its provenance are included in the repository in that same folder for the join-key audit.

## Sources and attribution

Retrieved **11 December 2026**. Eurostat pesticide dataset updated **30 November 2026**. EUMUDA is the public snapshot at retrieval, not a historical panel. The 2017 guide is historical background, not evidence of current access restrictions.

1. [Eurostat pesticide-use dataset aei_pestuse](https://doi.org/10.2908/AEI_PESTUSE).
2. [Eurostat pesticide-use definitions and methodology](https://ec.europa.eu/eurostat/cache/metadata/en/aei_pestuse_esms.htm).
3. [Eurostat national quality reports](https://ec.europa.eu/eurostat/cache/metadata/en/aei_pestuse_esqrs.htm).
4. [MUCF Minor/Major Crops public database and definitions](https://minoruses.eu/eumuda/minor_major_crops).
5. [MUCF National Crop Areas guidance](https://minoruses.eu/eumuda/national_crop_areas).
6. [EUMUDA user guide, December 2017](https://www.eumuda.eu/media/files/Users_guide_EUMUDA_rev_0.pdf).
7. [Eurostat crop-area dataset apro_cpsh1](https://doi.org/10.2908/APRO_CPSH1).

Code and visualisations: Gonzalo Villarino Pizarro. MIT licensing applies to original code only; it does not replace third-party source-data terms. Retain source attribution when reusing the data. No confidential, employer-owned or original experimental data are included.

### Country and classification views

The country chart counts the five selected crops with at least one numeric KG year in each period. It measures accessible data, not pesticide quantities, reporting compliance or risk. Switzerland was requested but was not returned in the source geography dimension; Italy has no numeric observations in the selected slice. Neither means zero pesticide use. The classification heatmap displays the current MUCF/EUMUDA snapshot, not historical classifications or authorisations. Dutch carrots retain conflicting records.

Download the [country summaries](02_Data/country_statistics.csv) or [Tableau input](02_Data/Pesticide_reporting_periods.csv) as CSV for inspection in Excel or other tools.

Start with the [stakeholder overview](https://public.tableau.com/app/profile/gonzalo.villarino/viz/PesticideDataAvailabilityandCropClassifications/Overview) for the question, scope, findings, interpretation limits and practical next step. Its [text is archived here](03_Tableau/Stakeholder_Overview.txt).
