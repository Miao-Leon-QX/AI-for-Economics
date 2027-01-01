# Three Groups Suffice for the Sharp Bill-Protection Reserve

**Qixin Miao** · [ORCID](https://orcid.org/0009-0003-8664-632X) · Working paper · v1.0.0 · 1 January 2027

[Research note](docs/BillProtection.pdf) · [Lean proof](formal/BillProtection.lean) · [Axiom log](formal/lean.txt) · [Literature and scope](docs/PRIOR_ART.md) · [Data](data/README.md)

A utility promises to compensate each account for its cumulative incremental charges above a known offset. How much must the regulator know to bound the total payout when individual accounts cannot be linked across periods?

**Three groups of periods suffice, and two can fail.** An additive report contains a debit total and a sum of per-account caps in each group. Periods can be pooled by their aggregate utilization. If only consecutive periods can be pooled, some instances require the entire time series.

## Model and result

Let $q_t$ be the total debit, $c_t$ the common cap per account in period $t$, and $a_1\le\cdots\le a_n$ the ordered, nonnegative account offsets. The only restrictions on individual debits are $0\le x_{it}\le c_t$ and $\sum_i x_{it}=q_t$. With a fixed roster, no serial constraints and feasible totals, the sharp reserve is

$$
B=\max_x \sum_i\left(\sum_t x_{it}-a_i\right)_+
=\max_{0\le k\le n}\left[\sum_t\min(q_t,kc_t)-\sum_{i=1}^k a_i\right].
$$

Define $H(k)$ as the sum of caps over periods satisfying $q_t>kc_t$. Let $j$ be the largest positive integer with $H(j)>a_j$, or zero if none exists. Pool by $q_t\le jc_t$, $jc_t<q_t\le(j+1)c_t$, and $q_t>(j+1)c_t$. Apply the same reserve formula to the pooled table. The value is unchanged. The reporting institution must know the period totals. The guarantee concerns one budget functional and confers no formal privacy protection.

## A small counterexample

For three accounts, offsets of 3 each, caps of 2 and totals of 0, 3 and 6, the sharp reserve is 1. Every two-group partition gives 2 or 3. Gross revenue neutrality before credits is compatible with positive compensation.

![Three attainable allocations that illustrate the cost of coarser reports](figures/example.png)

## Evidence from recorded loads

A counterfactual surcharge of EUR 0.10 per capped kWh is returned equally before bill protection. The underlying data record 370 accounts at 5,840 selected quarter-hour labels in 2014. See the [source and transformations](data/README.md). Amounts use unrounded ticks until final display.

| Cap per account per interval | Linked-panel credit (EUR) | Full reserve (EUR) | Three groups (EUR) | One group (EUR) | Fewest consecutive groups |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1 kWh | 4,925.23 | 5,072.82 | 5,072.82 | 5,326.70 | 28 |
| 5 kWh | 43,693.34 | 47,060.33 | 47,060.33 | 48,879.29 | 58 |
| 10 kWh | 135,045.37 | 153,695.20 | 153,695.20 | 159,103.66 | 140 |
| 25 kWh | 618,297.00 | 768,983.21 | 768,983.21 | 803,253.37 | 338 |

The linked-panel credit applies the hypothetical policy to recorded consumption. The reserve allows any allocation consistent with the disclosed totals. The gap from one group to three measures excess provision under coarser information. It does not establish a realized saving, a welfare gain or a causal response to prices.

![Reserve near the maximizing cut and the number of exact blocks](figures/panel.png)

[Summary](results/summary.csv) · [Three-group reports](results/reports.csv) · [Segmentation certificates](results/calendar.csv) · [Optimal contiguous plans](results/segments.csv)

## Reproduction

From this study directory, with Python 3.11 or later, run the following commands. No external packages or network are needed for these numerical checks.

```sh
python3 -B src/study.py
python3 -B src/audit.py
python3 -B src/calendar_dp.py
python3 -B src/verify.py
```

With Lean 4.19.0 on PATH, run the following command. There are no project package dependencies beyond Lean's Std.

```sh
lean -DwarningAsError=true formal/BillProtection.lean
```

The [formal scope](formal/README.md) separates the machine-checked theorems, analytical extension and empirical computations. The [verification record](results/verification.txt) contains the numerical checks. The optional figure builder uses Matplotlib 3.10.8. Run `python3 src/plot.py` to regenerate both figures. To typeset the note, run pdfLaTeX twice inside `docs/` with a standard TeX Live distribution. [Source](docs/BillProtection.tex).

## Research status

This study proposes a reporting theorem for capped debits and known offsets. Related work on exact aggregation, consumer protection and scenario reduction predates this project. The joint menu extension has an analytical proof and finite tests. No claim of exhaustive priority or peer review is made. The earlier two-study Zenodo release does not archive this study.

OpenAI Codex assisted with the derivation, formalization, code, numerical tests and writing. See [citation metadata](CITATION.cff) and the [data attribution](data/README.md).
