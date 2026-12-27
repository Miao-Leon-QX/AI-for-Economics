"""Typeset the English research note. Text and tables describe the pinned snapshot."""

from pathlib import Path
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.utils import ImageReader
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle
import matplotlib, os
import csv
from html import escape

root = Path(__file__).resolve().parents[1]
fonts = Path(matplotlib.get_data_path()) / "fonts" / "ttf"
for key, face in [
    ("R", "DejaVuSans"),
    ("B", "DejaVuSans-Bold"),
    ("S", "DejaVuSerif"),
    ("SB", "DejaVuSerif-Bold"),
]:
    pdfmetrics.registerFont(TTFont(key, str(fonts / (face + ".ttf"))))
pdfmetrics.registerFontFamily("R", normal="R", bold="B")
pdfmetrics.registerFontFamily("S", normal="S", bold="SB")
W, H = A4
L = 46
M = W - 2 * L
navy = "#153446"
green = "#006E66"
gray = "#4B6270"
red = "#A54230"
light = "#E8F4F0"
rule = "#C9DAD8"
white = "#FFFFFF"
C = Canvas(str(root / "docs" / "VintageGuard.pdf"), pagesize=A4, invariant=1)
C.setTitle("When GDP revisions change the winner | Vintage Guard")
C.setAuthor(os.getenv("VG_AUTHOR", "Qixin Miao"))


def text(x, y, s, size=10, font="R", color=navy, right=False):
    C.setFont(font, size)
    C.setFillColor(HexColor(color))
    (C.drawRightString if right else C.drawString)(x, y, s)


def line(y):
    C.setStrokeColor(HexColor(rule))
    C.setLineWidth(0.6)
    C.line(L, y, W - L, y)


def page(n, name):
    global y
    text(L, H - 35, "VINTAGE GUARD     /     RESEARCH NOTE", 8.3, "B", green)
    text(W - L, H - 35, name.upper(), 8.3, "B", gray, True)
    line(H - 45)
    line(42)
    text(L, 27, "EXPLORATORY STUDY     •     27 DEC 2026     •     v0.3.0", 7.7, "B", gray)
    text(W - L, 27, f"{n:02}   /   13", 8, "B", green, True)
    y = H - 64


def end():
    print("Content floor", round(y, 1))
    assert y >= 44
    C.showPage()


def para(s, size=10.25, ld=15.1, font="R", color=navy, after=10):
    global y
    a = Paragraph(
        s,
        ParagraphStyle(
            "p",
            fontName=font,
            fontSize=size,
            textColor=HexColor(color),
            leading=ld,
            splitLongWords=0,
        ),
    )
    _, h = a.wrap(M, 800)
    y -= h
    a.drawOn(C, L, y)
    y -= after


def title(s):
    para(s, 23.3, 29, "SB", navy, 13)


def section(s):
    para(s, 13, 17, "B", green, 5)


def note(s):
    para(s, 9, 13, "R", gray, 11)


def eq(s):
    global y
    C.setFillColor(HexColor(light))
    C.roundRect(L, y - 32, M, 32, 3, fill=1, stroke=0)
    assert pdfmetrics.stringWidth(s, "B", 11) < M - 18, s
    text(L + 11, y - 20, s, 11, "B", green)
    y -= 43


def table(rows, widths, ht=21, fs=9):
    global y
    for i, row in enumerate(rows):
        if i == 0 or i % 2 == 0:
            C.setFillColor(HexColor(navy if i == 0 else "#F1F5F4"))
            C.rect(L, y - ht, M, ht, fill=1, stroke=0)
        x = L
        for j, (v, w) in enumerate(zip(row, widths)):
            ff = "B" if i == 0 else "R"
            assert pdfmetrics.stringWidth(v, ff, fs) < w - 5, (v, w)
            text(
                x + w - 7 if j else x + 7,
                y - ht / 2 - fs * 0.34,
                v,
                fs,
                ff,
                white if i == 0 else navy,
                j > 0,
            )
            x += w
        y -= ht
    line(y)
    y -= 10


def fig(stem, h):
    global y
    C.drawImage(
        ImageReader(str(root / "figures" / (stem + ".png"))),
        L,
        y - h,
        width=M,
        height=h,
        preserveAspectRatio=True,
    )
    y -= h + 5


def ref(s, url):
    global y
    z = y
    para(s, 9.35, 13, "R", navy, 8)
    C.linkURL(url, (L, y + 6, L + M, z), relative=0, thickness=0)


def check():
    for prefix, n, e, f in [("", 8220, 347, 41), ("worker/", 6745, 1859, 762)]:
        with (root / "results" / prefix / "summary.csv").open() as fp:
            r = next(csv.DictReader(fp))
        assert [int(r[k]) for k in ("eligible", "at_risk", "strict_reversal")] == [n, e, f]


check()
page(1, "Economic measurement")
title("When GDP revisions<br/>change the winner")
para("Minimum joint updates for top-k model comparisons", 14.2, 19, "R", green, 11)
if os.getenv("VG_AUTHOR"):
    note(escape(os.getenv("VG_AUTHOR")))
else:
    para("Qixin Miao   ·   ORCID 0009-0003-8664-632X", 9.2, 12, "B", gray, 6)
para(
    "<b>Question.</b> A risk team can review only k economies. It compares models by how many declines in real GDP per capita their lists capture. Both the old and the new database favour the same model. Can its lead disappear while individual rows are refreshed?",
    11,
    16,
    "S",
)
para(
    "<b>Result.</b> The answer depends on revisions inside the disagreement between the two lists. We derive an exact reversal criterion and find the smallest group of rows that must be updated together to protect every shared strict winner across screening capacities. A second result explains why an actual intermediate release may fall outside the range attainable by mixing endpoint labels."
)
fig("two_paths", 167)
note(
    "<b>Figure 1.</b> A positive difference favours the first model named in each panel. Panel a changes four influential rows one at a time between the 2023 and 2024 snapshots. Panel b recomputes the hit difference on five complete UN releases. Neither panel represents a live deployment."
)
section("A model can lose its lead in two different ways")
para(
    "In panel a, logistic regression scores 9 hits to the forest’s 8 at both endpoints. Updating Liberia and Timor-Leste first reduces the score to 7 against 8. Burundi and Equatorial Guinea restore the lead. With one joint update, all four rows must be included to preserve the strict lead at k = 22 under arbitrary batch order."
)
para(
    "In panel b, the forest leads the five-year mean by two hits in 2022 and one in 2026. Any mixture of those two releases can at worst produce a tie. Yet the 2024 release puts the forest one hit behind. One returning label, Montserrat, accounts for that shortfall."
)
eq("Two distinct checks     /     Safe refresh order     +     full vintage history")
note(
    "Pages 7–9 extend the forecasts to ten years. Pages 10–13 prove that an arbitrarily large batch can be necessary even when every pair is separable. Five plans give exact costs for a 2020 case. Examples were selected retrospectively."
)
end()
page(2, "Original study   /   2020–2023")
title("An archive-based forecasting exercise")
section("Eight snapshots, two economic outcomes")
para(
    "We selected the October 2019 and December 2020–2026 post-update snapshots from the UN Global SDG Indicators Database [1]. The two annual series measure real GDP growth per capita (8.1.1) and per employed person (8.2.1) [2, 3]. The second is a labour productivity measure based on ILO estimates. We use a strict negative-growth flag. Zero is a non-event. A separate per-capita analysis uses growth below 2%, an analyst-defined cutoff."
)
para(
    "The M49 screen [4] retains current area codes and excludes aggregates and some historical or special codes. The extracts have 35,874 and 33,431 usable vintage–area–year observations, respectively. These counts include repeated estimates. Some estimates are imputed or modelled. Changes in definitions, coverage, base years or precision may affect the labels."
)
table(
    [
        ["Target", "Origin", "Last input", "Scoring years", "Per capita", "Per worker"],
        ["2020", "2019", "2017", "2022–2026", "210", "186"],
        ["2021", "2020", "2018", "2023–2026", "210", "187"],
        ["2022", "2021", "2019", "2024–2026", "210", "186"],
        ["2023", "2022", "2020", "2025–2026", "210", "184"],
    ],
    [74, 62, 86, 107, 84, M - 413],
)
note(
    "Table 1. Area counts are fixed within each target and outcome. The worker panel loses one origin area in 2022 and three in 2023 through complete-case selection across scoring years. This uses later coverage information. Models never use later outcome values for fitting."
)
section("What was knowable when the ranking was formed?")
para(
    "For target t, we fit on the snapshot from t − 1. We cap both series at t − 3 to match the per-capita reporting lag. Training examples have target years s from 2007 through t − 3. Each uses the five annual rates from s − 7 to s − 3. The test year uses the analogous window. The later releases only score the fixed lists. This is a retrospective replay with archived inputs."
)
para(
    "Features include the five rates, mean, population standard deviation, extrema, last-minus-first difference, negative share and two deviations from cross-area medians. A 300-tree random forest and standardized logistic regression compete with two rules that rank by the lowest five-year mean or last available rate. We break ties by ascending ISO3 after rounding scores to ten decimals."
)
section("Unit of analysis")
para(
    "A cell fixes the target, two releases, an unordered pair of methods and k. We inspect every k from 1 through the number of areas minus one. A cell is eligible only when the same model wins strictly at both endpoints. We report excluded cases in the full tables. The main analysis uses consecutive <b>sampled annual</b> releases. Quarterly releases can lie between these observations."
)
note(
    "For each outcome, 10 target-specific consecutive annual transitions are available. The earliest scoring release in this study may differ from the first publication anywhere. The latest snapshot remains revisable."
)
end()
page(3, "Theory")
title("A minimum group for a safe refresh")
para(
    "Fix the lists and two binary outcome vectors. Let A and B denote the two models. A hit is a flagged area in a list. At each eligible k orient all differences towards its common winner. Write m₀ and m₁ for the two positive hit margins. Each changed row alters the margin by +1, −1 or 0. Let p and n count the positive and negative changes and H = p + n."
)
section("Proposition 1  ·  Exact attainable minimum")
eq("L = m₀ − n = (m₀ + m₁ − H) / 2")
para(
    "A row matters precisely when its label changes and it occurs in exactly one list. Updating every adverse row first attains L. No subset can cost more than n hits. The identity follows from m₁ = m₀ + p − n. Thus a strict reversal is possible exactly when H exceeds the sum of the endpoint margins. Equality permits a tie but no strict reversal."
)
section("Proposition 2  ·  Minimum joint update across capacities")
para(
    "Partition changed rows into batches. All rows in a batch become visible in one step, and batches may appear in any order. Minimize the total number of rows in non-singleton batches. Merging all such batches removes intermediate states while retaining the same coordinated rows. It therefore suffices to optimize a single group G and leave all other rows independent."
)
para(
    "Let pG and nG count the two signs inside G at k. The worst margin while G is old is L + nG. The worst once G is new is L + pG. Each is attained by applying just the other adverse changes, with or without G. Hence the necessary and sufficient condition at every eligible k is"
)
eq("min(pG, nG) ≥ d(k)      where      d(k) = max(0, 1 − L).")
para(
    "Both signs have enough depth because both endpoints lead by at least one. In the original A-minus-B orientation a changed row has one fixed sign on the half-open interval between its two ranks and is zero elsewhere. Reversing orientation at some k merely exchanges the two signs. Both must meet the same demand, so we can solve an interval multicover for each original sign independently and add the two minimum sizes."
)
section("Why the greedy step is exact")
para(
    "At the first point with residual demand, choose an unused covering interval with the furthest right endpoint. If an optimum omits it, exchange any covering interval in that optimum for this one. Earlier points have no residual need and later coverage cannot decrease. Remove the chosen row and repeat. Lean verifies that a finite feasible pool admits such a trace and its selection has minimum size. The interval subproblem has prior art [9, 10]."
)
note(
    "Different model pairs can share rows. For a dashboard, we solve their combined binary covering constraints by exact branching and check with a separate integer program. The single-pair greedy proof does not cover this extension."
)
end()
page(4, "Original study   /   2020–2023")
title("The two growth measures differ")
para(
    "We compare every screening capacity for all six method pairs. Entries count overlapping comparisons. “At risk” includes ties. “Reversal” requires the other model to lead strictly under at least one mixture. Reported percentages condition on endpoint agreement."
)
table(
    [
        ["Outcome and scope", "All cells", "Eligible", "At risk", "Reversal", "Reversal %"],
        ["Per capita, all k", "12,540", "8,220", "347", "41", "0.50"],
        ["Per worker, all k", "11,106", "6,745", "1,859", "762", "11.30"],
        ["Per capita, k = 10–50", "2,460", "1,264", "110", "14", "1.11"],
        ["Per worker, k = 10–50", "2,460", "1,308", "525", "214", "16.36"],
    ],
    [149, 66, 65, 63, 72, M - 415],
)
fig("annual_risk", 172)
note(
    "<b>Figure 2.</b> The combined bar height gives the percentage at risk among eligible comparisons for each target year. Strict reversal is shown in rust. The per-capita series has no strict reversals for the last two targets in this annual-transition analysis. The number of available transitions declines from four to one."
)
section("Holding the screening lists fixed")
para(
    "To separate label changes from changes in model lists, we re-ranked each frozen list on the common areas and rescored it against both outcomes. With per-capita-trained rankings, 5,159 cells had a stable strict winner for each outcome. Of these, 475 also had exactly the same signed margins at both endpoints across outcomes. Nine allowed reversal under per-capita labels and 37 under worker labels. All nine belonged to both sets."
)
para(
    "With worker-trained rankings the corresponding counts were 0 and 31 of 555. Conditioning on equal margins is a post hoc diagnostic. The two outcomes represent different economic events, and their release conventions differ. The comparison cannot attribute the gap to employment measurement or to a specific revision process."
)
section("How much coordination would be needed?")
para(
    "Across the ten target-specific annual transitions, 67 per-capita and 220 worker label changes occurred. Protecting every eligible comparison for all four methods requires 48 and 195 coordinated row updates, respectively, summed over separate plans. The worker case often leaves little room for partial updating. If a full snapshot swap is cheap, it is simpler."
)
end()
page(5, "Historical revisions")
title("When the original label returns")
para(
    "A two-release mixture asks which states a downstream system could show during a refresh. An actual historical release can contain labels seen at neither endpoint for the same row. These questions require separate calculations."
)
section("Proposition 3  ·  A lower bound on adverse returning labels")
para(
    "Let w be the oriented list-membership difference for a row, in {−1, 0, 1}. Set b to the smaller endpoint contribution and a to the contribution at an intervening release. A shortfall a &lt; b is possible only when both endpoint labels agree and the middle label differs. Each such row contributes a shortfall of exactly one. Let R count them and let S sum max(0, a − b) across rows. The intermediate margin M satisfies"
)
eq("M = L + S − R       and therefore       R ≥ max(0, L − M).")
para(
    "This follows by adding the individual identities a = b + max(0, a − b) − 1[a &lt; b]. A margin below L certifies a minimum number of adverse returning labels. A margin within the endpoint range cannot rule them out, since favourable contributions can offset the shortfall."
)
section("The observed reversal in Figure 1b")
table(
    [
        ["Release", "Forest hits", "Mean hits", "Difference", "Montserrat flag"],
        ["2022", "38", "36", "+2", "1"],
        ["2023", "37", "37", "0", "1"],
        ["2024", "37", "38", "−1", "0"],
        ["2025", "37", "37", "0", "0"],
        ["2026", "38", "37", "+1", "1"],
    ],
    [78, 92, 87, 103, M - 360],
)
para(
    "The target is the 2020 per-capita decline at k = 40. Montserrat ranks 9th for the forest and 45th for the mean rule. Its flag disappears in 2024 and returns in 2026. In 2024 the lower bound is tight with L = 0, M = −1, S = 0 and R = 1. The archived values establish the change in classification. They do not establish its economic cause."
)
section("What the archive adds")
para(
    "Comparing the earliest sampled scoring release with 2026, 3,400 per-capita cells share a strict endpoint winner. In 373, an intermediate margin lies below L. Nine cells actually switch to the other winner in a sampled middle year. Eight do so even though their endpoint mixtures admit no strict reversal. Those eight are adjacent capacities of one comparison, k = 36–43. The analogous worker counts are 134, 77 and 23 among 2,357 cells."
)
note(
    "The last target has no sampled interior year. It contributes to the endpoint denominator but cannot yield an observed intermediate event. Results are historical re-scorings of models constructed for this study."
)
end()
page(6, "Original study   /   validation")
title("Scope of the evidence")
section("Stress tests and reproducibility")
para(
    "Across forest seeds 7, 29, 71, 137 and 1701, the reversible share ranged from 0.48% to 0.71% for per-capita GDP and 10.62% to 11.51% for GDP per worker. With the original lists and scoring thresholds of −0.5, −0.1, 0, 0.1 and 0.5 percentage points, the ranges were 0.47–0.78% and 8.26–11.62%. All six method pairs enter these summaries. Three pairs exclude the forest."
)
para(
    "The economic application is model monitoring. The rates describe logically possible mixtures, not probabilities of a production incident. Shared areas, nested capacities, overlapping releases and pandemic-era shocks preclude an independent-trials interpretation. The 2023 per-capita forest scored an AUC of 0.471 on the 2026 labels. A stable ordering alone gives no assurance of forecasting skill."
)
para(
    "Lean 4.19 checks the interval identity, attainable floor, coarsening, two-cover condition, greedy trace optimality, conflict test and returning-label bound. Python tests include direct enumeration on 300 small instances and integer-program checks of 360 pairwise and 60 dashboard optima. The data, learning pipeline and full Python implementation are outside the formal proof."
)
section("Related work and sources")
note(
    "Real-time macroeconomic data, revision-sensitive model comparison, benchmark instability, database coordination and interval covering are established topics. We propose the reduction connecting them for fixed top-k screens. Publication priority is unconfirmed. Click an entry to open its source."
)
ref(
    "[1] United Nations Statistics Division. Global SDG Indicators Database. Archived post-update releases, 2019–2026. Exact URLs and hashes are supplied in data/sources.json.",
    "https://unstats.un.org/sdgs/indicators/database/archive",
)
ref(
    "[2] UNSD. Indicator 8.1.1 metadata. Annual growth rate of real GDP per capita.",
    "https://unstats.un.org/sdgs/metadata/files/Metadata-08-01-01.pdf",
)
ref(
    "[3] ILO. Indicator 8.2.1 metadata. Annual growth rate of real GDP per employed person.",
    "https://unstats.un.org/sdgs/metadata/files/Metadata-08-02-01.pdf",
)
ref(
    "[4] UNSD. Standard country or area codes for statistical use, M49 overview.",
    "https://unstats.un.org/unsd/methodology/m49/overview/",
)
ref(
    "[5] Croushore and Stark (2001). A real-time data set for macroeconomists. Journal of Econometrics 105, 111–130. DOI 10.1016/S0304-4076(01)00072-0.",
    "https://doi.org/10.1016/S0304-4076(01)00072-0",
)
ref(
    "[6] Northcutt, Athalye and Mueller (2021). Pervasive Label Errors in Test Sets Destabilize Machine Learning Benchmarks. NeurIPS Datasets and Benchmarks.",
    "https://arxiv.org/abs/2103.14749",
)
ref(
    "[7] Alzhrani (2026). Decision Reliability Profiles for Auditing Targeted Case-Removal Sensitivity in AI Model Comparisons Under Additive Metrics. Algorithms 19, 676. DOI 10.3390/a19080676.",
    "https://doi.org/10.3390/a19080676",
)
ref(
    "[8] Bailis et al. Coordination Avoidance in Database Systems. Extended version. arXiv:1402.2237.",
    "https://arxiv.org/abs/1402.2237",
)
ref(
    "[9] Li et al. (2026). Partial interval multicover: Approximation and complexity. Theoretical Computer Science 1075, 115958.",
    "https://doi.org/10.1016/j.tcs.2026.115958",
)
ref(
    "[10] LeetCode 3362. Zero Array Transformation III. Equivalent single-colour covering subproblem.",
    "https://leetcode.com/problems/zero-array-transformation-iii/",
)
ref(
    "[11] Kuang (2026). Predictive Uncertainty with Revised Economic Data. arXiv:2607.05882v3. A related distributional approach to revision risk.",
    "https://arxiv.org/abs/2607.05882v3",
)
ref(
    "[12] Pfarrhofer (2024). Forecasts with Bayesian vector autoregressions under real time conditions. Journal of Forecasting 43, 771–801. DOI 10.1002/for.3055.",
    "https://doi.org/10.1002/for.3055",
)
end()


def rows(name):
    with (root / "results" / "extended" / (name + ".csv")).open() as f:
        return list(csv.DictReader(f))


def select(name, **query):
    rs = [r for r in rows(name) if all(r[k] == str(v) for k, v in query.items())]
    assert len(rs) == 1
    return rs[0]


def summary_line(label, design, start, window="all"):
    cells = [label]
    for w in ("capita", "worker"):
        r = select("summary", design=design, start=start, end=2023, window=window, series=w)
        cells.extend(
            [
                f"{int(r['reversible']):,} / {int(r['eligible']):,}",
                f"{float(r['reversal_pct']):.2f}%",
            ]
        )
    return cells


assert summary_line("", "forecast", 2017)[1:] == ["25 / 5,267", "0.47%", "808 / 4,368", "18.50%"]
assert (
    select("pairs", design="forecast", target=2018, series="capita", a="forest", b="logit")[
        "groups"
    ]
    == "LSO NRU TLS"
)
assert (
    sum(
        int(r["peak_bound"]) > int(r["max_single_k_cost"])
        for r in rows("pairs")
        if r["design"] == "forecast"
    )
    == 11
)

page(7, "Extended study   /   forecast origins")
title("Ten years of frozen screening lists")
para(
    "How stable is the contrast beyond 2020–2023? We extend the forecast origins back to 2013 using archived World Development Indicators (WDI) [13]. The UN releases still determine both scoring labels. Pages 2–6 use the original UN design. The extensions use one release pair per annual target and are reported separately."
)
section("A common scoring lag for seven years")
para(
    "For target t, a WDI workbook from t − 1 supplies the input series. Each model uses five annual rates ending at t − 4. This extra lag accommodates the worker series in the 2015 workbook. The fit spans labels from 2008 through t − 4. The worker rate comes from consecutive output-per-worker levels in the same workbook. The per-capita rate comes directly from WDI. Source concepts and historical PPP bases vary."
)
para(
    "We rank all areas with complete inputs before retaining areas with both UN outcomes. We keep their original order. The first scoring vintage is the later of 2019 and t + 2. We compare it with the next annual snapshot. Only 2017–2023 use the same two- and three-year scoring lags. The 2014–2017 targets share a 2019-to-2020 update."
)
fig("ten_years", 178)
note(
    "<b>Figure 3.</b> Percentage of eligible comparisons permitting a strict reversal, by target year. Areas, model pairs and neighbouring k values overlap. The 2020 worker peak comprises 243 of 441 comparisons. The 2021 worker count falls to four of 753."
)
table(
    [
        ["Annual targets", "Per capita", "Rate", "Per worker", "Rate"],
        summary_line("2017–23   ·   fixed lags", "forecast", 2017),
        summary_line("2014–23   ·   all targets", "forecast", 2014),
        summary_line("2017–23   ·   k = 10–50", "forecast", 2017, "10-50"),
        summary_line("2018–23   ·   same year", "nowcast", 2018),
    ],
    [158, 104, 63, 111, M - 436],
    ht=20,
)
note(
    "Numerators count eligible cells permitting strict reversal. The bottom row uses an additional target-year design described on page 8. It shares outcomes with the forecasts. No rows of this table should be added together."
)
end()
page(8, "Extended study   /   matched comparisons")
title("What survives closer matching?")
section("The worker measure remains more exposed")
para(
    "In the seven targets with a common scoring lag, strict reversals are possible in every year for the worker measure and in two years for the per-capita measure. Equal weighting of target-year percentages gives 21.29% and 0.49%, respectively. Restricting capacity to 10–50 preserves the direction of the difference (13.10% versus 0.83%). The design is retrospective. There is no independent trial at each k."
)
para(
    "The two outcomes cover different areas and generate different screening orders. We next fix the area intersection and a single set of rankings. We keep only capacities with a shared strict winner across vintages for each outcome. We also compare the subset where the two outcomes have identical signed margins at both endpoints."
)
pairtable = [["Training outcome", "Restriction", "Cells", "Capita", "Worker", "Years*"]]
for w, label in [("capita", "Per capita"), ("worker", "Per worker")]:
    for mt, txt in [(0, "Both eligible"), (1, "Equal margins")]:
        r = select(
            "paired_summary", design="forecast", start=2017, train=w, exact_match=mt, window="all"
        )
        pairtable.append(
            [
                label,
                txt,
                f"{int(r['cells']):,}",
                r["capita"],
                r["worker"],
                r["more_worker"] + " / 7",
            ]
        )
table(pairtable, [111, 125, 62, 62, 73, M - 433])
note(
    "Capita and Worker count strict reversals permitted in the very same cells. *Years with a higher count for the worker measure. Other years tie. Matching on realised margins is a diagnostic that selects a subset after scoring. The contrast cannot establish the source or cause of revisions."
)
section("A separate six-year target-year estimate")
para(
    "For 2018–2023 we use an SDG snapshot from the target year, with inputs capped at t − 3. The earliest input is a pinned Gapminder mirror [14]. Later inputs come from the official UN archive. A target-year snapshot can already contain historical revisions informed by that year. Removing the mirror leaves five targets with 29/4,331 and 714/3,200 reversible comparisons, respectively."
)
section("Prediction skill is a different question")
para(
    "Mean annual AUC on the later UN snapshot in 2017–2023 is 0.612, 0.650, 0.639 and 0.659 per capita and 0.609, 0.645, 0.641 and 0.647 per worker, for the forest, logit, five-year mean and last-value rule. The last-value rule has the highest mean in both panels. The proposed use is to protect model comparisons when labels change."
)
ref(
    "[13] World Bank. World Development Indicators archives, 2013–2022. See data/wdi_sources.json for the ten workbook hashes and dates.",
    "https://datatopics.worldbank.org/world-development-indicators/wdi-archives.html",
)
ref(
    "[14] Gapminder / Open Numbers. SDG indicators, UN API mirror, December 2018. Version 1f639e8b. The two series files are identified in the same manifest.",
    "https://github.com/open-numbers/ddf--unstats--sdg_indicators/tree/1f639e8bdd7250536f6ce57aa03579fd660f0604",
)
end()
page(9, "Extended theory   /   forced batches")
title("Why two rows can be insufficient")
section("Proposition 4  ·  Forced co-membership")
para(
    "An eligible comparison with lead one and exactly one favourable and one adverse update has margin 1 + u(x) − u(y), where u indicates visibility of the new row. Different batches let the adverse row appear first, causing a tie. A common batch keeps the margin at one. Draw an edge between every such pair. Every connected component must be contained in a batch."
)
para(
    "If these are the only comparisons that can tie or reverse, updating each nontrivial component separately and all other rows individually is safe. The largest component then gives the exact minimum peak size among coordinated batches, taking zero when none are needed. With other constraints it gives a lower bound. The minimum total coordinated cost on page 3 is a different objective."
)
section("Proposition 5  ·  An unbounded gap across capacities")
para(
    "Take n ≥ 2 changing labels, all moving from zero to one. H is a permanent hit and Z a permanent miss. Use these fixed orders, with rank one at the left."
)
eq("A = (H, x₁, x₂, …, xₙ, Z)          B = (Z, x₂, …, xₙ, x₁, H)")
para(
    "For 2 ≤ k ≤ n, all common contributions cancel. The lead is 1 + u(x₁) − u(xₖ). Capacity 1 and capacity n + 1 always have lead one. The full lists tie. Each nontrivial comparison alone requires only two rows together. Protecting all of them forces x₁ to share a batch with every other changing row. The peak requirement grows to n for arbitrary n."
)
section("A three-row case in the UN scoring releases")
para(
    "In the 2018 WDI per-capita forecast, forest versus logit, k = 127 links LSO and NRU. At k = 158, NRU links to TLS. No capacity alone requires more than two rows, yet three must be visible together. The group suffices. In 11 of the 120 forecast pair comparisons the component lower bound exceeds the largest single-capacity coordinated cost. Example 3 in Explorer.html starts at k = 127."
)
section("Scope and closest overlap")
para(
    "The original Lean 4.19.0 file checks 35 theorems and lemmas, including finite trace existence, minimum safety for two sign pools, the component equivalence and the prefix construction. Independent integer programs check 552 pair and 92 joint optima. The empirical pipeline and general dashboard solver are tested separately.",
    9.6,
    13.5,
)
ref(
    "[15] Tan and Clarke (2015). A Family of Rank Similarity Measures Based on Maximized Effectiveness Difference. DOI 10.1109/TKDE.2015.2448541. The fixed-k worst case is closely related to their optimisation over relevance assignments.",
    "https://arxiv.org/abs/1408.3587",
)
ref(
    "[16] Carterette, Allan and Sitaraman. Minimal test collections for retrieval evaluation. SIGIR 2006. DOI 10.1145/1148170.1148219. Their problem selects judgements. Here the choice concerns joint visibility across all k.",
    "https://doi.org/10.1145/1148170.1148219",
)
end()


def peak_rows(stem):
    with (root / "results" / "peak" / (stem + ".csv")).open() as f:
        return list(csv.DictReader(f))


sums = {(r["scope"], r["rule"]): r for r in peak_rows("summary") if r["series"] == "all"}
case = peak_rows("worker_frontier")
assert [int(r["minimum_rows"]) for r in case] == [27, 26, 25, 24, 23]
assert [
    sums[x, "strict"]["over_two"] for x in ("forecast_10", "forecast_fixed_7", "nowcast_6")
] == ["47", "40", "39"]
page(10, "New results   /   Strict protection")
title("No pair has to stay together")
para(
    "How large must a single update be? A database may limit how many revised outcomes readers can see at once. Let P be the smallest maximum batch size across safe partitions. Count an independent update as size one and an empty update as zero. For row x let l(x) be the minimum size of its own batch over safe partitions, and let L* be the largest l(x)."
)
section("Theorem 6   /   Local minima can jointly fail by any factor")
para(
    "For every integer n ≥ 3 there are two fixed rankings and 3n changing binary outcomes with P = n and L* = 2. Every specified pair can be separated in some optimal partition. Each row can belong to a two-row batch in an optimal partition. These partitions can differ. Consequently, none of the rows is individually required to occupy the large batch."
)
eq("Every row can use a pair.    Every safe plan needs a batch of at least n.")
section("Construction and proof")
para(
    "For each index j from 0 to n − 1, three labels Fⱼ, Gⱼ and Rⱼ change from 0 to 1. Add h permanent hits at the front of A and h permanent misses at the front of B. Swap those groups at the tails. For each j, put i = (j + 1) mod n and insert the following block in each list. Uⱼ is a distinct permanent hit and Vⱼ a distinct permanent miss."
)
eq("A     Uⱼ   Fᵢ   Gᵢ   Rⱼ   Vⱼ             B     Vⱼ   Fⱼ   Gⱼ   Rᵢ   Uⱼ")
para(
    "Both lists contain the same 5n + 2h rows. Every proper prefix favours A at both releases. For a visible subset of batches, write w(j) = Fⱼ + Gⱼ − Rⱼ using current binary values. The lead entering block j is h + w(j) − w(0). Each block changes it by w(i) − w(j). The initial extra hit protects the first inner change. Reading backwards from the end protects the second. Thus positive boundary leads suffice for every prefix."
)
para(
    "Set h = 1. Strict positivity for a visible subset and its complement forces w(j) = w(0) throughout. Show one batch at a time. The contributions at index 0 sum to one over all batches, so some batch contributes at least one at every index and contains at least n rows."
)
para(
    "At each index pair R with either F or G. Put the n remaining rows together. Every visible subset gives a constant w, so this is optimal. Varying the choices separates any given pair and lets any row join a pair. A singleton would contribute at only one index, which is impossible."
)
note(
    "Peak.lean verifies every block inequality and the quantified batch statements. Tests build the actual permutations. The earlier construction on page 9 forces every pair together."
)
end()
page(11, "New results   /   Policy and computation")
title("What one hit of slack buys")
section("Theorem 7   /   Exact thresholds in the same family")
para(
    "Keep the changing rows fixed and vary the permanent lead h at block boundaries. Alternatively, at h = 1 allow the leading model to tie temporarily. The comparison still uses only capacities with the same strict winner at both complete releases."
)
table(
    [
        ["Rule", "Boundary lead h", "Minimum peak", "One attaining plan"],
        ["Strict lead", "1", "n", "n pairs and one n-row batch"],
        ["Strict lead", "2 or 3", "2", "Pair F and R at every index"],
        ["Strict lead", "4 or more", "1", "All rows independent"],
        ["Ties allowed", "1", "2", "Pair F and R at every index"],
    ],
    [110, 105, 99, M - 314],
    22,
    9,
)
para(
    "Pairing F with R leaves w(j) equal to Gⱼ. Its difference across two indices is at least −1. For independent rows the smallest possible difference is −3, attained by revealing F₀, G₀ and R₁ alone. This proves the thresholds. Allowing a tie at h = 1 gives the same block inequalities as strict protection at h = 2. The leading and trailing permanent rows are safe in both cases."
)
section("An individual guarantee that holds for any two rankings")
para(
    "When ties are allowed, any one changing row can always stand alone if all remaining rows form a second batch. Its oriented effect d lies between −1 and 1. The two mixed margins m₀ + d and m₁ − d are nonnegative. This same split works across all eligible capacities. The existence of one split per row does not imply that all rows can move independently."
)
section("Computing a common plan")
para(
    "Index the eligible cuts in ranking order. A row contributes a constant raw sign between its two ranks. Draw it as a directed edge crossing these cuts. A positive change points right. A negative change points left. Add edges between adjacent nodes in both directions, with capacities given by the available endpoint slack. A batch becomes a circulation by adding just enough opposite flow to offset its net change at each cut."
)
para(
    "Every such integral circulation splits into cycles [17]. A shortest return path counts the fewest other rows needed by a specified row. For the joint optimum, enumerate cycles sharing the same capacities until every row edge is assigned. The recursion can take exponential time. The complete argument, including sign conventions, is in docs/PEAK.md."
)
note(
    "The graph reduction has a written proof and independent computational tests. It is outside the Lean formalization. Earlier work addresses consistent network updates [18], short cycle decompositions [19,20] and vintage leakage in forecasting [21]. The proposed result concerns the joint quantifiers over prefixes, visible batches, rows and row pairs."
)
end()
page(12, "New results   /   Archived model comparisons")
title("A three-row update is unavoidable")
para(
    "Each model pair has one plan per outcome and year. It must protect every eligible capacity in every batch order. The two rules use the same inputs."
)
fig("peak", 171)
note(
    "<b>Figure 4.</b> Panel a counts 120 forecast problems. Panel b gives exact minima with a cap of three rows per batch and a limit on how many batches may reach it. The line connects integer choices. All five plans preserve a strict lead at each of 90 eligible capacities."
)
table(
    [["Sample", "Pairs", "Strict P > 2", "Tie rule P > 2", "P falls", "Strict P > L*"]]
    + [
        [name]
        + [
            sums[scope, "strict"]["n"],
            sums[scope, "strict"]["over_two"],
            sums[scope, "ties"]["over_two"],
            sums[scope, "strict"]["peak_falls_if_ties"],
            sums[scope, "strict"]["over_local"],
        ]
        for scope, name in [
            ("forecast_10", "Forecast 2014–2023"),
            ("forecast_fixed_7", "Forecast 2017–2023"),
            ("nowcast_6", "Target year 2018–2023"),
        ]
    ],
    [143, 53, 79, 84, 60, M - 419],
    22,
    8.6,
)
para(
    "In the ten-year forecast sample, 33 of 60 worker comparisons and 14 of 60 per-capita comparisons require more than two rows under strict protection. Allowing ties lowers the peak in 84 of 120 cases. One target-year case still needs three rows under this rule, the 2022 forest versus five-year mean for GDP per worker. The seven-year forecast subset holds scoring lags fixed."
)
section("An impossibility proof using two screening capacities")
para(
    "In the 2020 worker forecast, 36 labels change from the 2022 to the 2023 UN release. Each row can join a batch of at most two in some safe partition. No pair must stay together. Yet, for the forest A against the five-year mean B, the endpoint leads A − B are −1 and −2 at k = 44 and +4 and +2 at k = 152. Both worst oriented margins are −2. Each cut needs three cancellations to maintain a strict lead."
)
para(
    "Only five rows have positive raw changes across these cuts. The negative sets are disjoint and separate from those five. With pairs alone each cancellation would use a distinct positive row. Six are needed. A three-row batch can share a positive row across cuts, and the plans on page 13 show that a peak of three suffices."
)
note(
    "These overlapping comparisons describe possible database states. They do not estimate how often particular update sequences occur."
)
end()
page(13, "New results   /   Exact operating choices")
title("Five ways to schedule 36 revisions")
para(
    "Suppose every batch may contain at most three rows. Let T limit the number of triples and let C count all rows in pairs or triples. For the 2020 case on page 12, T = 0 is infeasible. For any integer T ≥ 1 the optimum is exact."
)
eq("Minimum coordinated rows   C(T) = max(23, 28 − T)     for T ≥ 1")
table(
    [["Triple limit", "Minimum C", "Triples", "Pairs", "Singletons", "All batches", "Worst lead"]]
    + [
        [
            r[x]
            for x in [
                "triple_limit",
                "minimum_rows",
                "triples",
                "pairs",
                "singletons",
                "all_batches",
                "worst_lead",
            ]
        ]
        for r in case
    ],
    [80, 77, 61, 55, 73, 82, M - 428],
    20,
    8.8,
)
section("Why no smaller plan works")
para(
    "At k = 44, 91, 114, 147 and 158 the required cancellations are 3, 6, 9, 5 and 2. Each equals the count of positive raw changes at that cut. All 13 distinct positive rows must participate. At k = 44 and 114 the negative sets share only two rows. They require at least 3 + 9 − 2 = 10 distinct negative partners. The two sign pools are disjoint, giving C ≥ 23."
)
para(
    "Across the five cuts a batch of size s earns at most s − 1 cancellations plus a row allowance. Allow two each for ARM, BOL, HND and LKA and one each for NCL, SEN and ZAF. To see why, drop either anchor cut (44 or 147). The remaining positive occurrences are bounded by the number of distinct positives plus their allowances. The smaller of the two anchor gains is at most the number of distinct negatives minus one, plus one if ZAF is present. Only ZAF is negative at both anchors. A batch with no negatives earns zero."
)
para(
    "Summing gives at least 25 − 11 = 14 joins, where a batch of s rows contributes s − 1 joins. At most 22 batches are possible. With t actual triples, twice the join count equals C + t. Thus C ≥ 28 − T. The five plans attain both the row optimum for each budget and the maximum number of batches. Full membership is in results/peak/worker_frontier.csv."
)
section("Verification and attribution")
note(
    "Lean 4.19.0 checks 88 theorem and lemma declarations in three files. Worker.lean checks the five encoded witnesses and the numerical premises of both certificates. Peak.lean proves the general bounds under their count assumptions. Python checks the translation from archived ranks. The bridge from sets to counts is detailed in docs/PEAK.md. A separate optimization program checks all 384 peak values. References [17–21] appear in docs/REFERENCES.txt."
)
note(
    "Qixin Miao. OpenAI Codex assisted with derivations, formal proofs, programming, analysis and drafting. This exploratory study makes no claim of exclusive priority or external peer review."
)
end()
C.save()
