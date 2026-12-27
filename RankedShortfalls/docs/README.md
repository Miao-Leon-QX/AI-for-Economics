# Scope, related work and replication

The [six-page note](RankedShortfalls.pdf) gives the question, proofs and examples. The [Lean file](../formal/RankedShortfalls.lean) is the authoritative statement of the formal results. In the definitions Fits and Scan, the terminal condition permits the last cut to be smaller than the prescribed upper endpoint. The unused interval can always be added to the final group. Each group is a finite weighted sample with real-valued nonnegative weights summing to one. Noninteger weights are essential for sharp attainment in general.

## Relationship to earlier results

The following comparisons delimit the contribution of this edition.

1. [Roos, Brekelmans, van Eekelen, den Hertog and van Leeuwaarden (2022)](https://doi.org/10.1016/j.ejor.2021.12.010) study distribution-free tail bounds with support and dispersion information. The one-cell bound used here is an elementary bounded-support moment inequality. We make no priority claim for that ingredient.
2. [Shi and Zhang, arXiv 1305.4896](https://arxiv.org/abs/1305.4896) use grouped means and shared boundary information to obtain an optimal upper bound for the Gini coefficient. Their setting is close to the present problem. In this note the unknown is the entire vector of shortfall payments across ordered groups. The maximin fraction of three separate caps gives a different objective.
3. [Banks, Glinnan and Komarova, arXiv 2512.07709](https://arxiv.org/abs/2512.07709) study sharp identification with incomplete, grouped and interval-valued data. Here the interior boundaries are themselves unknown, adjacent groups share them, and their possible locations can be controlled with the quadratic error bound.
4. [Agler, Helton, McCullough and Rodman (1988)](https://doi.org/10.1016/0024-3795(88)90240-6) study sparse positive semidefinite matrices. The path structure is a special case of classical sparse matrix theory. This study derives the quadratic form directly from ordered moment constraints, handles a zero pivot, constructs a finite law and relates the energy to individual hidden cuts.

The specific results to compare in future priority searches are the constructive equivalence for paired one-sided moments, the alternating prediction inequality for each separator, and the three-interior-group fraction with the pairwise counterexample. A public search on 26 December 2026 covered grouped Lorenz bounds, inequality with incomplete data, mean absolute deviation and support bounds, joint poverty-gap bounds, tridiagonal feasibility tests, and GitHub Lean formalizations. No exact match to this combined statement was identified in the material examined. An equivalent formulation, unindexed work or a result in another vocabulary could exist. Formal verification does not establish historical priority.

## How the certificates were constructed

For a trial fraction s below one, let A, B and C denote the three individual caps. At the lower endpoint of a grid interval, assign the corresponding three moments sA, sB and sC. The forward recursion gives a separating cut and an atomic law for each group. At the upper endpoint define X and Y as the reciprocals of the two remaining middle widths on page 4 of the note. A separating vector is

$$
\left(\frac{s A X}{a-s A},\ X,\ Y,\ \frac{s C Y}{d-s C}\right).
$$

Its negative quadratic energy rules out these moments by necessity. Monotonicity rules out all larger simultaneous requirements. The independent checker recomputes every weight sum, conditional mean, shortfall, support ordering and energy in rational arithmetic.

## Optional PDF rebuild

The archived PDF is ready to read. Only the optional typesetting script requires ReportLab, Matplotlib and Pillow. From the project root run `python3 docs/make_note.py ../../RankedShortfalls_note.pdf`. It reads the archived result table. Font and rendering library versions may change the exact PDF bytes. The mathematical verification scripts have no dependency on the PDF.
