"""One release pair per target. Validate ranks and compute forced co-update components."""

from collections import defaultdict
from itertools import combinations
import csv
from audit import save, BASE, MODELS
from guard import compare, joint_minimum, satisfies

DEST = BASE / "results" / "extended"


def components(edges):
    adj = defaultdict(set)
    for a, b in edges:
        adj[a].add(b)
        adj[b].add(a)
    unseen = set(adj)
    groups = []
    while unseen:
        todo = [min(unseen)]
        seen = set()
        while todo:
            x = todo.pop()
            if x in seen:
                continue
            seen.add(x)
            todo.extend(adj[x] - seen)
        groups.append(sorted(seen))
        unseen -= seen
    return sorted(groups, key=lambda x: (-len(x), x))


def forced(rows):
    edges = set()
    other = 0
    for r in rows:
        if r["eligible"] and r["floor"] <= 0:
            if r["p"] == r["n"] == 1 and abs(r["m0"]) == abs(r["m1"]) == 1:
                edges.add(tuple(sorted([r["adverse"], r["favourable"]])))
            else:
                other += 1
    groups = components(edges)
    return dict(
        forced_edge_count=len(edges),
        forced_rows=sum(map(len, groups)),
        peak_bound=len(groups[0]) if groups else 0,
        pair_only=int(other == 0),
        groups=" | ".join(" ".join(g) for g in groups),
    )


def load(name):
    data = defaultdict(dict)
    with (BASE / "data" / ("extended_" + name + ".csv")).open() as f:
        for r in csv.DictReader(f):
            key = (r["design"], r["series"], int(r["target"]))
            x = r["iso3"]
            if x in data[key]:
                raise ValueError("Duplicate row")
            data[key][x] = {
                k: int(v) for k, v in r.items() if k in MODELS + ["old", "new", "y_old", "y_new"]
            }
    return data


def run():
    DEST.mkdir(parents=True, exist_ok=True)
    full = load("frozen")
    data = load("scored")
    with (DEST / "origins.csv").open() as f:
        origins = {(r["design"], r["series"], int(r["target"])): r for r in csv.DictReader(f)}
    expected = {
        (d, w, t)
        for d, start in [("forecast", 2014), ("nowcast", 2018)]
        for w in ["capita", "worker"]
        for t in range(start, 2024)
    }
    assert set(full) == set(data) == set(origins) == expected
    caps = []
    pairs = []
    plans = []
    yearly = []
    for key in sorted(data):
        d, w, t = key
        s = data[key]
        r = full[key]
        v = max(2019, t + 2)
        info = origins[key]
        assert int(info["origin"]) == t - (d == "forecast") and int(info["last_input"]) == int(
            info["fit_end"]
        ) == t - (4 if d == "forecast" else 3)
        assert (
            int(info["n_frozen"]) == len(r)
            and int(info["n_scored"]) == len(s)
            and s.keys() <= r.keys()
        )
        assert sorted(r.keys() - s.keys()) == info["excluded"].split()
        assert all(a["old"] == v and a["new"] == v + 1 for a in s.values())

        def col(c):
            return {x: u[c] for x, u in s.items()}

        for m in MODELS:
            assert sorted(a[m] for a in r.values()) == list(range(1, len(r) + 1))
            assert sorted(s, key=col(m).get) == sorted(s, key=lambda x: r[x][m])
        ids = dict(design=d, series=w, target=t, old=v, new=v + 1)
        y = col("y_old")
        z = col("y_new")
        changed = {x for x in s if y[x] != z[x]}
        constraints = []
        pool = set()
        allrec = []
        for a, b in combinations(MODELS, 2):
            rec, bun, cs = compare(col(a), col(b), y, z, range(1, len(s)))
            valid = [row for row in rec if row["eligible"]]
            sign = forced(rec)
            assert sign["forced_rows"] <= len(bun) and (
                not sign["pair_only"] or len(bun) == sign["forced_rows"]
            )
            for row in rec:
                caps.append({**ids, "a": a, "b": b, **row})
            allrec += rec
            constraints += cs
            pool |= bun
            pairs.append(
                dict(
                    **ids,
                    a=a,
                    b=b,
                    eligible=len(valid),
                    at_risk=sum(x["floor"] <= 0 for x in valid),
                    strict_reversal=sum(x["floor"] < 0 for x in valid),
                    min_rows=len(bun),
                    bundle=" ".join(sorted(bun)),
                    max_single_k_cost=max([2 * x["need"] for x in valid] + [0]),
                    **sign
                )
            )
        sol = joint_minimum(constraints)
        joint = forced(allrec)
        assert joint["forced_rows"] <= len(sol) <= len(pool) and satisfies(pool, constraints)
        assert not joint["pair_only"] or len(sol) == joint["forced_rows"]
        plans.append(
            dict(
                **ids,
                n=len(s),
                flips=len(changed),
                min_rows=len(sol),
                bundle=" ".join(sorted(sol)),
                union_cost=len(pool),
                **joint
            )
        )
        for window in ["all", "10-50"]:
            rows = [x for x in allrec if window == "all" or 10 <= x["k"] <= 50]
            ok = [x for x in rows if x["eligible"]]
            yearly.append(
                dict(
                    **ids,
                    window=window,
                    areas=len(s),
                    changed=len(changed),
                    cells=len(rows),
                    eligible=len(ok),
                    at_risk=sum(x["floor"] <= 0 for x in ok),
                    reversible=sum(x["floor"] < 0 for x in ok)
                )
            )
    for name, table in [
        ("capacities", caps),
        ("pairs", pairs),
        ("dashboard", plans),
        ("years", yearly),
    ]:
        save(DEST, name, table)
    out = []
    for d, lo, hi in [
        ("forecast", 2014, 2023),
        ("forecast", 2017, 2023),
        ("forecast", 2014, 2019),
        ("forecast", 2020, 2023),
        ("nowcast", 2018, 2023),
        ("nowcast", 2019, 2023),
    ]:
        for series in ["capita", "worker"]:
            for window in ["all", "10-50"]:
                subset = [
                    r
                    for r in yearly
                    if r["design"] == d
                    and r["series"] == series
                    and r["window"] == window
                    and lo <= r["target"] <= hi
                ]
                assert len(subset) == hi - lo + 1
                sums = {
                    h: sum(r[h] for r in subset)
                    for h in ["areas", "changed", "cells", "eligible", "at_risk", "reversible"]
                }
                equal = sum(r["reversible"] / r["eligible"] for r in subset if r["eligible"]) / sum(
                    r["eligible"] > 0 for r in subset
                )
                out.append(
                    dict(
                        design=d,
                        start=lo,
                        end=hi,
                        series=series,
                        window=window,
                        **sums,
                        reversal_pct=round(100 * sums["reversible"] / sums["eligible"], 4),
                        mean_year_pct=round(100 * equal, 4),
                        years_with_reversal=sum(r["reversible"] > 0 for r in subset)
                    )
                )
    save(DEST, "summary", out)
    print(len(caps), "extended cells", len(pairs), "pairs", len(plans), "dashboards")


if __name__ == "__main__":
    run()
