# Related work and scope of the priority claim

Search record for 1 January 2027. The objective is to identify competing explanations or existing theorems. A negative search result does not establish global priority.

## Closest comparisons

| Source | Related question | Boundary of the proposed contribution |
| --- | --- | --- |
| [Valley Clean Energy Alliance, 2022](https://valleycleanenergy.org/wp-content/uploads/Item-17-Bill-Protection-in-the-Time-of-Use-Transition-3-10-22.pdf) and [Clean Power Alliance, 2021](https://files.cleanpoweralliance.org/uploads/2021/10/10-07-21-CPA-Board-of-Directors-Agenda-Packet-4.pdf#page=64) | Customer protection during a switch to time-of-use pricing | These institutional examples motivate compensation. The cap-and-offset design studied here is a hypothetical contract. |
| [Kale, Apte and Gosavi, arXiv:2608.12688v1, 2026](https://arxiv.org/abs/2608.12688) | Stochastic tariff optimization with protection constraints, segment averages and household tail risk | Here the tariff and aggregate debits are fixed. The uncertainty concerns feasible account assignments. The output is a sharp budget and a minimum-size additive report. |
| [Wogrin, IEEE Transactions on Smart Grid, 2023](https://doi.org/10.1109/TSG.2023.3242467) and [Wogrin and Santosuosso, 2026](https://arxiv.org/abs/2612.07609) | Objective-aware time aggregation and exactness in power-system optimization | Exact grouping is an established research goal. Here the key cuts are adjacent integers indexing the number of compensated accounts. The three-group bound can fail for contiguous reports even without physical storage dynamics. |
| [Song and Luedtke, SIAM Journal on Optimization, 2015](https://doi.org/10.1137/140967337) | Adaptive partitioning, refinement and relaxations in two-stage programming | The present construction gives explicit thresholds, an instance requiring three groups and an unbounded gap under mandatory time order. |
| [Henrion and Römisch, Mathematical Programming, 2022](https://doi.org/10.1007/s10107-018-1337-6) | Problem-based scenario generation and reduction, including a newsvendor example | For a common offset, dividing by total cap mass gives a discrete newsvendor-type objective. The restriction to actual pooled rows with additive totals and the sharp partition count are central here. |
| [Differentiated Energy Services, multiple arrivals and deadlines](https://eeqiu.people.ust.hk/wp-content/uploads/2021/09/Differentiated-Energy-Services-Multiple.pdf) | Service adequacy and matrix allocation conditions | Prefix bounds and sorted filling have important precedents in majorization. They are supporting tools for this result. |

## Search protocol

Public scholarly and web indexes, arXiv literature search, institutional working papers, publisher metadata and public GitHub repository descriptions were checked. Search families included the following phrases and variants.

- Electricity bill protection, time-of-use transition, compensation cost, robust budget, bill impacts, unlinked meters, aggregate load, sharp bounds and partial identification.
- Exact time series aggregation, decision-based clustering, duration curves, majorization, integer newsvendor, scenario reduction, adaptive partitions and stop-loss risk.
- Chronological aggregation, contiguous blocks, preserving optimal value and exact grouping.
- Chinese-language searches for time-of-use pricing, compensation and aggregate-load bounds.
- Public GitHub repository metadata for bill protection electricity, electricity tariff aggregation, time series aggregation electricity and bill protection Lean.

The search did not identify a work proving the same collection of results in the specified reporting model. Some papers were screened through abstracts or indexed text. The tariff preprint was also inspected in full text. A supplementary OpenAlex query returned a rate limit and was excluded. The search did not cover every dissertation, non-indexed note, subscription database or unpublished manuscript. Equivalent results under different terminology remain possible.

## Contribution to test in peer review

For known ordered offsets, common caps by period and additive grouping of actual totals, an exact reserve report with at most three groups always exists. A balanced three-account contract requires all three. Consecutive reporting can require every period. The analytical extension gives the worst-case count for a menu of offsets. The numerical work implements the minimum consecutive segmentation when no period ties at an interior maximizing cut.

A priority challenge would be especially relevant if an earlier paper derives this sharp count for integer newsvendor objectives with a convex deterministic cost and aggregation by conditional means. General work on aggregation is closely related. The report does not present the generic majorization identity, supporting-line argument or dynamic programming method as new mathematical tools.
