# Sharp Joint Bounds for Income Shortfalls from Ranked Group Means

[All economics projects](../) · **Qixin Miao** · [ORCID 0009-0003-8664-632X](https://orcid.org/0009-0003-8664-632X) · Version 1.0.0 · 26 December 2026

[Technical note](docs/RankedShortfalls.pdf) · [Lean proof](formal/RankedShortfalls.lean) · [Axiom and replay log](formal/lean.txt) · [Data](data/README.md) · [Results](results/summary.json) · [Related work](docs/README.md)

[Python](src/) · [Formal proofs and log](formal/) · [Figures](figures/) · [Tables](results/) · [Numerical logs](evidence/)

## What can one population support?

Suppose a statistical agency publishes only the mean income of each fifth of a population. A transfer to a common floor pays each person the difference between that floor and their income whenever the difference is positive. Replacing individual incomes by group means understates this cost. At the mean of a group with population share $w$, the omitted cost per head of the full population equals $w$ times half the within-group mean absolute deviation about that mean.

One population must explain all the omissions. With group means 0, 1, 2, 3 and 4, the individual upper limit for each interior conditional shortfall is 0.50. Every pair of the three groups can achieve 0.30 simultaneously. The three cannot all do so. The exact maximal simultaneous fraction is $2-\sqrt{2}$, approximately 58.58%.

## Results

1. For any finite chain of ordered groups, a tridiagonal quadratic inequality is necessary and sufficient for joint feasibility of two one-sided moments about each benchmark. A linear number of elimination steps either rejects the targets or supplies compatible separating cuts. A finite distribution with at most three atoms per group suffices. Benchmarks must lie within their respective intervals. The proof handles ties and zero pivots.
2. In the mean-centered case, a quantitative inequality controls the error of reconstructing any hidden separator from a test vector. At zero quadratic energy each nonzero coordinate identifies its corresponding cut.
3. For five strictly increasing group means let $a,b,c,d$ be their successive differences. Write $H(a,b)=ab/(a+b)$. The largest fraction of the separate caps $H(a,b), H(b,c), H(c,d)$ attainable at once is

$$
\lambda_* = \left(1 + \sqrt{\frac{ac}{(a+b)(b+c)}+\frac{bd}{(b+c)(c+d)}}\right)^{-1}.
$$

The same threshold holds for lower requirements. It lies strictly between one half and one. The benchmark floors are separate policy scenarios applied to the same underlying distribution. A fraction of the individual maxima is distinct from a proportion of the total budget.

## Verification

**Numerical checks.** Run the following from this directory with Python 3.10 or later, without the optimization flag. Both scripts use the standard library and the bundled snapshots. No Internet connection is needed.

```sh
python3 src/study.py
python3 src/verify_certificates.py
```

The first command regenerates three result files in memory and compares their bytes with the archived copies. To write a fresh directory use `python3 src/study.py --out ../../new-results`. The independent verifier reads the raw shares, the reported bounds and the certificates. It checks the actual finite distributions and a separating vector, without evaluating the analytic formula or calling the solver.

**Formal check.** On Linux or macOS install [elan](https://lean-lang.org/install/), Git and Python. Use a prepared Mathlib checkout or run the following from this directory. The initial download and cache require Internet access and several gigabytes of space. A POSIX environment with `which` is assumed.

```sh
elan toolchain install leanprover/lean4:v4.33.1
git clone --branch v4.33.1 --depth 1 https://github.com/leanprover-community/mathlib4.git ../../mathlib4-v4.33.1
(cd ../../mathlib4-v4.33.1 && lake exe cache get Mathlib.Tactic.NormNum Mathlib.Analysis.Real.Sqrt Mathlib.Data.Fin.VecNotation Mathlib.Data.Real.Basic Mathlib.Algebra.Order.BigOperators.Group.Finset Mathlib.Algebra.BigOperators.Fin Mathlib.Tactic.Linarith Mathlib.Tactic.FieldSimp Mathlib.Tactic.Positivity Mathlib.Tactic.Ring Mathlib.Tactic.FinCases)
python3 src/verify_lean.py --mathlib ../../mathlib4-v4.33.1 --replay
```

The checker verifies the version and Mathlib commit `0df444a360eaa60ab8c11dca51a86af692955474`. It compiles the unmodified source with warnings treated as errors, queries 44 named theorems and optionally replays the compiled module with leanchecker from its imports. The axiom audit reported only `propext`, `Classical.choice` and `Quot.sound`. The project layout was rechecked with a fresh compilation, axiom audit and kernel replay using the pinned revision. The formal source and the audit output match the standalone edition. The project layout was rechecked with a fresh compilation, axiom audit and kernel replay using the pinned revision. The formal source and the audit output match the standalone edition. The local Lean check covers the mathematics. The Python implementation, reported data and interpretation are audited separately.

| Formal result | Lean declarations in RankedShortfalls |
|---|---|
| One-cell feasibility and realization | `bounds`, `realize`, `one_cell_test` |
| Arbitrary chain | `joint_iff`, `scan_iff`, `scan_fits` |
| Reconstruction error | `defect_identity`, `cut_stability` |
| Closed form, sharpness and lower requirements | `three_threshold`, `attained`, `simultaneous_iff`, `fraction_range` |
| Failure of pairwise checks | `pairs_do_not_suffice` |
| Aggregation error | `mean_balance`, `collapse_gap`, `budget_gap` |

## Open data

World Bank quintile shares yielded 729 complete economy-year observations from 151 economies over 2015–2024. The equal-record median of the computed fractions was 55.88%. For each record the archived lower and upper endpoints differ by exactly $10^{-12}$. The upper endpoint is infeasible. The pointwise range and rounding sensitivity are reported in the [numerical log](evidence/numerical.txt).

![Empirical distribution of joint fractions, with a median of 55.88 percent](figures/joint_fraction.png)

The histogram uses the lower endpoints in [the archived table](results/bounds.csv). Its optional rebuild, `python3 src/plot.py`, uses Matplotlib and NumPy. The observations are equally weighted across records. They do not estimate a population-weighted global quantity.

A second exercise uses the incomes of 235 households in the Engel data. At the mean of the third group the exact payment averaged 118.7023 Belgian francs per household. Grouped data alone yielded 114.8437. The difference of 3.8586 equals one fifth of that group's unrounded shortfall. This sample verifies the accounting identity on observed records. The extremal model allows arbitrary probability weights and has no fixed household count.

## Scope and attribution

This is an independent mathematical economics study. It is separate from the OEIS and Open Math Agents entries. Use [CITATION.cff](CITATION.cff) to cite the software. The [documentation](docs/README.md) identifies prior results and the scope of the comparison. External data retain the conditions given in the [source notes](data/README.md). OpenAI Codex assisted with derivation, formalization, implementation, verification and exposition.
