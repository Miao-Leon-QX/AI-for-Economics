# Data provenance, attribution and output dictionary

## Upstream sources

United Nations Statistics Division (UNSD), [Global SDG Indicators Database archive](https://unstats.un.org/sdgs/indicators/database/archive), post-update CSV ZIPs for 2019-10-03, 2020-12-25, 2021-12-20, 2022-12-16, 2023-12-15, 2024-12-13, 2025-12-12 and 2026-12-15. Retrieved 26 December 2026. Cite the UN database plus the relevant indicator custodian in any reuse. [Machine-readable links, byte sizes and SHA-256](../data/sources.json).

| Series | Indicator | Provider | Extracted observations |
|---|---|---|---:|
| NY_GDP_PCAP | [8.1.1, real GDP per capita growth](https://unstats.un.org/sdgs/metadata/files/Metadata-08-01-01.pdf) | UNSD | 35,874 |
| SL_EMP_PCAP | [8.2.1, real GDP per employed person growth](https://unstats.un.org/sdgs/metadata/files/Metadata-08-02-01.pdf) | ILO modelled estimates | 33,431 |

These are percentages of annual growth. A negative value describes one annual decline. It does not by itself diagnose a national recession. 2% is a research sensitivity cutoff. No SDG target is inferred. We use the UN archive as released rather than revising or repairing source estimates. Changing imputation, precision, national accounts bases, employment definitions or population estimates may all affect results. Do not assign a mechanism solely from a revision.

The raw ZIPs are publicly downloadable. They are excluded from the repository. Original code and documentation are under MIT. Derived ranks and indicators are independent research transformations. No upstream data, institutional branding or third-party rights are relicensed. Check provider conditions before separately republishing original values. [UNdata terms](https://data.un.org/Host.aspx?Content=UNdataUse) concern data on that service and are not assumed to be a blanket license for all historical archive downloads. [UN terms](https://www.un.org/en/about-us/terms-of-use) and the custodians' policies remain relevant. The project is independent of the UN and ILO.

## Original 2020–2023 study

`areas.csv` freezes the 248 M49 and ISO3 pairs in the first English table of the [M49 overview](https://unstats.un.org/unsd/methodology/m49/overview/), selected columns M49 Code and ISO-alpha3 Code, ordered numerically. M49 integers omit leading zeroes. The filter removes aggregates and codes outside that crosswalk, including former territories and areas coded differently in the SDG series, such as 412. It is a technical filter. No inference about legal status is intended.

`src/extract.py` checks archive bytes and CRC, filters exact series codes on single physical lines in these releases, checks field counts, percentage units and the published full series count before filtering. UTF-8 is preferred, with a Latin-1 fallback. Non-numeric missing markers are excluded. Duplicate keys raise an error. The two private CSVs use vintage, M49, ISO3, target year, growth_pct, nature and base_period. The extraction writes dropped area codes locally. A release year names the one exact snapshot selected that year. The two series are never pooled into one outcome.

In the original study all models use the snapshot from t−1. Inputs end at t−3 for a consistent lag. The first training label is 2007. Each training window precedes its own target but is taken from that one available origin vintage. We fit an expanding pooled sample, not a separate national time series. No target-year feature tuning is performed. Exposure to previous observations of the same areas is intentional. The 2020–2023 replay is temporally separated within each origin, with historical design decisions made after the fact. There is no prospective or geographically independent validation. The worker screen uses the common evaluation coverage for each target, which creates a limited retrospective selection condition. Both indicators share a GDP component.

The 13 predictors use five lags, mean, population standard deviation, min, max, endpoint difference, negative fraction, latest rate minus cross-sectional median and mean minus cross-sectional median of means. A pooled standardized logistic regression (C = 1) and a forest (300 trees, minimum leaf 25, square-root feature sampling, seed 1701) output event probabilities. The two deterministic rules use negative five-year mean and negative last available value. Ranks descend after rounding scores to ten decimals with ISO3 ascending ties. AUC and average precision use the resulting unambiguous ordering. Fit lists and cutoffs separately per outcome. The worker models use a common cutoff at t−3 even if later inputs were available.

## File guide

| File or folder | Content |
|---|---|
| `data/rank_panel.csv`, `data/worker_rank_panel.csv` | Derived ISO3, target, threshold, 1-based rank for forest, logit, mean5 and last, and binary yYYYY outcome for each scoring vintage. Blank means outside the scoring window. |
| `data/example.csv` | The k = 22 example's full 210-row input. |
| `results/model_performance.csv`, `worker_model_performance.csv` | Origin, maximum training year, fit sample, scored areas, event counts, AUC, AP and top-20/50 hits. |
| `results/capacities.csv` | Cell-level endpoints. a_old through b_new are hits. m0 and m1 are raw A−B margins. eligible means both have the same nonzero sign. p, n, floor, protected and adverse/favourable lists use winner orientation. need is per-sign depth. Blank cells have no shared strict winner. |
| `results/pairs.csv` | An optimal coordinating group by target, threshold, release pair and model pair across all eligible k. max_single_k_cost is a lower bound on this group size. |
| `results/dashboard.csv` | One optimal group across all six pairs, number of changed labels, size of the union of separate plans and largest pairwise requirement. |
| `results/excursions.csv` | Each observed middle margin below the endpoint floor. Gap equals adverse returning-label count minus slack. |
| `results/summary.csv` | Main consecutive sampled releases, earliest-to-latest comparisons and all pairs. A capacity window restricts counts. The reported plan protects all eligible k. The full-grid maximum k in worker tables is the global maximum. Within-year maximum is N−1. |
| `results/worker/` | Analogous capacity, pair, dashboard, excursion and summary tables for the worker series. |
| `results/matched*.csv` | Common-area lists scored under either outcome definition. n in aggregate summaries counts row-transition exposures. |
| `results/paired*.csv` | Restrict both outcomes to the same eligible cells. matched_margin requires identical signed endpoint margins. c and w denote per capita and worker. H counts changed labels in the symmetric difference. |
| `results/sensitivity*.csv` | Vary the forest seed or rescore fixed zero-threshold rankings at alternative event cutoffs. |
| `formal/lean.txt` | Axiom reports from Lean 4.19.0. |

Within the detailed outputs, adjacent means consecutive sampled annual releases. Long denotes the earliest scored snapshot to 2026. A case can belong to both. same_all includes the two endpoints. actual_opposite and actual_tie can both be true at different intermediate snapshots. below_floor counts cells, whereas multiple excursion rows may belong to one cell. uniform_touch and uniform_flip assume uniformly random row order and independent row visibility, before grouping. They are mathematical scenarios. A strict opposite endpoint or an endpoint tie is excluded from protection.

## 2014–2023 forecasts and 2018–2023 target-year estimates

**Forecast inputs.** [World Bank, World Development Indicators archives](https://datatopics.worldbank.org/world-development-indicators/wdi-archives.html), ten archived Excel ZIPs dated 2013–2022. The file names, workbook timestamps and checksums are in [wdi_sources.json](../data/wdi_sources.json). The archive index is evidence of the release period. A workbook timestamp alone cannot prove an exact public release time. The policy uses the listed pre-December workbook in each origin year. The [per-capita growth rate](https://data.worldbank.org/indicator/NY.GDP.PCAP.KD.ZG) enters directly. For [GDP per person employed](https://databank.worldbank.org/metadataglossary/world-development-indicators/series/SL.GDP.PCAP.EM.KD) the archived indicator is a level in constant PPP units. We compute 100 × (level at year j / level at j−1 − 1) in the **same vintage**, requiring both levels positive. No growth rate mixes two PPP bases across vintages. PPP reference years, revisions and employment estimates can still differ. Values in the local extract are decimal percentages rounded to 10 places. WDI training series are proxies for, and need not equal, the UN outcome series. See the [World Bank terms for datasets](https://www.worldbank.org/ext/en/legal/terms-conditions/datasets) and relevant third-party notices.

**Timing.** For target t select vintage t−1, with five feature years t−8 through t−4. The 2015 worker workbook ends at 2012, so a common t−4 cutoff avoids filling later gaps. The local panel includes eligible inputs from year 2000 through vintage−2 when available. The fitter explicitly trims it to the earlier cutoff. Fit labels s range from 2008 through t−4 and feature years s−8 to s−4, all as recorded in the one origin workbook. Missing windows are dropped. The forecast classifier predicts negative WDI growth and is assessed against subsequent UN negative-growth labels. This is a cross-source retrospective evaluation. The fixed mapping excludes aggregates and non-matching codes.

**Target-year design.** For 2018 only, the 2018-12-30 [Gapminder, SDG indicators, v0.0.1](https://github.com/open-numbers/ddf--unstats--sdg_indicators/tree/1f639e8bdd7250536f6ce57aa03579fd660f0604) metadata reports CC BY 4.0. The mirror’s README attributes its data to the UNSD API. The mirror supplies the two series at an earlier point in time than the regular official archive. We map its numeric area codes, restrict years, then train. The 2019–2023 inputs use the official UN snapshots in year t. Features span t−7 to t−3. Fit labels s span 2007 through t−3. The same-year snapshot could reflect within-year information. These results are shown separately. The summary starting in 2019 removes dependence on the mirror. This is a simulation of a target-year estimate without high-frequency inputs.

**Scoring for both extensions.** Retain the original scores’ ranking of all origins, then compress ranks on the intersection of their coverage with both UN scoring years. Set v = max(2019,t+2), using (v,v+1). There is one pair per target. For 2014–2017 it is 2019–2020. Only 2017–2023 uses constant lags. The years are distinct forecast exercises, with overlapping areas, shared releases and adjacent capacities. They are not independent experiments. The year, indicators, thresholds and comparison windows were selected retrospectively. The expanded analysis uses zero thresholds and seed 1701. The original alternative thresholds and seeds do not test every extension. No inference about actual batch orders is intended.

| File | Meaning |
|---|---|
| `data/extended_frozen.csv` | 5,903 design–indicator–target–area rows with full origin rankings. |
| `data/extended_scored.csv` | 5,861 rows after intersecting scoring coverage. Original order within each screen is preserved. The 42 dropped entries are listed by origin. |
| `results/extended/origins.csv` | Source year, feature cutoff, fit window, training size, retained areas and exclusions. |
| `results/extended/performance.csv` | AUC from ranks, event count and hits at 20 and 50, for both releases. |
| `results/extended/capacities.csv` | The 34,974 pair-by-capacity records for the two extensions. |
| `results/extended/pairs.csv` and `dashboard.csv` | Minimum total group. The groups field lists connected components of size at least two, separated by a vertical bar. forced_rows counts their members. peak_bound is the largest component size or zero. pair_only is one if every threatened cell has unit lead and one change of each sign. Only then is graph sufficiency guaranteed by this test. |
| `results/extended/years.csv` and `summary.csv` | All k and 10–50. Reversal percentage pools eligible cells. mean_year_pct weights nonempty years equally. areas and changed count area-year exposures. |
| `results/extended/paired_cells.csv` and `paired_summary.csv` | Ordered lists restricted to shared areas, scored under both outcomes for both training choices. exact_match = 1 restricts to identical signed A−B endpoint margins, 0 includes all jointly eligible comparisons. more_worker and more_capita count years by direction of the difference in reversible counts. |

## Reproducibility

Reference execution used Python 3.12.16 on Linux x86-64. See `requirements.txt` for numerical library versions. The offline replay avoids ML dependencies and reads the exact same ranks on macOS or Linux. Full training on a different processor or BLAS implementation can change extremely close rankings. If checksums fail, compare local data hashes, rank panels and changed cells before interpreting the discrepancy. Source archive checks are deliberately strict. Do not silently replace an archive with a more recent release.

The checksum file covers the 33 study CSVs and the two source manifests. Default replay rebuilds the combinatorial and matched outputs while checking the distributed fit and sensitivity files. Full replay refits the original and extended panels plus the original sensitivity runs. Local archives, raw extracts and environment files stay out of version control.

## Batch analysis in v0.3.0

The input is unchanged. The files below use 120 WDI forecast and 72 target-year model pairs from results/extended/pairs.csv. Each is tested under strict protection and with ties allowed. The two rules use the same 90 eligible capacities in the 2020 worker case. The fixed-lag seven-year sample is a subset of the ten-year sample. Counts for the two designs must not be pooled as independent observations.

| File | Contents |
|---|---|
| data/worker_plans.csv | Five candidate schedules from a set-packing search over two- and three-row subsets. All unlisted changes are singletons. |
| results/peak/pairs.csv | One exact minimum-peak plan per pair and rule. Spaces separate ISO-style IDs in a group. The vertical bar separates groups. Tied optima may differ in total cost. |
| results/peak/rows.csv | One smallest feasible batch for each changed row, with the entire complement allowed as a second batch. always_together includes the focal row. |
| results/peak/summary.csv | Peak distribution, strict vs tie comparison, and counts where the peak exceeds every individual minimum. The paired reduction count repeats across the two rules. |
| results/peak/worker_cuts.csv | All eligible k, raw A minus B changes, oriented unbatched floors, demands and attained floors for the five budgets. |
| results/peak/worker_weights.csv | The sign of each revision at five selected cuts and the two parts of its weight. |
| results/peak/worker_frontier.csv | The five fully specified solutions including singletons. Use these to choose between triple limits. |

The case is a retrospective example. The 36 rows count only revisions that changed the binary event label. A plan coordinates visibility in a downstream benchmark whose two endpoints are already known. No timing assumption about source agencies is inferred.

## Accessing supplementary tables

Run `python3 src/restore_tables.py` from `VintageGuard/` before opening any tables absent from the compact distribution. The 28 archived CSVs retain the paths and hashes listed in `CHECKSUMS.sha256`.
