# Vintage Guard

[All economics projects](../) · Research software v0.3.0 · Portfolio edition

[Qixin Miao](https://github.com/Miao-Leon-QX) · [ORCID 0009-0003-8664-632X](https://orcid.org/0009-0003-8664-632X)

Can a forecasting model lose its lead while GDP data are being revised, even if it wins before and after the update?

Vintage Guard examines this question using fixed rankings of economies by the risk of negative growth. A model scores one hit for each reported decline on its top-k list. We study how the comparison changes as revised outcomes become visible, and which rows need to be published together.

[Research note (PDF)](docs/VintageGuard.pdf) · [Data sources](docs/DATA.md) · [Verification](docs/VALIDATION.md) · [Related work](docs/PRIOR_ART.md) · [Offline explorer](figures/Explorer.html)

## Project files

[Python](src/) · [Formal proofs and log](formal/) · [Figures](figures/) · [Tables](results/) · [Data](data/) · [Documentation](docs/)

The [supplement](supplement.zip) holds 28 additional CSVs, four vector figures, the standalone packaging metadata and a separate optional workflow example. The five visible tables include the schedules and their inputs. The default replay restores missing CSVs automatically. For the full tables alone, run `python3 src/restore_tables.py`. It checks the archived CSV hashes and preserves existing files. Keep the supplement intact when uploading or cloning. No workflow is activated by this edition. Before running individual modules or the tests on a fresh copy, restore the supplementary tables. Before running individual modules or the tests on a fresh copy, restore the supplementary tables.

## Two research questions

| Question | Main result | Where to start |
|---|---|---|
| When can a partial update reverse the result? | An exact reversal criterion and a minimum count of coordinated rows across all eligible list lengths. | [Theory](docs/THEORY.md) · [Lean](formal/VintageGuard.lean) |
| How large must one batch be? | An unbounded gap between individual and joint requirements, with five optimal schedules for a historical example. | [Proof](docs/PEAK.md) · [Lean](formal/Peak.lean) · [Case checks](formal/Worker.lean) |

The 2014–2023 forecast backtest uses archived World Bank World Development Indicators as inputs and later United Nations SDG releases as outcome labels. The rankings stay fixed while the labels change. The study covers real GDP per capita and real GDP per employed person.

## 1. Temporary reversals and minimum coordination

![Two ways a ranking changes](figures/two_paths.png)

For negative real GDP growth per capita in 2021, a logit screen finds 9 cases in 22 places and a random forest finds 8. Both the 2023 and 2024 releases give these totals. Applying just the Liberia and Timor-Leste revisions changes them to 7 and 8. The minimum single group protecting all capacities with the same strict winner in these releases contains four rows, **BDI, GNQ, LBR and TLS**. This is a counterfactual order of row updates. The second panel traces an actual sequence of five archived releases for a different target and method pair.

For an eligible capacity let m₀ and m₁ be the same winner's two positive hit margins. Let H count label changes inside the symmetric difference of the two lists. The smallest lead attainable by partial refresh is

$$L=(m_0+m_1-H)/2.$$

A strict reversal is possible exactly when H exceeds the sum of the margins. To keep the lead strictly positive, a single joint update must cover at least max(0, 1 − L) rows of each sign at that capacity. Across all capacities this reduces to two minimum interval multicovers. The same minimum coordinated-row cost applies if several batches are allowed with arbitrary ordering. The core results are proved in [Lean](formal/VintageGuard.lean).

## 2. Minimum peak batch size

**No pair has to stay together, yet an arbitrarily large simultaneous update can be unavoidable.** For each n ≥ 3 we construct rankings with 3n changing labels. Each row can belong to a two-row batch in some optimal plan. Each specified pair can be separated in some optimal plan. These plans may differ. The smallest possible maximum batch size is exactly n. The minimum peak drops from n to two if a temporary tie is acceptable. See [pages 10–13](docs/VintageGuard.pdf), [construction and proof](docs/PEAK.md) and [Lean statements](formal/Peak.lean).

![Strict and tie-permitting peak sizes and exact operating choices in 2020](figures/peak.png)

Among 120 forecast cases spanning 2014–2023, 47 require a peak of at least three under strict protection. Allowing ties reduces the peak in 84 cases. All 120 then need at most two. One of the 72 additional target-year cases still needs three. These are overlapping historical comparisons.

In the 2020 GDP-per-worker forecast, comparing the forest with the five-year mean, 36 labels change. A pair-only plan cannot protect all 90 eligible list lengths. With a maximum of three rows per batch, raising the allowed number of triples from one to five reduces the minimum coordinated rows from 27 to 23. See the [five complete schedules](results/peak/worker_frontier.csv), [all 384 plans](results/peak/pairs.csv), [finite checks](formal/Worker.lean) and [validation](docs/VALIDATION.md). The offline explorer covers the original examples. The new schedules are supplied as tables.

## Ten-year backtest

The forecast backtest spans **2014–2023**. The cleanest time comparison uses **2017–2023**. The two revised outcomes are declines in real GDP per capita and per employed person. Counts show where some partial refresh can reverse the shared strict winner. The target-year and original UN studies overlap with the forecast study.

| Design and input vintage | Target years | Per capita | Per worker |
|---|---|---:|---:|
| WDI from t−1, UN scores t+2 and t+3 | 2017–2023 | 25 / 5,267 (0.47%) | 808 / 4,368 (18.50%) |
| WDI from t−1, longer lags before 2017 | 2014–2023 | 29 / 7,672 (0.38%) | 823 / 5,683 (14.48%) |
| SDG in target year, 2018 via Gapminder | 2018–2023 | 58 / 4,940 (1.17%) | 761 / 3,856 (19.74%) |

![Annual percentages of possible strict reversals in the forecast extension](figures/ten_years.png)

At common scoring lags we re-rank common areas using the per-capita forecasts. Among 344 comparisons with identical signed margins across the two outcomes, 3 permit reversal under per-capita labels and 17 under per-worker labels. With per-worker forecasts the counts are 1 and 43 among 328. This is a retrospective diagnostic. The latest-value rule has the highest mean annual AUC of these four approaches on the later releases in the seven-year comparison. No advantage for machine learning is assumed.

### A capacity-by-capacity audit can miss a hard constraint

In the 2018 forecast, compare the forest and logit for GDP per capita. At k = 127, Lesotho and Nauru must move together to prevent a tie. At k = 158, Nauru and Timor-Leste must move together. All three must therefore be visible as one batch. See Example 3, then change the slider to 158. In 11 of 120 pairwise forecast problems the largest forced component exceeds the largest cost at any single k. We prove that the gap can grow without bound. The minimum total count and minimum peak batch size answer different questions. See [the proof guide](docs/THEORY.md).

## Replay without downloading data

Open `figures/Explorer.html` locally in a browser after extracting the repository. No server, network connection or API key is needed. GitHub's file viewer shows the source. The first two examples reproduce Figure 1. The third demonstrates forced batches.

Use Python 3.12. The default replay uses only the standard library and reads the frozen derived data in `data/`. Run from the VintageGuard project directory.

```bash
python3 src/reproduce.py --check
python3 src/my_lists.py data/example.csv --min-k 22 --max-k 22 --peak
```

For your own two lists, supply the same five CSV columns as `data/example.csv`. Use one unique whitespace-free ID per row, two rank permutations from 1 to N with 1 highest priority, and two binary event labels. Omit the capacity flags to cover 1 to N−1. With `--peak` the tool reports exact plans under both rules. IDs must also exclude the vertical bar. Spaces separate rows and a vertical bar separates batches. Exact peak search can be expensive on large inputs. Add `--save audit.json` for details. The joint refresh must be visible as one change to readers. The code computes a plan. It does not write to your database.

## Verify the theory

Install [Lean with elan](https://lean-lang.org/install/) and run the following from the folder containing `lean-toolchain`. The source imports only Std.

```bash
lean --version
python3 src/check_lean.py
```

Lean 4.19.0 checks 88 theorem and lemma declarations across the three proof files. [Axiom reports](formal/lean.txt) and [proof scope](docs/THEORY.md) describe which steps have been formalized. The proofs cover the stated mathematical models and encoded case certificates. Python tests check the data and algorithms separately.

## Refit from the source archives

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python src/reproduce.py --full --lean --check
```

The full replay retrieves about 1.15 GB in 8 UN ZIPs, 10 World Bank ZIPs and two 2018 SDG mirror files unless cached under `local/archives/`. It verifies each source hash, extracts two series, refits the models and runs all checks. `--analysis` runs the independent integer-program audit and regenerates figures and the note without refitting. `--lean` is optional for the numerical replay. The paper script typesets authored text tied to these data. Rewriting the study requires reviewing that text. PDF and graphics bytes are excluded from numerical checksums. See [data notes](docs/DATA.md) for dependencies and sample selection.

For a refit from existing local extracts, place the three verified growth CSVs in `local/` and the two pinned Gapminder files in `local/archives/`. Run `python src/reproduce.py --refit --lean --check`. See [validation](docs/VALIDATION.md) for the optional second workbook parser and checks. The extended target-year SDG comparison is separate from the WDI forecasts. All designs are retrospective.

## Original UN-only forecast comparison, 2020–2023

| Negative growth outcome | Eligible cells | Tie or worse possible | Strict reversal possible |
|---|---:|---:|---:|
| Real GDP per capita | 8,220 | 347 | 41 (0.50%) |
| Real GDP per employed person | 6,745 | 1,859 | 762 (11.30%) |

A cell fixes a target, two consecutive sampled annual snapshots, a model pair and a capacity. Only cells with the same strict winner at both endpoints are eligible. Four annual targets, six model pairs and nested capacities generate strongly dependent observations. These are descriptive counts of possible states. They do not estimate how often an actual database or forecast fails. Results change with the conditions of the experiment.

![Worst-case risks by year](figures/annual_risk.png)

With per-capita rankings held fixed on common areas, the same signed margins at both endpoints occur across outcomes in 475 eligible cells. The corresponding counts allowing reversal are 9 and 37. This post hoc comparison changes the event definition and cannot identify the cause of a revision. Complete tables, including ineligible comparisons, alternative cutoffs and seeds, are in [results](results/).

## Use and limits

The method applies to staged benchmark refreshes or stale feeds when both releases are known and forecasts stay fixed. A full snapshot swap is simpler if it is available at low cost. The method gives no guarantee for future releases, retrained lists, population weighting or causal policy decisions. A historical intermediate release can contain labels absent from the two endpoints. The research note derives a lower bound on such changes. This project is exploratory and has no institutional endorsement.

## Sources and reuse

The original software and documentation are offered under the [MIT license](LICENSE). Underlying data remain subject to provider terms. Cite the United Nations Statistics Division, Global SDG Indicators Database, the named custodians, the World Bank WDI and Gapminder’s SDG mirror. See [data notice](docs/DATA.md) and [UN sources](data/sources.json) and [extension sources](data/wdi_sources.json). No bulk UN archives are redistributed here.

If citing this project, identify the software version and commit you ran. The [search notes](docs/PRIOR_ART.md) set out candidate contributions and close antecedents. The project makes no worldwide priority claim.

## Citation

Miao, Q. (2026). *Vintage Guard: Minimum Joint Updates for Top-k Model Comparisons under GDP Revisions* (Version 0.3.0) [Computer software]. [GitHub project](https://github.com/Miao-Leon-QX/AI-for-Economics/tree/main/VintageGuard).

If a release has a Zenodo DOI, cite the specific version used. See [CITATION.cff](CITATION.cff) for the creator metadata and [numbered references](docs/REFERENCES.txt) for the literature and data sources.

## AI assistance

OpenAI Codex assisted with mathematical derivations, formalization, programming, analysis and drafting. See [validation](docs/VALIDATION.md) for the distinction between verified mathematical statements and computational checks.
