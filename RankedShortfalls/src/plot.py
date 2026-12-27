"""Draw the empirical distribution of feasible lower bounds from the archived CSV."""
import csv
import statistics
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
import numpy as np

root = Path(__file__).resolve().parents[1]
with (root / "results/bounds.csv").open(encoding="utf-8") as handle:
    sample = [float(r["lambda_feasible"]) * 100 for r in csv.DictReader(handle)]
middle = statistics.median(sample)
edges = np.arange(54.6, 57.51, 0.1)
if not sample or min(sample) < edges[0] or max(sample) > edges[-1]:
    raise ValueError("Check histogram range against the snapshot.")
fig, ax = plt.subplots(figsize=(9.2, 4.6))
fig.subplots_adjust(left=.09, right=.97, bottom=.22, top=.79)
fig.text(.09, .91, "How much of each shortfall cap is jointly attainable?", size=17,
         color="#122e46", weight="bold")
fig.text(.09, .843, f"{len(sample):,} economy-year observations   /   2015–2024   /   equal weight per record",
         size=11, color="#435d72")
counts, _, bars = ax.hist(sample, bins=edges, color="#107875", edgecolor="white", linewidth=.9)
if sum(counts) != len(sample):
    raise ValueError("Missing observations")
ax.axvline(middle, color="#b04617", lw=2, ls="--")
ax.text(.68, .85, f"Median   {middle:.2f}%", transform=ax.transAxes, color="#a03a11", weight="bold", fontsize=12)
ax.set_xlim(54.6,57.5)
ax.set_ylim(bottom=0, top=max(counts)*1.1)
ax.set_xticks(np.arange(55,57.51,.5))
ax.xaxis.set_major_formatter(PercentFormatter(xmax=100, decimals=1))
ax.set_xlabel("Joint fraction of the three separate caps", labelpad=7)
ax.set_ylabel("Records per bin", labelpad=8)
ax.grid(axis="y", color="#e0e8eb")
ax.set_axisbelow(True)
for s in ax.spines.values():
    s.set_visible(False)
ax.tick_params(colors="#385267", length=0, pad=5)
fig.text(.09,.032,"Source  World Bank quintile shares  ·  Certified lower endpoints  ·  Bin width 0.1 percentage point",
         size=9, color="#546d81")
out = root / "figures/joint_fraction.png"
out.parent.mkdir(exist_ok=True)
fig.savefig(out, dpi=180, facecolor="white")
plt.close(fig)
