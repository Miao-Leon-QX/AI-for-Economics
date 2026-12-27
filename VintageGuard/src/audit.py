"""Offline reproduction of all refresh experiments, from the frozen rank panel."""

import csv, argparse
from collections import defaultdict
from itertools import combinations
from pathlib import Path
from guard import compare, joint_minimum, satisfies

BASE = Path(__file__).resolve().parents[1]
MODELS = ["forest", "logit", "mean5", "last"]


def save(out, name, rows):
    with (out / (name + ".csv")).open("w", newline="", encoding="utf8") as f:
        w = csv.DictWriter(
            f, fieldnames=list(dict.fromkeys(k for r in rows for k in r)), lineterminator="\n"
        )
        w.writeheader()
        w.writerows(rows)


def audit(out, source=BASE / "data" / "rank_panel.csv"):
    out.mkdir(exist_ok=True, parents=True)
    groups = defaultdict(list)
    with source.open() as f:
        for r in csv.DictReader(f):
            groups[int(r["target"]), int(r["threshold"])].append(r)
    detailed = []
    paired = []
    joint = []
    history = []
    excursions = []
    for (t, tau), rows in sorted(groups.items()):

        def col(c):
            return {r["iso3"]: int(r[c]) for r in rows}

        ranks = {m: col(m) for m in MODELS}
        labels = {v: col("y" + str(v)) for v in range(t + 2, 2027)}
        assert len(rows) == len(ranks["forest"])
        for v, w in combinations(labels, 2):
            base = dict(
                target=t,
                threshold=tau,
                old=v,
                new=w,
                adjacent=int(w == v + 1),
                long=int(v == t + 2 and w == 2026),
            )
            changed = {x for x in labels[v] if labels[v][x] != labels[w][x]}
            common = dict(
                **base,
                areas=len(rows),
                flips=len(changed),
                events_old=sum(labels[v].values()),
                events_new=sum(labels[w].values())
            )
            combined = []
            union = set()
            pair_sizes = []
            for a, b in combinations(MODELS, 2):
                rec, bundle, cs = compare(
                    ranks[a], ranks[b], labels[v], labels[w], range(1, len(rows))
                )
                prefix = dict(**base, a=a, b=b)
                eligible = [r for r in rec if r["eligible"]]
                for r in rec:
                    if r["eligible"]:
                        orient = 1 if r["m0"] > 0 else -1
                        weight = {
                            x: orient * ((ranks[a][x] <= r["k"]) - (ranks[b][x] <= r["k"]))
                            for x in labels[v]
                        }
                        margins = [orient * r["m0"], orient * r["m1"]]
                        lows = {
                            x: min(weight[x] * labels[v][x], weight[x] * labels[w][x])
                            for x in weight
                        }
                        assert sum(lows.values()) == r["floor"]
                        for u in range(v + 1, w):
                            val = {x: weight[x] * labels[u][x] for x in weight}
                            margins.append(sum(val.values()))
                            hidden = [x for x in weight if val[x] < lows[x]]
                            slack = sum(max(0, val[x] - lows[x]) for x in weight)
                            assert all(labels[v][x] == labels[w][x] != labels[u][x] for x in hidden)
                            assert margins[-1] == r["floor"] + slack - len(hidden)
                            if margins[-1] < r["floor"]:
                                excursions.append(
                                    dict(
                                        **prefix,
                                        k=r["k"],
                                        mid=u,
                                        floor=r["floor"],
                                        oriented_actual=margins[-1],
                                        gap=r["floor"] - margins[-1],
                                        adverse_round_trips=" ".join(sorted(hidden)),
                                        slack=slack
                                    )
                                )
                        r["outside_low"] = int(min(margins) < r["floor"])
                        r["same_all"] = int(all(g > 0 for g in margins))
                        r["actual_opposite"] = int(any(g < 0 for g in margins))
                        r["actual_tie"] = int(0 in margins)
                    detailed.append({**prefix, **r})
                paired.append(
                    dict(
                        **prefix,
                        eligible=len(eligible),
                        at_risk=sum(r["floor"] <= 0 for r in eligible),
                        strict_reversal=sum(r["floor"] < 0 for r in eligible),
                        min_rows=len(bundle),
                        bundle=" ".join(sorted(bundle)),
                        max_single_k_cost=2 * max((r["need"] for r in eligible), default=0)
                    )
                )
                combined.extend(cs)
                union.update(bundle)
                pair_sizes.append(len(bundle))
            solution = joint_minimum(combined)
            assert satisfies(union, combined) and len(solution) <= len(union)
            joint.append(
                dict(
                    **common,
                    min_rows=len(solution),
                    bundle=" ".join(sorted(solution)),
                    union_cost=len(union),
                    largest_pair=max(pair_sizes),
                    changed=" ".join(sorted(changed))
                )
            )
    save(out, "capacities", detailed)
    save(out, "pairs", paired)
    save(out, "dashboard", joint)
    save(out, "excursions", excursions)
    for tau in sorted({u for t, u in groups}):
        for name, flag in [("consecutive", "adjacent"), ("first_to_last", "long"), ("all", "all")]:
            for lo, hi in [(1, max(r["k"] for r in detailed)), (10, 50)]:
                rr = [
                    r
                    for r in detailed
                    if r["threshold"] == tau and (flag == "all" or r[flag]) and lo <= r["k"] <= hi
                ]
                ok = [r for r in rr if r["eligible"]]
                history.append(
                    dict(
                        threshold=tau,
                        window=name,
                        k_min=lo,
                        k_max=hi,
                        comparisons=len(rr),
                        eligible=len(ok),
                        at_risk=sum(r["floor"] <= 0 for r in ok),
                        strict_reversal=sum(r["floor"] < 0 for r in ok),
                        all_vintages_agree=sum(r["same_all"] for r in ok),
                        stable_but_reversible=sum(r["same_all"] and r["floor"] < 0 for r in ok),
                        observed_mid_opposite=sum(r["actual_opposite"] for r in ok),
                        below_floor=sum(r["outside_low"] for r in ok),
                        flip_past_nonnegative_floor=sum(
                            r["actual_opposite"] and r["floor"] >= 0 for r in ok
                        ),
                        observed_mid_tie=sum(r["actual_tie"] for r in ok),
                        mean_uniform_touch=round(sum(r["uniform_touch"] for r in ok) / len(ok), 7),
                        mean_uniform_flip=round(sum(r["uniform_flip"] for r in ok) / len(ok), 7),
                    )
                )
    save(out, "summary", history)
    print(
        len(detailed), "comparisons,", len(paired), "pair certificates,", len(joint), "dashboards"
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", type=Path, default=BASE / "results")
    p.add_argument("--worker", action="store_true")
    args = p.parse_args()
    if args.worker:
        audit(args.out / "worker", BASE / "data" / "worker_rank_panel.csv")
    else:
        audit(args.out)
