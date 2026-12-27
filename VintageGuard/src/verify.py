"""Independent rank-matrix construction + HiGHS MILP check of every bundle."""

from pathlib import Path
from itertools import combinations
import numpy as np
import pandas as pd
from scipy.optimize import milp, Bounds, LinearConstraint

ROOT = Path(__file__).resolve().parents[1]


def check_components(edges, claimed, pair_only):
    # Independent union of the rows that every safe partition must link.
    groups = []
    for x, y in edges:
        part = {x, y}
        hit = [g for g in groups if g & part]
        for g in hit:
            part |= g
            groups.remove(g)
        groups.append(part)
    assert len(set(edges)) == claimed.forced_edge_count
    assert max(map(len, groups), default=0) == claimed.peak_bound
    assert sum(map(len, groups)) == claimed.forced_rows
    assert sorted(sorted(g) for g in groups) == sorted(
        sorted(g.split()) for g in claimed.groups.split(" | ") if g
    )
    assert claimed.pair_only == int(pair_only)
    assert all(group <= set(claimed.bundle.split()) for group in groups)
    if pair_only:
        assert claimed.min_rows == claimed.forced_rows


def check(rows, claimed, areas):
    ids = set(claimed.bundle.split())
    assert len(ids) == claimed.min_rows and ids <= set(areas)
    if not rows:
        assert not ids
        return
    a = np.vstack([x for x, d in rows])
    b = np.array([d for x, d in rows])
    assert (a @ np.isin(areas, list(ids)).astype(int) >= b).all()
    ans = milp(
        np.ones(len(areas)),
        integrality=1,
        bounds=Bounds(0, 1),
        constraints=LinearConstraint(a, b, np.inf),
        options={"mip_rel_gap": 0.0},
    )
    assert ans.success and abs(ans.fun - len(ids)) < 1e-6


def verify(prefix, folder):
    path = ROOT / "results" / folder
    extended = folder == "extended"
    ranks = pd.read_csv(
        ROOT / "data" / ("extended_scored.csv" if extended else prefix + "rank_panel.csv")
    )
    if extended:
        perf = pd.read_csv(path / "performance.csv")
    d = pd.read_csv(path / "dashboard.csv").fillna("")
    p = pd.read_csv(path / "pairs.csv").fillna("")
    cells = pd.read_csv(path / "capacities.csv")
    counts = 0
    for j in d.itertuples():

        def same(data):
            match = (
                ((data.design == j.design) & (data.series == j.series))
                if extended
                else data.threshold == j.threshold
            )
            return match & (data.target == j.target)

        g = ranks[same(ranks)]
        y = g["y_old" if extended else f"y{j.old}"].to_numpy(dtype=int)
        z = g["y_new" if extended else f"y{j.new}"].to_numpy(dtype=int)
        if extended:
            vals = perf[same(perf)]
            assert len(vals) == 8 and j.n == len(g)
            for item in vals.itertuples():
                assert item.vintage in (j.old, j.new)
                flag = y if item.vintage == j.old else z
                rank = g[item.model].to_numpy()
                event = flag == 1
                auc = (rank[event, None] < rank[~event]).mean()
                assert abs(auc - item.auc) < 5.1e-9 and item.events == sum(event)
                assert item.hits20 == sum(flag[rank <= 20]) and item.hits50 == sum(flag[rank <= 50])
        changed = y != z
        ids = g.iso3.to_numpy()[changed]

        def pick(data):
            return data[same(data) & (data.old == j.old) & (data.new == j.new)]

        allrows = []
        edges = []
        only = True
        sub = pick(cells)
        assert j.flips == changed.sum()
        assert len(pick(p)) == 6 and len(sub) == 6 * (len(g) - 1)
        for r in pick(p).itertuples():
            q = sub[(sub.a == r.a) & (sub.b == r.b)].sort_values("k")
            k = np.arange(1, len(y))[:, None]
            w = (g[r.a].values <= k).astype(int) - (g[r.b].values <= k)
            x = w @ y
            u = w @ z
            assert np.array_equal(q.m0, x) and np.array_equal(q.m1, u)
            good = x * u > 0
            assert np.array_equal(q.eligible, good)
            # Solve two systems, with bundle still old and with bundle already new.
            change = (w * (z - y))[good][:, changed] * np.sign(x[good, None])
            low = np.minimum(
                w[good] * np.sign(x[good, None]) * y, w[good] * np.sign(x[good, None]) * z
            ).sum(1)
            assert np.array_equal(low, q.loc[good, "floor"])
            assert (
                good.sum() == r.eligible
                and (low <= 0).sum() == r.at_risk
                and (low < 0).sum() == r.strict_reversal
            )
            ok = q.loc[good]
            need = np.maximum(0, 1 - low)
            assert np.array_equal(ok.need, need)
            assert np.array_equal(ok.p, (change > 0).sum(1)) and np.array_equal(
                ok.n, (change < 0).sum(1)
            )
            mask = np.isin(ids, r.bundle.split())
            protected = low + np.minimum((change[:, mask] > 0).sum(1), (change[:, mask] < 0).sum(1))
            assert np.array_equal(ok.protected, protected) and (protected >= 1).all()
            if extended:
                links = []
                other = False
                for line, demand in zip(change, need):
                    if demand <= 0:
                        continue
                    if np.count_nonzero(line) == 2 and line.sum() == 0 and demand == 1:
                        links.append(tuple(sorted(ids[line != 0])))
                    else:
                        other = True
                check_components(links, r, not other)
                assert r.max_single_k_cost == 2 * need.max(initial=0)
                edges.extend(links)
                only = only and not other
            rows = []
            for sign, initial in [(1, abs(x[good])), (-1, abs(u[good]))]:
                for delta, m in zip(change * sign, initial):
                    loss = (delta < 0).astype(int)
                    demand = int(loss.sum() + 1 - m)
                    if demand > 0:
                        rows.append((loss, demand))
            check(rows, r, ids)
            allrows += rows
            counts += len(q)
        if extended:
            check_components(edges, j, only)
        check(allrows, j, ids)
    assert counts == len(cells)
    print(folder or "capita", counts, "cells,", len(p), "pairs,", len(d), "joint optima verified")


if __name__ == "__main__":
    verify("", "")
    verify("worker_", "worker")
    verify("", "extended")
