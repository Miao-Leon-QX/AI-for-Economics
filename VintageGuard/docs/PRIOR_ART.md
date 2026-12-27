# Related work and priority limits

**Search date: 26 December 2026.** Targeted public-web and arXiv literature searches used English terms covering economic vintages, machine learning evaluation, interval covering and database consistency, including site-restricted searches for GitHub, Zenodo and RePEc. Search indexes can lag, and terminology differs across fields. This was not a systematic review or a legal novelty opinion.

## Claim-by-claim comparison

| Closest source | Already present | Delimitation of this contribution |
|---|---|---|
| [Croushore and Stark, 2001](https://doi.org/10.1016/S0304-4076(01)00072-0), [Stark and Croushore, 2001](https://www.philadelphiafed.org/the-economy/macroeconomics/forecasting-with-a-real-time-data-set-for-macroeconomists) | Real-time vintages, evaluation sensitivity to revisions | We address arbitrary partial refresh of a fixed pair of top-k lists under two specified releases. |
| [Golinelli and Parigi, 2008](https://doi.org/10.1016/j.ijforecast.2008.05.001), [Bayesian VAR comparisons](https://doi.org/10.1002/for.3055) | Alternative GDP vintages and predictive rankings | A ranking change after revision is already known. The object here is a minimum visibility constraint on updated outcome rows. |
| [Kuang, 2026, v3](https://arxiv.org/abs/2607.05882v3) | Uncertainty after a first release, bounds for directional probabilities and predictive intervals | We optimize a finite, deterministic set of observed row updates. No distribution for future revisions is estimated. Earlier indexed versions use a different title. |
| [Northcutt, Athalye and Mueller, 2021](https://arxiv.org/abs/2103.14749) | Changes in evaluation labels can change ML rankings | Neither archived estimate is presumed to be a labelling error. |
| [Alzhrani, 2026](https://doi.org/10.3390/a19080676) | Minimum number of case removals needed to undermine a decision under additive metrics | Deletion and coordinated refresh have different decision variables and objectives. Here all rows remain in the sample, under a single schedule constraint shared across capacities. |
| [Bailis et al.](https://arxiv.org/abs/1402.2237) | Coordination to preserve database invariants | We specialize to a finite, known update and minimize coordinated rows for hit differences under arbitrary batch order. This is not a general transaction algorithm. |
| [Li et al., 2026](https://doi.org/10.1016/j.tcs.2026.115958) and [LeetCode 3362](https://leetcode.com/problems/zero-array-transformation-iii/) | Interval demands, partial multicover and an equivalent single-colour full-cover exercise with a farthest-right greedy rule | We claim no invention of greedy interval covering. The proposed reduction obtains two such problems from arbitrary-order joint refresh for binary top-k evaluation. |
| [Robertson and Tallman, 1998](https://ideas.repec.org/a/fip/fedaer/y1998iq4p4-20nv.83no.4.html) | Choice of scoring vintage affects forecast performance | This work takes both endpoints as given and constrains the transition. |
| [Tan and Clarke, MED](https://arxiv.org/abs/1408.3587), [software](https://github.com/claclark/MED) | Extremal effectiveness differences for rankings, including precision at k with partially known relevance | When unchanged binary labels are fixed, changed labels are free and the sign is specified, the single-k floor divided by k is a directional special case of this optimization. MED usually maximizes an absolute difference. We do not claim the single-k worst case as a new general discovery. |
| [Carterette, Allan and Sitaraman, 2006](https://doi.org/10.1145/1148170.1148219), [Voorhees, 2000](https://www.nist.gov/publications/variations-relevance-judgments-and-measurement-retrieval-effectiveness) | Selecting judgements and testing ranking reliability under variations of judgements | We have both releases and optimize joint visibility for all agreed capacities. We do not choose which unknown judgements to acquire. |
| [Consistent migration of unsplittable flows](https://ktfoerster.github.io/paper/2017-exptime.pdf) | Safe intermediate states under changes of configuration and resource constraints | The admissible ordering and resources differ. The theorem here uses complete freedom of batch order, ranks, unit hit weights and two observed label vectors. |

## Narrow contribution worth evaluating

For fixed top-k rankings, a binary outcome revision gives a signed rank interval. Preserving all endpoint-agreed strict comparisons under arbitrary batch order with minimum coordinated-row cost reduces exactly to two ordinary interval multicovers. A separate rowwise identity certifies adverse returning labels when a complete intermediate release lies below the endpoint-mixture floor. For forced pairs, a common visibility ID is necessary and sufficient. We realize an arbitrarily large component with just two permutations even when any one capacity needs at most two jointly visible rows. This lower-bound example concerns loss of strict leadership through ties. The graph argument alone is elementary. The proposed contribution is the particular simultaneous optimization, the permutation construction and the matched GDP application.

The extended application uses ten WDI vintages for training, eight UN annual scoring snapshots and a separate six-year target-year SDG design. These archival choices, finite calculations and formal proof artifacts can be replicated irrespective of an eventual priority determination.

No exact match to the above formulation was identified among the retrieved sources. The basic margin identity is elementary. Novelty could narrow further if a related result appears under alternative terminology in operations research, transaction scheduling, robust evaluation or benchmark governance. The pairing of familiar methods alone does not demonstrate scientific priority.

## Representative search phrases

- GDP revisions forecast evaluation model ranking robustness vintages real-time data
- intermediate vintages GDP model rankings revisions sign reversals
- fixed prediction model comparison minimum label flips reverse ranking
- minimum cardinality interval multicover points demands farthest right greedy
- asynchronous updates minimum atomic groups invariant preservation database coordination
- top-k GDP revisions mixed vintage ranking multicover SDG model comparison
- site:zenodo.org GDP vintages forecast ranking top-k reversal
- site:github.com GDP vintages SDG revision rankings
- site:ideas.repec.org rankings vintages forecast accuracy GDP
- arXiv full text on revision risk and test-label ranking robustness

A subsequent review should track forward and backward citations, non-English work and the terms “consistent cuts”, “atomic visibility”, “robust top-k evaluation”, “minimum intervention”, “release triangles” and “signed interval covering”. If a matching reduction is located, frame the release around its formalization, replication data and empirical comparison.

## Additional search and a decision rule

The second pass on 26 December 2026 used English and Chinese web searches, arXiv full-text search, direct source inspection, and public indexed pages on GitHub, Zenodo and RePEc. Direct OpenAlex API searches returned HTTP 429 and supplied no evidence. No private, unindexed or paywalled database was searched exhaustively. Some pages have later manuscript versions or unstable indexing. The terms below are a reproducible guide, not a count of all studies.

| Search family | Representative terms |
|---|---|
| Retrieval metrics | “maximized effectiveness difference” precision partial relevance, “minimal test collections” rankings, precision@k incomplete judgments |
| Consistency | “atomic visibility” top-k, invariant confluence, coordinated updates arbitrary order, simultaneous unsplittable flow migration |
| Covers and lower bounds | “interval multicover” rankings, top-k minimum joint update, atomic batch peak size, overlapping simultaneous updates |
| Economic application | GDP revisions vintage forecast evaluation, site:ideas.repec.org model ranking vintage, site:github.com and site:zenodo.org “GDP revisions” “top-k” |
| Chinese terminology | GDP 数据修订 预测模型 排名反转, 批次更新 经济历史版本 多重区间覆盖 |

Closest overlap is strongest for the one-capacity objective, the greedy primitive and the general study of changing labels. The narrower question is whether a prior result already solves the same arbitrary-batch-order problem over all shared strict prefixes, including the two-colour reduction or the permutation family. A paper with equivalent assumptions and objective would rule out priority for the overlapping theorem even if it never mentioned GDP or Lean. Treat publication as an exploratory methods/software contribution while that question remains open.

## Prospective falsification

Freeze the published model specification, eligible-area screen and 2024-origin cutoff rule before scoring a new annual archive transition. Run the 2024 target using inputs available in 2023 through 2021, a 2026 first scoring snapshot and a later annual snapshot. Record all eligible capacities before inspecting the new labels. Compare the two measures using both raw and common-margin denominators. The 2020–2023 contrast need not replicate. No prospective test is included in this version.

## Extension review on 27 December 2026

A second public search covered papers, arXiv full-text retrieval and site-restricted web queries for GitHub, Zenodo and RePEc. The search included terms for GDP vintages, top-k rank comparison under label changes, atomic updates and peak batch size, consistent network migration, edge-disjoint cycle partitions, shortest cycles through a given edge, and bounded-length Eulerian decomposition. Many matches were adjacent or unrelated. Index coverage, unpublished work, equivalent formulations in other fields and incomplete terminology limit the inference. This is a targeted review, with no claim of worldwide priority.

| Earlier contribution | How the new question differs |
|---|---|
| [Tan and Clarke](https://arxiv.org/abs/1408.3587) vary relevance to find extreme differences between rankings. | The new objective allocates every changed outcome to a batch shared across all eligible prefixes. The partition must protect all visible subsets simultaneously. |
| [Karger and Demaine](https://courses.csail.mit.edu/6.854/18/Scribe/s6-maxflow/s6-maxflow.html) give standard flow decomposition. [Cerny et al.](https://arxiv.org/abs/1607.05159) optimize consistent network update order. | Both flow decomposition and the broad consistency question have antecedents. Here any order is permitted. The cost is the maximum number of revision rows in a batch. |
| [Parter and Yogev](https://doi.org/10.4230/LIPIcs.ICALP.2019.89) partition edges into short cycles with exceptions. [Knierim et al.](https://arxiv.org/abs/1911.07778) study directed cycles and bounds on the number of cycles. | Our reduction must cover all labelled arcs, using bounded auxiliary capacities. The proposed separation is realized with full top-k rankings, binary outcomes and positive agreed endpoint leads. The underlying cycle idea alone is not a priority claim. |
| [Sadeeq et al.](https://doi.org/10.3390/info17121295) study the effects of revised official statistics on historical ML evaluation. | Our comparison freezes two lists and changes only the evaluation labels between two specified releases. Holding the input vintage fixed does not remove the intermediate-state problem. |

**Narrow claim to evaluate.** The strongest candidate contribution is the simultaneous realization of an unbounded peak, a pointwise minimum of two even within peak-optimal plans, separation of each specified pair within peak-optimal plans, and an exact collapse to two under the tie rule on those same complete rankings. The strict case differs from the earlier star in this project, where compulsory pair equalities directly impose the large group. A second contribution is a count-based certificate and an attained five-point cost curve for one published-data example. The search did not identify a work establishing that particular combination. The exact cost curve applies to this example only. The new examples and cuts were selected after examining the results.
