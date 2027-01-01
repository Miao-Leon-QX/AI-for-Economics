# Formal scope and proof map

Use Lean 4.19.0 with the standard library. Run `sh formal/check.sh` from the study root or invoke Lean directly as shown in the project README. The [transcript](lean.txt) contains the version and the output of all 45 explicit theorem dependency audits. A successful invocation exits with status zero. The permitted dependency set observed here is `propext`, `Classical.choice` and `Quot.sound`. No proof placeholders, locally declared axioms or native computation shortcuts occur in the source.

A row stores a period debit and a common per-account cap. Every amount is a natural number of ticks. Fees are nondecreasing functions on zero-based indices, and only the first n entries are used. Any sorted finite schedule can be extended constantly. Natural subtraction implements positive parts. The signed score S uses integers. Take records a single account's admissible debits, preserving the residual cap per remaining account. Pays repeats this operation until no accounts remain and requires that the residual debit be zero. Maximum includes existence of an attaining payment as well as the universal upper bound.

| Claim | Lean declarations |
| --- | --- |
| Upper bound from number of compensated accounts | `take_bounds`, `pays_cut` |
| Achievability by a common account order | `peel`, `attainable`, `maximum_exists`, `exact_formula` |
| Cut location and supporting lines | `cut_spec`, `bin_identities`, `lines` |
| Three-group construction, including empty bins | `bins_valid`, `bins_relax`, `compress_bound`, `three_totals` |
| Arbitrary partitions in block order | `grouped_relax`, `cross_strict`, `active_obstruction`, `refinement` |
| Exact reserve of one versus all eight binary assignments | `toy_max`, `two_fail` |
| Arbitrarily long alternating sequence | `alternating`, `adjacent`, `chronological` |
| Two neighboring scores certify any attained interior maximum | `F_concave`, `descending`, `local_global`, `neighbor_test` |
| Three given aggregate rows under the 10 kWh example | `sample_max` proves exactly 568,672,235,418 ticks for 370 accounts with offset 19,876,577,791 ticks each |

## Limits

The analytical argument also covers real-valued divisible charges. Lean checks integer ticks, including rational data under common scaling. For arbitrary groups the input to the general obstruction lemma is written in block order. The displayed maximizing formula is symmetric in the period rows.

The formalization verifies neither execution of the Python parser nor fidelity of the source panel. The panel certificate is conditional on the three encoded rows. The unrestricted menu count and the segmentation recurrence have mathematical arguments and computational checks. They are not additional universal Lean results. Lean checks the underlying single-policy, refinement, obstruction and neighbor lemmas. Novelty, economic relevance and behavioral assumptions are outside formal verification.
