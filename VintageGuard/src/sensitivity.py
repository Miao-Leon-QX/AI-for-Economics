"""Zero-threshold sensitivity checks on consecutive annual release pairs.
Vary just the forest seed or just the evaluation cutoff, holding other choices fixed."""

import pandas as pd
import numpy as np
from audit import BASE, save
from train import features, TARGETS, RandomForestClassifier, rank, PANEL
from itertools import combinations


def run():
    report = []
    for worker in (False, True):
        prefix = "worker_" if worker else ""
        frozen = pd.read_csv(BASE / "data" / (prefix + "rank_panel.csv")).query("threshold==0")
        panel = pd.read_csv(PANEL.with_name("un_worker.csv") if worker else PANEL)
        tables = {
            v: g.pivot(index="iso3", columns="year", values="growth_pct").sort_index()
            for v, g in panel.groupby("vintage")
        }
        for t in TARGETS:
            src = tables[t - 1].loc[:, : t - 3]
            train = pd.concat(
                [features(src, s).assign(y=src[s]) for s in range(2007, t - 2)]
            ).dropna()
            y = (train.pop("y") < 0).astype(int)
            ranks = frozen[frozen.target == t].set_index("iso3").sort_index()
            x = features(src, t).loc[ranks.index]
            grid = np.arange(1, len(x))[:, None]
            for seed in (1701, 7, 29, 71, 137):
                forest = RandomForestClassifier(
                    n_estimators=300,
                    min_samples_leaf=25,
                    max_features="sqrt",
                    random_state=seed,
                    n_jobs=1,
                ).fit(train, y)
                new = rank(pd.Series(forest.predict_proba(x)[:, 1], index=x.index))
                if seed == 1701:
                    assert (new == ranks.forest).all()
                ranks["forest"] = new
                for cut in ((0, -0.1, 0.1, -0.5, 0.5) if seed == 1701 else (0,)):
                    counts = np.zeros(6, dtype=int)
                    for v in range(t + 2, 2026):
                        a = (tables[v].loc[x.index, t].values < cut).astype(int)
                        b = (tables[v + 1].loc[x.index, t].values < cut).astype(int)
                        for first, second in combinations(["forest", "logit", "mean5", "last"], 2):
                            weights = (ranks[first].values <= grid).astype(int) - (
                                ranks[second].values <= grid
                            )
                            m0 = weights @ a
                            m1 = weights @ b
                            same = m0 * m1 > 0
                            h = abs(weights) @ abs(b - a)
                            border = abs(m0) + abs(m1)
                            cnt = [
                                same.sum(),
                                (same & (h >= border)).sum(),
                                (same & (h > border)).sum(),
                            ]
                            counts[:3] += cnt
                            if first == "forest":
                                counts[3:] += cnt
                    report.append(
                        dict(
                            series="worker" if worker else "capita",
                            target=t,
                            seed=seed,
                            eval_cut=cut,
                            eligible=counts[0],
                            at_risk=counts[1],
                            reversible=counts[2],
                            forest_eligible=counts[3],
                            forest_risk=counts[4],
                            forest_reversible=counts[5],
                        )
                    )
    save(BASE / "results", "sensitivity", report)
    agg = (
        pd.DataFrame(report)
        .groupby(["series", "seed", "eval_cut"], as_index=False)
        .sum()
        .drop(columns="target")
    )
    agg["pct"] = (100 * agg.reversible / agg.eligible).round(3)
    agg.to_csv(BASE / "results" / "sensitivity_summary.csv", index=False)
    print(agg.to_string(index=False))


if __name__ == "__main__":
    run()
