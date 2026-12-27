# Reproduction and proof audit for v0.3.0

The verification history below describes the standalone release candidate. For this repository, work inside `VintageGuard/`. The package manifest refers to this layout. The original numerical hashes and Lean statements are unchanged. The first replay restores supplementary tables from the local ZIP. Optional dependencies are needed only for the extended analysis. The historical tests listed below are distinct from any fresh run.

Reference setup on 26–27 December 2026 used Linux x86-64, Python 3.12.16 and Lean 4.19.0. This is an internal reproducibility check. No author affiliation, external replication or live deployment is implied.

## Run the checks

From the VintageGuard project directory, a clean copy can be checked with the following commands. The first command verifies the distributed snapshot before edits, including code and documents. Run it before personalising any files. The second command rebuilds the combinatorial results and verifies all 42 numerical and source files. The last command includes independent optimization and regenerates the charts and paper.

```bash
shasum -a 256 -c PACKAGE.sha256
python3 src/reproduce.py --check
python3 src/check_lean.py
python3 -m pip install -r requirements.txt
python3 src/reproduce.py --analysis --lean --check
```

A source-level replay uses `python3 src/reproduce.py --full --lean --check` with local caching. Set `--cache /path/to/archives` if needed. The option `--refit` uses the three verified extracts, plus the two pinned 2018 mirror CSVs, instead of the large upstream ZIPs. The hashes in `CHECKSUMS.sha256` cover 40 numerical CSVs and two manifests. Offline replay checks but does not regenerate the training, model-performance, origin and sensitivity tables. The full run regenerates those derived tables and starts with the frozen M49 crosswalk and example. The presentation files are reproducible on the reference platform but other renderers or fonts can differ.

The outer ZIP and `PACKAGE.sha256` describe a distributed snapshot. Before tagging personalized work, regenerate the package inventory from the final Git index or remove the original inventory if it has become stale. Keep the numerical checksums unchanged unless the underlying study has deliberately changed.

## What was checked

- The archive manifests pin 8 UN ZIPs, 10 WDI ZIPs and 2 small mirror files. A clean numerical build using the cached original archives reproduced every numerical and source checksum. It extracted 35,874 and 33,431 UN observations and 59,166 WDI rates. The 5,861 scored extension rows were independently rejoined to the corresponding UN flags. Filtering the 5,903 frozen rows preserves every surviving relative order. An early development version inverted these ranks on compression. The released version passed the direct ordering test.
- A separate workbook reader scans the largest worksheet and all row positions, uses openpyxl to parse selected cells, and computes worker growth via level differences. It matched all 59,166 keys within 0.00000001 percentage points after rounding. To repeat, install `openpyxl==3.1.5` after the full run and use `python3 src/recheck_workbooks.py` with the same cache. It uses a version-specific reader interface.
- The nine original unit tests include 300 seeded small instances with exhaustive search over possible subsets, permutations for order probabilities, partition visibility over three possible batch IDs for n = 2 through 5, and explicit permutations up to n = 80. Rank tests, invalid inputs and the two original worked cases are included.
- The independent verifier reconstructs hit differences and worst margins from rank matrices. It checks every selected bundle, solves the two-state integer inequalities with HiGHS when constraints are nonempty, and checks that unconstrained optima are empty. It separately reconstructs forced components from the signs and recomputes AUC from event/non-event rank pairs. Optimal solutions can be nonunique.

| Audit block | Capacity rows | Pair optima | Joint optima |
|---|---:|---:|---:|
| Original per capita, both cutoffs | 50,160 | 240 | 40 |
| Original per employed person | 22,224 | 120 | 20 |
| Both extensions | 34,974 | 192 | 32 |
| Total | 107,358 | 552 | 92 |

- `src/check_lean.py` pins 4.19.0, treats warnings as errors and audits all 88 theorem reports. Only propext, Classical.choice and Quot.sound were reported. An isolated negative control changed the strict comparison in `conflict_test` to include a tie while leaving its RHS strict. Lean failed at that altered statement. The invalid file is excluded. See [THEORY.md](THEORY.md) for assumptions and unproved interfaces.
- Chromium checked all 432 design, indicator, target, release and model combinations in the zero-threshold interface at the current slider position, plus the three worked examples and the 380-pixel layout. It did not enumerate all slider positions in the browser. Example 1 moves 8 / 9 to 8 / 7. Example 2 has differences +2, 0, −1, 0, +1. Example 3 requires LSO, NRU and TLS.
- The creator generator is tested with a temporary example identity outside the package. CFF validation targets 1.2.0. Zenodo JSON is checked locally for structure and field consistency. GitHub Actions, remote ingestion and DOI creation require the actual repository and have not been executed.

## Additional checks for the peak analysis

- All 12 tests run in the offline replay. The three new tests include 120 seeded small instances under both rules with every partition enumerated, explicit lists for n = 3 through 6 and h = 1 through 4, and the worker example. At h = 1, each prescribed choice of local pairs and each visible subset in the attaining construction is checked at all proper prefixes for those four n.
- Independent code in `src/verify_peak.py` uses a direct matrix of prefix differences, with no import of the graph solver. It verifies every plan and 5,664 local witnesses. To exclude a smaller peak it checks nonemptiness in 135 cases, failure of all-singleton visibility in 162 and infeasibility of disjoint-subset integer programs in 87. In each program the columns are candidate groups of size 2 through P−1. Rows may be used at most once and the sum of their within-group cancellations must reach each cut demand. Unused rows are singles. Columns with no gain are safely discarded. These checks cover 384 cases, including both rules.
- Local minima greater than two have 392 independent linear relaxation bounds. For 1,694 possible partners in local witnesses, a separate program either verifies a separating split by exact substitution after rounding or checks infeasibility of the continuous relaxation. Partners outside the witness are separated by that witness. Solver statuses are numerical evidence. The case-study bounds also have integer proofs.
- `src/case_study.py` recomputes the 90 margins, sign sets, two numerical certificates, all five schedules and all 450 resulting floors. `src/worker_lean.py` reconstructs the finite Lean source from those outputs and fails if any byte of the rendered text differs. The five candidate schedules are supplied inputs. They need no optimization software for the certificate replay.
- In a second negative control, replacing n ≤ k with n < k in Peak.strict_threshold caused Lean to reject the altered proof. That file is absent from the release. The three finite checks use kernel reduction. The original 35 declarations, 50 general declarations and three finite checks require only a subset of the standard dependencies above. See [the proof boundary](PEAK.md#what-lean-proves).
- Reference runs include a replay with hash-checked locally cached source archives. A replay with `--analysis --lean --check` from the final ZIP verifies the frozen-data path, including the paper and figures. The financial and economic source files were used only as public historical observations.

## Interpretation

Overlapping cases measure logically possible states. They are not independent trials. All models and designs were chosen retrospectively. Archives are evidence about historical estimates, with a fixed present-day crosswalk and some after-the-fact coverage filtering. There is no guarantee about future vintages, actual operational order, global originality or an absence of software defects. The study and software used generative AI assistance for research design, code, proof development, analysis and drafting. Authors should review the files and disclose use as appropriate.

## Portfolio check

In a separate working copy, the offline replay, the extended analysis without refitting and all 12 unit tests passed. The original 42 numerical and source hashes matched after replay. Lean 4.19.0 checked 35 declarations in VintageGuard, 50 in Peak and 3 in Worker. All three files match the original v0.3.0 proof sources byte for byte. The validation of this layout did not repeat the upstream archive download or model fitting.
