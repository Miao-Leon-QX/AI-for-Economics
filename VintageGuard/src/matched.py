"""Common-area, same-list factorial diagnostic. Zero threshold only."""

from itertools import combinations
from audit import BASE, MODELS, save
from collections import defaultdict
import csv


def load(prefix):
    by_year = defaultdict(dict)
    with (BASE / "data" / (prefix + "rank_panel.csv")).open() as f:
        for r in csv.DictReader(f):
            if int(r["threshold"]) == 0:
                by_year[int(r["target"])][r["iso3"]] = r
    return by_year


def run():
    data = {"capita": load(""), "worker": load("worker_")}
    detail = []
    for t in range(2020, 2024):
        ids = sorted(set(data["capita"][t]) & set(data["worker"][t]))
        for training in data:
            orig = data[training][t]
            rr = {
                m: {x: i + 1 for i, x in enumerate(sorted(ids, key=lambda x: int(orig[x][m])))}
                for m in MODELS
            }
            for outcome in data:
                obs = data[outcome][t]
                for v in range(t + 2, 2026):
                    y0 = {x: int(obs[x]["y" + str(v)]) for x in ids}
                    y1 = {x: int(obs[x]["y" + str(v + 1)]) for x in ids}
                    for window in ("all", "10-50"):
                        grid = range(1, len(ids)) if window == "all" else range(10, 51)
                        ok = risk = flip = 0
                        for a, b in combinations(MODELS, 2):
                            for k in grid:
                                sign = {x: (rr[a][x] <= k) - (rr[b][x] <= k) for x in ids}
                                m0 = sum(sign[x] * y0[x] for x in ids)
                                m1 = sum(sign[x] * y1[x] for x in ids)
                                if m0 * m1 <= 0:
                                    continue
                                ok += 1
                                direction = 1 if m0 > 0 else -1
                                low = sum(
                                    min(direction * w * y0[x], direction * w * y1[x])
                                    for x, w in sign.items()
                                )
                                risk += int(low <= 0)
                                flip += int(low < 0)
                        detail.append(
                            dict(
                                target=t,
                                train_series=training,
                                score_series=outcome,
                                old=v,
                                new=v + 1,
                                window=window,
                                n=len(ids),
                                flips=sum(y0[x] != y1[x] for x in ids),
                                cells=6 * len(grid),
                                eligible=ok,
                                at_risk=risk,
                                strict_reversal=flip,
                            )
                        )
    save(BASE / "results", "matched", detail)
    agg = []
    for start in (2020, 2021, 2022):
        for train in data:
            for score in data:
                for win in ("all", "10-50"):
                    rows = [
                        r
                        for r in detail
                        if r["target"] >= start
                        and r["train_series"] == train
                        and r["score_series"] == score
                        and r["window"] == win
                    ]
                    out = dict(from_year=start, train_series=train, score_series=score, window=win)
                    for h in ("n", "flips", "cells", "eligible", "at_risk", "strict_reversal"):
                        out[h] = sum(r[h] for r in rows)
                    out["share_pct"] = round(100 * out["strict_reversal"] / out["eligible"], 3)
                    agg.append(out)
    save(BASE / "results", "matched_summary", agg)


if __name__ == "__main__":
    run()
