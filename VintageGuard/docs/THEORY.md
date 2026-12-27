# Mathematical specification and formalization

Let the finite set of rows be I. Two total orders on I are fixed. Rank 1 denotes highest priority. At each requested capacity k, put $w_i(k)=1[r_{Ai}≤k]-1[r_{Bi}≤k]$. Binary event labels before and after an update are $y_i,z_i$. We compare total hits. At the same k, ordering by precision gives the same result. This assumption matters for the proof.

For each capacity with the same strict endpoint winner choose $s_k$ equal to +1 for A or −1 for B. Everything below is oriented by $s_k$ unless stated otherwise. The endpoint leads are $m_0,m_1>0$. Each revision contributes $s_kw_i(k)(z_i-y_i)$. Let p and n count positive and negative contributions and H = p+n. The worst intermediate margin over all subsets is $L=m_0-n=(m_0+m_1-H)/2$. The adverse subset attains it. $L=0$ permits a tie. $L<0$ permits a strict reversal. At a given capacity every integer between L and $m_0+p$ is attainable. Different capacities may have different worst subsets.

## Uniform random order

The zero-delta rows can be ignored under a uniformly random permutation of updates. From positive margin m with p favourable and n adverse changes remaining, the chance of ever reaching zero is the weighted sum of the probabilities at (m+1,p−1,n) and (m−1,p,n−1), with weights p/(p+n) and n/(p+n). Zero has probability one, and m greater than n has probability zero. Shift the initial margin up by one to count strict reversal. For m > 0 and m+p−n > 0, reflecting paths up to their first hit gives C(p+n,n−m) / C(p+n,n), zero when n < m. The numerator counts paths from −m to the same endpoint, in bijection with paths that hit zero. If either endpoint is nonpositive the touch probability is one. The implementation uses this closed form and exact fractions before writing decimals. This optional order law is hypothetical and uncalibrated.

## Minimum coordinated rows

Rows belong to disjoint batches. Readers see a batch either entirely old or entirely new. Every batch order is allowed. The objective counts rows in batches of size at least two. For fixed k and batch deltas $b_j$, the minimum margin is $m_0+Σ_j min(0,b_j)$. Merging non-singleton batches restricts the possible intermediate states and preserves the objective. Thus a minimum exists with at most one non-singleton batch G. A different partition may have the same optimum. This objective does not minimize latency, the number of batches or maximum batch size.

If the bundle contributes pG favourable rows and nG adverse rows, the two possible states of G yield the lower envelope $L+min(pG,nG)$. Strict protection is equivalent to covering at least $d(k)=max(0,1-L)$ rows of **each** sign. Since $m_0,m_1≥1$, d never exceeds min(p,n). A free row with zero effect can always remain independent.

Before orientation, a changed row contributes a constant sign on the interval from its earlier rank through one less than its later rank and zero elsewhere. The signs exchange when the local winner changes, which preserves the two equal demands. Set d = 0 on ineligible and unrequested capacities. Thus solve a separate interval cover with unit costs and arbitrary integer demands for each original sign.

For one sign, sweep the first positive residual demand. Pick the available interval covering it with largest right endpoint and subtract one from positive demand on that span. Repeat. Take an optimal cover of the residual instance. If it lacks the greedy choice, replace any covering interval of the first unsatisfied capacity. Earlier demands are already zero. Every later point covered by the removed interval is covered by the replacement. Removing the chosen interval from the residual problem proves the claim by induction. Ties are broken by area ID. The simple implementation scans active intervals for transparency. A heap sweep can avoid repeated scans for very large panels.

## Several pairs

For each pair and eligible capacity the same two constraints hold. A shared update plan is a binary multicover of all these rows of constraints, with one binary variable per changed area. The pairwise choices may overlap and their union need not be minimal. The exact solver in `src/guard.py` selects a positive demand d on a candidate set S, branches over every d-element subset of S, deletes those identifiers and decreases residual demands. Any feasible answer contains at least one branch. Memoization reuses identical residual problems. Worst-case search is exponential. `src/verify.py` independently reconstructs two families of linear inequalities, one at each state of G, and verifies sizes using SciPy/HiGHS. Both approaches count interchangeable solutions by size. No uniqueness is asserted.

## Returning labels

For a historical interior observation y′ set $a_i=s_k w_i y'_i$ and $b_i=min(s_k w_i y_i,s_k w_i z_i)$. A negative difference $a_i-b_i$ occurs only on a changed middle label between equal endpoints. Count those adverse returns as R and sum positive differences as S. Then $M=L+S-R$ and $R≥max(0,L-M)$. A below-floor observation certifies the presence of adverse returning labels even without observing all rows. Failure to cross the floor does not exclude such labels. For arbitrary binary interiors the shortfall can be tight, as the Montserrat case shows.

## Forced batches and the largest number of rows visible together

Here a row is in exactly one batch. A batch can be a singleton. Visibility of distinct batches is unconstrained, including any subset as a prefix of some order. The peak counts only non-singleton batches and is zero for all-singleton updates. This section asks a second question after minimizing total coordinated rows.

At a capacity with oriented endpoints m₀ = m₁ = 1 and exactly one favourable row x and one adverse row y, the intermediate lead is 1 + u(x) − u(y). The indicator u records visibility of each row's batch. If the batches differ, make y visible and keep x old. The result ties. If they coincide, contributions cancel in every state. Connect x and y for every such capacity across any requested comparisons. Equality of batch IDs is transitive along every undirected path. Each component therefore fits inside one batch in every safe partition.

If every cell that can tie or reverse is of this form, putting each nontrivial component in its own batch and leaving isolated rows independent is sufficient. It minimizes both coordinated rows and peak size. In general this graph supplies only lower bounds, since additional cells can force more coordination. The solution of the two-cover reduction minimizes total cost. Its single merged batch need not attain the optimal peak.

### An unbounded gap already occurs for two permutations

Take n ≥ 2 changing rows x₁,…,xₙ, all moving from 0 to 1, and fixed labels H = 1 and Z = 0. The orders are A = (H,x₁,…,xₙ,Z) and B = (Z,x₂,…,xₙ,x₁,H). At k = 1 and n+1, the lead is always one. The full lists tie. For 2 ≤ k ≤ n, cancellation yields 1 + u(x₁) − u(xₖ). At both complete releases the lead is one. Every such k separately needs exactly two jointly visible rows. Together they force all n changing rows into one batch. That batch suffices. The ratio n/2 is unbounded. This construction protects strict wins against ties. It does not require that a strict reversal be possible.

For 2018 forecasts on the 2020 and 2021 UN per-capita labels, forest versus logit, the constraints at k = 127 and 158 link LSO–NRU and NRU–TLS. The group of three is necessary and sufficient. A check over all forecast pairs finds 11 of 120 with peak_bound > max_single_k_cost. The numerator is a sufficient detection count for this gap, not an exact count of all failures of local sizing.

## Lean 4 coverage

Run `lean -DwarningAsError=true formal/VintageGuard.lean` from the VintageGuard project directory. No external math library is needed. The checked output in `formal/lean.txt` reports standard Lean logical axioms only.

| Lean declarations | What is proved |
|---|---|
| `rank_interval` | The pointwise contribution equals a signed rank-interval term. |
| `lower`, `attained`, `sharp` | The worst sum over independently included batch deltas is attained and equivalent to a universal safety condition. |
| `coarsen` | Merging designated batches preserves that safety condition. |
| `bundle_iff`, `simultaneous`, `enough`, `swap_colours` | Given the free-row adverse-depth identity, strict safety reduces to two coverage inequalities. Feasible strict endpoints supply enough depth. |
| `run_covers`, `greedy_optimal`, `two_covers_minimum` | A completed legal greedy trace is feasible and no longer than any competing cover. Two such sizes add to a minimum for the two pools. |
| `accounting`, `hidden_lower_bound` | Rowwise accounting and the aggregate shortfall bound for binary labels with weights in {−1,0,1}. |
| `conflict_test`, `required_depth` | Given endpoint balance, exact algebraic classification and depth. |
| `first_need`, `choose_max`, `exists_trace` | A finite distinct pool with enough depth admits a terminating greedy trace. |
| `depth_mono`, `free_low`, `protected_iff`, `minimum_safe` | Explicit free unit deltas connect safety to both oriented covers. Strict endpoints imply existence of a minimum safe two-pool selection. |
| `edge_iff`, `component_iff` | Equal batch IDs are equivalent to safety for unit-edge constraints, and equality extends along paths. |
| `telescope`, `single_prefix`, `star_forced`, `two_suffice` | Prefix cancellation, exact pair equality, simultaneous equality for every n, and a batching that links just the two required rows at a single prefix. |

Run `python3 src/check_lean.py` to enforce the pinned toolchain and inspect all 88 reports including the 35 declarations listed by topic above. The script rejects unapproved dependencies. The standard dependencies present across the files are propext, Quot.sound and Classical.choice.

The two-pool theorem takes oriented margins and two distinct-within-pool lists of row IDs. Use disjoint pools when interpreting the sum of their lengths as the physical number of rows. Out-of-scope capacities can be given an artificial margin one above total adverse depth so they impose zero demand. All k are natural numbers. The proof of the star result models the displayed prefix sums directly. The mapping of full economic records to those representations, the count of distinct rows from equalities, and the interpretation of a coarsened partition as an equal-cost merged plan are mathematical steps documented here. Lean has no access to Python executions or GDP files. Dashboard search, probabilistic order calculations, empirical generalisation and priority remain outside the formal proof.

## Exact peak optimization in v0.3.0

The [new analysis](PEAK.md) studies arbitrary batches, including constraints that force no fixed pairs. It covers the cyclic construction, the two margin rules, the graph algorithm and two cancellation certificates. It also records the scopes of the additional 50 declarations in Peak.lean and three in Worker.lean.
