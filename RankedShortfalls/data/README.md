# Data sources and transformations

## World Bank

[World Bank, Poverty and Inequality Platform](https://pip.worldbank.org/), distributed through World Development Indicators, source 2. Downloaded on 26 December 2026. The responses identify 16 December 2026 as the update date. Attribution and license for the five indicators are [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The transformation, analysis and interpretation are by the author. No endorsement by the World Bank is implied.

| Group | Indicator |
|---|---|
| Lowest fifth | [SI.DST.FRST.20](https://data.worldbank.org/indicator/SI.DST.FRST.20) |
| Second fifth | [SI.DST.02ND.20](https://data.worldbank.org/indicator/SI.DST.02ND.20) |
| Third fifth | [SI.DST.03RD.20](https://data.worldbank.org/indicator/SI.DST.03RD.20) |
| Fourth fifth | [SI.DST.04TH.20](https://data.worldbank.org/indicator/SI.DST.04TH.20) |
| Highest fifth | [SI.DST.05TH.20](https://data.worldbank.org/indicator/SI.DST.05TH.20) |

The [source manifest](sources.json) records API URLs, response hashes and pagination. The CSV retains the reported percentages for 2015–2024. World Bank aggregates are excluded using the country metadata field region.value. Records are keyed by economy code and year. Missing observations are omitted without imputation. Every nonempty eligible key had all five shares and strictly increasing quintile means. Each report may concern income or consumption. Survey definitions, year availability and comparability vary. The summary pools records with equal weight. It estimates a property of grouped information.

The five shares can sum to a value slightly different from 100. Each share is multiplied by five and divided by their sum to obtain the quintile mean relative to the full mean. Scaling all means by the same positive factor leaves the fraction unchanged. Exact decimal inputs are treated as rational numbers. The reported summary uses the lower endpoints of the certified intervals.

Under a sensitivity assumption of independent display errors bounded by 0.05 percentage point, each successive gap may move by at most 0.10. For positive gaps the ratio x/(x+y) increases with x and decreases with y. The code encloses each ratio separately, bounds the two nonnegative products in the coupling, then uses monotonicity of the threshold. This conservative enclosure ignores dependence between the gaps. It is a rounding exercise, with no statistical confidence interpretation.

From the project root, `python3 src/build_snapshot.py --out ../../new-wdi` queries the live API. A future response may have different coverage, values and hashes. The supplied snapshot is sufficient for offline reproduction.

## Engel household data

[Engel (1857) data description](https://www.statsmodels.org/stable/datasets/generated/engel.html) · [CSV at statsmodels v0.14.6](https://raw.githubusercontent.com/statsmodels/statsmodels/v0.14.6/statsmodels/datasets/engel/engel.csv) · [Public-domain notice](https://github.com/statsmodels/statsmodels/blob/v0.14.6/statsmodels/datasets/engel/data.py).

The original CSV has SHA-256 `796c3da0406291dd324c51901b51386be12b5f52e330afaf69584f57c06ad45c`. The script sorts the 235 annual household incomes and forms five consecutive groups of 47. All households have equal weights. Food expenditure is unused. The data are historical and the cost comparisons are mechanical.

## Output dictionary

- [bounds.csv](../results/bounds.csv) reports two exact grid endpoints, two rounding sensitivity endpoints and the separate caps relative to mean income. Fractions are unitless.
- [certificates.jsonl](../results/certificates.jsonl) contains rational strings for all means, endpoints, support points and probabilities, a four-coordinate separating vector and its strictly negative energy. The extreme groups are concentrated at the two reported outer means.
- [summary.json](../results/summary.json) includes the record counts, threshold distribution and household comparison. For the latter, population cost is the average over all 235 sample households.
