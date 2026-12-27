# How large must one simultaneous update be?

## Definitions

Use the fixed binary rankings from [THEORY.md](THEORY.md). At each requested k the two complete releases must agree on a strict winner for the cut to be eligible. A cut is the boundary just after rank k. Different cuts can have different winners. A safe partition covers the changed rows exactly once. Every subset of its batches may be visible. The oriented margin must stay at least r at every eligible cut. Use r = 1 for a strict lead and r = 0 to permit temporary ties. The same cuts are used under both rules.

Write P for the minimum, over safe partitions, of their largest batch size. Count singletons. Use P = 0 for an empty change set. Let l(x) be the smallest batch containing row x in any safe partition, with no restriction on the rest of that partition. Put L* = max l(x). Call two rows inseparable if they are in the same batch in every safe partition. The largest equivalence class has size F. Then F ≤ L* ≤ P. The easily detected forced edges from the earlier study can miss some inseparable pairs. The earlier peak_bound in results/extended/pairs.csv counts only nontrivial components of that particular edge graph, with zero if none. The new largest_forced includes singleton classes.

A capacity is a screening list length, a batch is a set of outcome rows that must appear simultaneously, and a case here fixes one pair of models. Different cases need not admit their respective plans simultaneously. The older total-cost optimum C counts all rows in non-singleton groups. A plan minimizing P need not minimize C.

## Theorem 6. Arbitrarily large peak with separable pairs

For each n ≥ 3 there exist two ranked lists with 3n changing labels such that, under strict protection, F = 1, L* = 2 and P = n. Moreover, for each row there is a peak-optimal partition putting it in a pair. For each distinct pair of rows there is a peak-optimal partition separating them. The witnessing partitions may depend on the row or pair.

Take n cyclic indices numbered from zero. Introduce F_j, G_j and R_j which change from 0 to 1. Take h stable hits H, h stable misses Z and, per index, a stable hit U_j and miss V_j. Every named row is distinct. A starts with all H, B starts with all Z. In increasing j order, put i = (j+1) mod n and append these blocks.

| Ranking | Position 1 | Position 2 | Position 3 | Position 4 | Position 5 |
|---|---|---|---|---|---|
| A | U_j | F_i | G_i | R_j | V_j |
| B | V_j | F_j | G_j | R_i | U_j |

A ends with Z, B ends with H. The cyclic shift permutes the indices, so both lists are permutations of the same 5n+2h rows. The initial and final stable ramps have positive margins except for the complete list. All proper prefixes have the same strict winner A at both endpoints. Only their intermediate states are at issue.

Write w(j) for the current values of F_j + G_j − R_j. The block starts at lead h + w(j) − w(0) and ends at h + w(i) − w(0). The first stable row adds one, each of the next three steps changes the lead by at most one, and the final stable row removes one. The first two inner boundaries are protected from the left, and the last two from the right. Thus safety of all block boundaries is exact.

With h = 1, strict safety and integrality require w(j) ≥ w(0) for every visible subset. Complementing that subset replaces w by 1 − w. Equality follows. Expose each batch alone. The contributions at index 0 sum to 1, so some batch contributes at least 1 at all n indices and must have at least n rows. A singleton cannot contribute equally everywhere. Conversely pair each R with either F or G at its own index, and put the n remaining rows in one batch. This is safe because all visible subsets have constant w. Either forward row can be chosen. This lets any row use a pair in an optimal solution. For rows at distinct indices place the first in its local pair. For two rows at one index choose the pairing that separates them. This proves all quantifiers. In particular, the ratio P/L* is unbounded in this family.

## Theorem 7. One extra hit and the exact thresholds

With h in {2,3}, pair F with R and leave G independent. Then w is either 0 or 1 at each index and the strict lead survives. With singletons, the state exposing only F_0, G_0, R_1 attains h − 3. No state gives a smaller boundary lead. Thus the strict peak is n at h = 1, two at h = 2 or 3, and one at h ≥ 4. At h = 1, permitting ties is equivalent to strict protection at h = 2 for the inner blocks. The outer stable ramps remain safe. Hence P drops from n to 2 on the very same lists. Increasing h changes the constructed lists. Allowing a tie changes only the rule.

For any eligible fixed pair of rankings, a specified row can stand alone under the tie rule. Put all other rows in a second batch if any remain. The four states at each cut have oriented leads x, x + d, z − d, z for positive integer x and z and an individual change d of absolute value at most 1. All are nonnegative. Thus L* = 1 when there are changes. This gives no universal upper bound of two on P. The 2022 target-year worker comparison between forest and mean5 needs three even under the tie rule.

## Exact algorithm and proof

Work in the raw A − B coordinates. At a cut with signed old and new margins x,z of the same nonzero sign define two nonnegative slack values m,p. For A leading, take m=x−r and p=z−r. For B leading, take m=−z−r and p=−x−r. In either case z−x=p−m. If d_g is the raw change of batch g, safety is equivalent to both inequalities below. The most negative and most positive subsets give necessity. The two constraints are equivalent by the total change identity.

- The sum of max(0,−d_g) is at most m.
- The sum of max(0,d_g) is at most p.

A split into S and its complement is feasible exactly when −m ≤ d_S ≤ p at all cuts. The complement also satisfies this interval since its change is p−m−d_S. Feasible splits suffice for local questions because we may merge every other batch without changing S.

**Graph.** For q eligible cuts use nodes 0 to q. The node of a rank is the number of eligible cuts strictly smaller than it. A 0-to-1 update has a labelled arc from its node in A to its node in B. Reverse the direction for a 1-to-0 update. Loops have no effect and may stand alone. Net flow to the right across each cut is the raw change. Add an adjacent forward edge of capacity m and a backward edge of capacity p at each cut.

**Equivalence.** For each safe batch, complete its labelled arcs to a circulation by sending d_g units backwards when d_g is positive, or −d_g forwards when negative. Balancing every prefix balances each node by subtraction. Feasibility ensures that all batches together respect the capacities. Follow integral flow until a node repeats and peel off a unit directed simple cycle, repeating until no flow remains [17]. Cycles without a row may be dropped. This refines the partition without increasing its peak. Conversely a covering of the labelled arcs exactly once by such cycles, respecting the shared capacities, gives safe batches by grouping row arcs on each cycle. Cancellation within a cycle can only reduce the slack used.

**Individual minima.** A shortest path from the head of a row arc back to its tail, with cost one on other row arcs and zero on adjacent edges of positive capacity, gives l(x) minus one. Take a simple shortest path. It needs at most one unit of any edge. The resulting cycle and the entire complement are a valid split. Conversely the cycle containing x in a decomposition of an optimal batch is no larger and supplies a return path. To test an inseparable partner, remove its labelled arc and test reachability again. Only rows on one witness path need checking. The missing return path is necessary and sufficient for inseparability.

**Peak search.** Starting at L*, branch on simple cycles containing a selected remaining row, limiting the count of row arcs to the proposed peak. Subtract the used slack, remove the chosen rows, and recurse. At each cut the residual difference p − m still equals the remaining raw change, so the entire remainder is a safe last batch if it fits. Every feasible cycle solution contains a cycle through the selected arc. This proves completeness by induction. Increase the limit until feasible. Worst-case cost is exponential. The recursive implementation targets modest numbers of changes. It may exhaust time, memory or Python recursion depth on large custom problems.

## The 2020 worker comparison

The A list is the random forest and B the five-year mean. The 2022 and 2023 UN releases score the 2020 outcome. At 90 eligible cuts there are 36 label changes in total. Raw signs stay in A − B coordinates even if B leads. The robust margin is oriented toward the winning model at each cut. For a batch with p positive and a negative changes, the improvement over independent visibility equals min(p,a) in either orientation. This follows from min(0,p−a) = −a + min(p,a) and the symmetric identity. At each cut a strict lead therefore needs at least max(0,1 − unbatched floor) cancellations.

| k | Signed endpoints | Raw positives | Raw negatives | Required |
|---|---|---|---|---:|
| 44 | −1, −2 | BOL GAB HND | AZE BFA JOR ZAF | 3 |
| 152 | +4, +2 | ARM BOL HND LKA | COD GMB MKD PAK SDN UGA | 3 |

There are only five distinct positive rows and the negative sets are disjoint from each other and the positive union. A pair can contribute at most one cancellation across the two cuts, using one of those five positives. Six are needed. More generally, under these disjointness conditions the sum of both gains in any nonempty batch of size s is bounded by the number of distinct positives in the batch plus max(0,s−2). See Peak.two_cut_budget. Here no collection of pairs suffices. A peak of three suffices by any of the five witnesses below. In this example F = 1, L* = 2 and P = 3. Individual witnesses allow an unrestricted complement. Their joint attainment is not asserted.

### Five-cut lower bound and exact choices

At k = 44, 91, 114, 147, 158, required gains are 3, 6, 9, 5, 2. Each is exactly the number of raw positives. Hence all 13 distinct positives must be in non-singleton groups. The negative sets at 44 and 114 have only two rows in common. They require 3 + 9 − 2 = 10 distinct coordinated negatives at minimum. No row occurs with both signs. Thus C ≥ 23 regardless of the cap.

Here is a second lower bound valid even for arbitrary batch sizes. At each of the five cuts, count min(p,a) in each batch and sum the five gains. Choose 44 and 147 as anchors. Give each positive row weight equal to the larger of its two residual occurrence counts after dropping either anchor, minus one, floored at zero. ARM, BOL, HND, LKA receive two each. NCL and SEN receive one each. Give ZAF one for being negative at both anchors. Total weight is 11.

For a batch of size s let u,v be its numbers of distinct positive and negative rows over the five cuts. Let t be its total positive weight and o the count negative at both anchors. Then u+v ≤ s. Removing either anchor bounds the remaining gain by u+t. The two anchor gains sum to at most v+o. When v ≥ 1, the smaller anchor gain is at most floor((v+o)/2) ≤ v+o−1. When v = 0 every gain is zero. In either case the batch contributes at most s−1+t+o. Summing, the number of joins J = Σ(s−1) is at least 25−11 = 14. At most 36−14 = 22 batches are possible.

With groups of at most three and exactly b triples, 2J = C + b. If T is the maximum number of triples, C ≥ max(23,28−T). T = 0 is impossible by the two-cut bound. For T = 1 through 5 the following plans attain the lower bound. For larger T the fifth plan remains optimal.

| Maximum triples | Minimum C | Triples used | Pairs | Singles | Total batches |
|---:|---:|---:|---:|---:|---:|
| 1 | 27 | 1 | 12 | 9 | 22 |
| 2 | 26 | 2 | 10 | 10 | 22 |
| 3 | 25 | 3 | 8 | 11 | 22 |
| 4 | 24 | 4 | 6 | 12 | 22 |
| 5 | 23 | 5 | 4 | 13 | 22 |

See [the plans](../results/peak/worker_frontier.csv), [all cut margins](../results/peak/worker_cuts.csv) and [incidence weights](../results/peak/worker_weights.csv). Witnesses were found by integer optimization over pairs and triples. The proof needs only the displayed bounds and the feasible plans. A separate direct replay verifies each candidate against every cut. A different optimal plan can also exist.

## What Lean proves

- [Peak.lean](../formal/Peak.lean) models arbitrary assignments of the three changing slots per index to natural-number batch IDs and all visibility functions. It proves the telescoping block and inner-prefix logic, exact peak thresholds, pointwise minimum, pair separation and the general single-row tie lemma. The stable ramps and interpretation of the displayed words as permutations are given above. Tests construct actual rank arrays.
- The same file proves orientation-independent cancellation, two-cut and weighted join inequalities, the cap-three identity and conditional cost bounds under the displayed counting assumptions. These are reusable arithmetic results. Moving from row sets to the per-batch count assumptions is a written argument.
- [Worker.lean](../formal/Worker.lean) uses kernel reduction on bit masks of 36 IDs. It checks the two- and five-cut numerical inputs and the disjointness, size, cost and coverage of five encoded witnesses, including all 90 demands. With groups of size two or three and disjoint signs, a group earns one precisely when it meets both signs. Omitted rows are independent. Each of the 450 plan-by-cut tests is a Boolean check within the proof of feasible_witnesses.
- [worker_lean.py](../src/worker_lean.py) checks exact source regeneration from the audited results. Source archives, model fitting, correct translation of ranks into signed sets, the general graph algorithm and novelty are outside the Lean statements. [VALIDATION.md](VALIDATION.md) describes their separate checks and limits.
