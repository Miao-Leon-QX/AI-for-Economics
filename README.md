# AI for Economics

**Qixin Miao** · [ORCID](https://orcid.org/0009-0003-8664-632X) · [GitHub profile](https://github.com/Miao-Leon-QX) · [AI for Mathematics](https://github.com/Miao-Leon-QX/AI-for-Mathematics)
[![Two-study archive DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25690472.svg)](https://doi.org/10.5281/zenodo.25690472)

This repository collects research on economic measurement, forecast evaluation and tariff design. Each study combines a mathematical question with a reproducible Python analysis and a separate account of the statements proved in Lean 4.

The [Zenodo archive](https://doi.org/10.5281/zenodo.25690472) covers Vintage Guard and Ranked Shortfalls. Bill Protection is a separate working paper with a [project citation](BillProtection/CITATION.cff).

## Projects

| Project | Contribution | Research question | Materials |
| --- | --- | --- | --- |
| [Vintage Guard](VintageGuard/) | `Forecast evaluation` | Which GDP revisions must become visible together to preserve the comparison of two fixed rankings? | [Code](VintageGuard/src/) · [Lean](VintageGuard/formal/) · [Figures](VintageGuard/figures/) · [Note](VintageGuard/docs/VintageGuard.pdf) |
| [Ranked Shortfalls](RankedShortfalls/) | `Partial identification` | How large can the shortfalls of several income groups be at the same time, given only their ordered means? | [Code](RankedShortfalls/src/) · [Lean](RankedShortfalls/formal/) · [Figures](RankedShortfalls/figures/) · [Note](RankedShortfalls/docs/RankedShortfalls.pdf) |
| [Bill Protection](BillProtection/) | `Robust budgeting` | How many groups of periods preserve the sharp budget for bill protection? | [Code](BillProtection/src/) · [Lean](BillProtection/formal/) · [Figures](BillProtection/figures/) · [Note](BillProtection/docs/BillProtection.pdf) |

## Selected findings

**Vintage Guard.** A model can lead in both complete releases yet fall behind during a partial update. In the 2020 GDP-per-worker example, each batch contains at most three rows. Raising the permitted number of three-row batches from one to five reduces the minimum number of rows requiring coordination from 27 to 23. See the [five optimal schedules](VintageGuard/results/peak/worker_frontier.csv).

**Ranked Shortfalls.** Three separate upper bounds need not be attainable by a single population. For equally spaced quintile means the largest common fraction is $2-\sqrt{2}$. The median over 729 World Bank economy-year records is 55.88%. See the [distribution](RankedShortfalls/figures/joint_fraction.png) and [certificates](RankedShortfalls/results/).

**Bill Protection.** Three groups of periods always preserve the sharp reserve under common per-period caps and known account offsets. Some contracts require all three. In a fixed-load [UCI counterfactual](BillProtection/data/README.md) with a 10 kWh ceiling per interval, the shortest exact chronological report has 140 blocks. See the [numerical checks](BillProtection/results/) and [formal scope](BillProtection/formal/README.md).

## Reproducing the results

For an offline numerical check, start at the repository root with Python 3.12 and run the following commands. The first check restores archived tables locally. These checks use the bundled tables. Regenerating them from raw data is a separate step.

```sh
python3 VintageGuard/src/reproduce.py --check
python3 RankedShortfalls/src/study.py
python3 RankedShortfalls/src/verify_certificates.py
python3 -B BillProtection/src/study.py
python3 -B BillProtection/src/audit.py
python3 -B BillProtection/src/calendar_dp.py
python3 -B BillProtection/src/verify.py
```

| Study | Lean environment | Formal record | Empirical sources |
| --- | --- | --- | --- |
| Vintage Guard | 4.19.0 with Std | [88 declarations](VintageGuard/formal/lean.txt) | [World Bank and UN](VintageGuard/docs/DATA.md) |
| Ranked Shortfalls | 4.33.1 with Mathlib v4.33.1 | [44 theorem audits](RankedShortfalls/formal/lean.txt) | [World Bank and Engel](RankedShortfalls/data/README.md) |
| Bill Protection | 4.19.0 with Std | [45 theorem audits](BillProtection/formal/lean.txt) | [UCI electricity loads](BillProtection/data/README.md) |

Run formal checks from the individual study directories using their own toolchains. The formal results concern the stated assumptions and encoded certificates. Data processing and empirical interpretations require separate checks.

## Citation and reuse

Cite the study and version used. Each project has its own citation file and data documentation. [Vintage Guard](VintageGuard/LICENSE) includes an MIT license for its original software and documentation. Check the individual projects and data sources for applicable terms. OpenAI Codex assisted with the derivations, code, formalization and documentation.
