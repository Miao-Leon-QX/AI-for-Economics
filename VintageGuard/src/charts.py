"""Regenerate the figures from derived records."""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
import pandas as pd
from pathlib import Path

root = Path(__file__).resolve().parents[1]
ink = "#17384a"
teal = "#06766e"
orange = "#b54933"
gray = "#57707a"
grid = "#d9e2e2"
plt.rcParams.update(
    {
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.spines.left": False,
        "axes.edgecolor": grid,
        "axes.labelcolor": gray,
        "text.color": ink,
        "xtick.color": ink,
        "ytick.color": gray,
        "xtick.major.size": 0,
        "ytick.major.size": 0,
        "font.size": 10.5,
        "svg.fonttype": "none",
        "svg.hashsalt": "vg",
    }
)


def save(fig, stem):
    for ext in ("png", "svg"):
        fig.savefig(
            root / "figures" / (stem + "." + ext),
            dpi=240,
            facecolor="white",
            metadata={"Date": None} if ext == "svg" else None,
        )
    svg = root / "figures" / (stem + ".svg")
    svg.write_text("".join(line.rstrip() + "\n" for line in svg.read_text().splitlines()))
    plt.close(fig)


def examples():
    data = pd.read_csv(root / "data" / "rank_panel.csv").query("threshold==0")
    d = data[data.target == 2021].set_index("iso3")
    w = (d.logit <= 22).astype(int) - (d.forest <= 22).astype(int)
    old = d.y2023.copy()
    mixed = []
    for code in ("Old", "LBR", "TLS", "BDI", "GNQ"):
        if code != "Old":
            old.loc[code] = d.y2024.loc[code]
        mixed.append(int(w @ old))
    q = data[data.target == 2020]
    v = (q.forest <= 40).astype(int) - (q.mean5 <= 40).astype(int)
    hist = [int(v @ q[f"y{i}"]) for i in range(2022, 2027)]
    assert hist == [2, 0, -1, 0, 1] and mixed == [1, 0, -1, 0, 1]
    fig, axs = plt.subplots(1, 2, figsize=(9.2, 3.05))
    fig.subplots_adjust(left=0.064, bottom=0.20, right=0.98, top=0.72, wspace=0.20)
    for i, (ax, yy, xx, title, caption) in enumerate(
        zip(
            axs,
            [mixed, hist],
            [["Old", "+LBR", "+TLS", "+BDI", "+GNQ"], [str(t) for t in range(2022, 2027)]],
            ["a   Simulated update order", "b   Recorded release years"],
            [
                "2021 target  ·  Logit − forest  ·  k = 22",
                "2020 target  ·  Forest − mean  ·  k = 40",
            ],
        )
    ):
        ax.set_title(title, loc="left", pad=31, fontweight="bold", fontsize=13)
        ax.text(0, 1.08, caption, transform=ax.transAxes, color=gray)
        ax.set(
            ylim=(-1.53, 2.69),
            xlim=(-0.35, 4.35),
            xticks=range(5),
            xticklabels=xx,
            yticks=[-1, 0, 1, 2],
        )
        ax.axhline(0, color=gray, lw=1, ls="--")
        ax.plot(range(5), yy, lw=2.3, color=teal, zorder=2)
        for j, y in enumerate(yy):
            ax.scatter(
                j, y, s=69, edgecolor="white", lw=1.1, color=orange if y < 0 else teal, zorder=3
            )
            ax.text(
                j,
                y + 0.25,
                str(y) if y <= 0 else "+" + str(y),
                ha="center",
                size=10,
                weight="bold",
                color=orange if y < 0 else ink,
            )
        ax.set_xlabel(
            "Rows updated in sequence" if i == 0 else "Annual archive snapshot", labelpad=6
        )
    axs[0].set_ylabel("Hit difference")
    save(fig, "two_paths")


def rates():
    fig, axs = plt.subplots(1, 2, figsize=(9.2, 3.15))
    fig.subplots_adjust(left=0.073, bottom=0.16, right=0.99, top=0.72, wspace=0.25)
    for i, (prefix, title) in enumerate(
        zip(["", "worker/"], ["a   Real GDP per capita", "b   Real GDP per worker"])
    ):
        ax = axs[i]
        q = pd.read_csv(root / "results" / prefix / "capacities.csv").query(
            "threshold==0 and adjacent==1 and eligible==1"
        )
        ax.set_title(title, loc="left", pad=31, fontweight="bold", fontsize=13)
        ax.set(
            ylim=(0, 50),
            yticks=[0, 10, 20, 30, 40, 50],
            xticks=range(4),
            xticklabels=range(2020, 2024),
        )
        ax.yaxis.set_major_formatter(PercentFormatter(100, decimals=0))
        ax.set_axisbelow(True)
        ax.yaxis.grid(color=grid)
        for j, (t, g) in enumerate(q.groupby("target")):
            tie = (g.floor == 0).mean() * 100
            rev = (g.floor < 0).mean() * 100
            ax.bar(j, rev, 0.62, color=orange)
            ax.bar(j, tie, 0.62, bottom=rev, color="#8dc7bc")
            ax.text(j, rev + tie + 1.2, f"{rev+tie:.1f}%", ha="center", size=9.4, weight="bold")
        ax.text(0, 1.09, "■  Strict reversal", transform=ax.transAxes, color=orange, size=10)
        ax.text(0.51, 1.09, "■  Tie only", transform=ax.transAxes, color=teal, size=10)
    axs[0].set_ylabel("Share of eligible cells")
    save(fig, "annual_risk")


def ten_years():
    raw = pd.read_csv(root / "results" / "extended" / "years.csv")
    years = list(range(2014, 2024))
    fig, ax = plt.subplots(figsize=(9.6, 3.5))
    fig.subplots_adjust(left=0.071, right=0.989, top=0.78, bottom=0.16)
    ax.axvspan(2013.5, 2016.5, color="#f4f1ea", zorder=-1)
    ax.set_axisbelow(True)
    ax.yaxis.grid(color=grid)
    for series, shift, color in [("capita", -0.17, teal), ("worker", 0.17, orange)]:
        q = raw.query("design=='forecast' and window=='all' and series==@series").sort_values(
            "target"
        )
        assert list(q.target) == years
        pct = q.reversible / q.eligible * 100
        ax.bar(q.target + shift, pct, width=0.31, color=color, zorder=3)
        for x, v in zip(q.target, pct):
            ax.text(
                x + shift,
                v + 1.25,
                f"{v:.1f}" if v else "0",
                color=color,
                ha="center",
                fontsize=8.5,
                weight="bold",
            )
    ax.set(xlim=(2013.5, 2023.5), ylim=(0, 64), xticks=years, yticks=[0, 15, 30, 45, 60])
    ax.yaxis.set_major_formatter(PercentFormatter(100, decimals=0))
    ax.axvline(2016.5, linestyle="--", color=gray, lw=0.8)
    fig.text(0.07, 0.906, "Strict reversal possible", weight="bold", size=13)
    fig.text(0.62, 0.906, "■  Per capita", color=teal, weight="bold")
    fig.text(0.806, 0.906, "■  Per worker", color=orange, weight="bold")
    ax.text(2015, 61, "Longer lags", ha="center", color=gray, fontsize=9)
    ax.text(
        2019.8, 61, "Same scoring lag across seven targets", ha="center", color=gray, fontsize=9
    )
    save(fig, "ten_years")


def peak_figure():
    d = pd.read_csv(root / "results/peak/summary.csv")
    s = d[(d.scope == "forecast_10") & (d.series == "all")].set_index("rule")
    case = pd.read_csv(root / "results/peak/worker_frontier.csv")
    fig, (ax, bx) = plt.subplots(
        1, 2, figsize=(10.4, 3.55), gridspec_kw={"width_ratios": [1.18, 1]}
    )
    fig.subplots_adjust(left=0.068, right=0.972, bottom=0.195, top=0.715, wspace=0.33)
    for a in (ax, bx):
        a.set_axisbelow(True)
        a.grid(axis="y", lw=0.75, color=grid)
        a.tick_params(axis="both", pad=5)
    for side, key, colour in [(-1, "strict", ink), (1, "ties", teal)]:
        X = [i + 0.187 * side for i in range(1, 7)]
        Y = [int(s.loc[key, "peak_" + str(i)]) for i in range(1, 7)]
        ax.bar(X, Y, width=0.345, color=colour)
        for x, y in zip(X, Y):
            if y:
                ax.text(x, y + 1.8, str(y), ha="center", size=10, color=colour, weight="bold")
    ax.set(
        ylim=(0, 83),
        xticks=range(1, 7),
        yticks=range(0, 81, 20),
        xlabel="Minimum peak batch size (rows)",
        ylabel="Model comparisons",
    )
    bx.plot(
        case.triple_limit, case.minimum_rows, color=orange, lw=1.8, marker="o", ms=8, mfc=orange
    )
    for t, v in zip(case.triple_limit, case.minimum_rows):
        bx.text(t + 0.09, v + 0.2, str(v), ha="left", color=orange, weight="bold")
    bx.set(
        xticks=range(1, 6),
        yticks=range(23, 28),
        xlim=(0.72, 5.52),
        ylim=(22.55, 27.82),
        xlabel="Maximum number of three-row batches",
        ylabel="Minimum coordinated rows",
    )
    fig.text(0.067, 0.89, "a   Forecasts, 2014–2023", weight="bold", size=13)
    fig.text(0.067, 0.79, "■  Strict lead", weight="bold", color=ink)
    fig.text(0.237, 0.79, "■  Ties allowed", weight="bold", color=teal)
    fig.text(0.583, 0.89, "b   GDP per worker, 2020", weight="bold", size=13)
    fig.text(0.583, 0.79, "Forest vs. five-year mean   /   Strict lead", color=gray, size=10)
    save(fig, "peak")


if __name__ == "__main__":
    examples()
    rates()
    ten_years()
    peak_figure()
