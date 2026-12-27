"""Independent matrix and disjoint-set checks. No graph routines are imported."""

from pathlib import Path
from collections import defaultdict, Counter
from itertools import combinations
import csv
import numpy as np
from scipy.optimize import Bounds, LinearConstraint, linprog, milp
from scipy.sparse import csc_matrix, vstack

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/peak"
counts = Counter()


def read(p):
    with p.open() as f:
        return list(csv.DictReader(f))


def direct(records, r):
    a = sorted(records, key=lambda row: row["iso3"])

    def field(k):
        return np.array([int(q[k]) for q in a], dtype=np.int32)

    k = np.arange(1, len(a))[:, None]
    effect = (field(r["a"]) <= k).astype(int) - (field(r["b"]) <= k).astype(int)
    y, z = field("y_old"), field("y_new")
    old, new = effect @ y, effect @ z
    good = old * new > 0
    delta = (effect * (z - y))[good][:, y != z] * np.sign(old[good, None])
    labels = [q["iso3"] for q in a if q["y_old"] != q["y_new"]]
    return labels, delta, np.abs(old[good]), np.abs(new[good])


def impossible_smaller(D, demand, limit):
    """Set packing over every possible nontrivial batch up to the limit.
    Unused rows are singleton batches. Infeasibility proves a lower bound.
    """
    n = D.shape[1]
    if limit <= 0:
        assert n > 0
        counts["nonempty"] += 1
        return
    assert (demand > 0).any()
    if limit == 1:
        counts["singleton failure"] += 1
        return
    E = np.unique(np.column_stack((D, demand))[demand > 0], axis=0)
    E, req = E[:, :-1], E[:, -1]
    matrix = []
    for size in range(2, limit + 1):
        indices = np.array(list(combinations(range(n), size)))
        B = np.zeros((len(indices), n), dtype=np.int8)
        B[np.arange(len(indices))[:, None], indices] = 1
        # int32 avoids overflow for larger caps.
        gain = np.minimum(B @ (E > 0).astype(np.int32).T, B @ (E < 0).astype(np.int32).T)
        keep = gain.max(axis=1) > 0
        if keep.any():
            matrix.append(csc_matrix(np.hstack((-B[keep], gain[keep]))))
    if matrix:
        M = vstack(matrix, format="csc").T
        result = milp(
            np.zeros(M.shape[1]),
            integrality=1,
            bounds=Bounds(0, 1),
            constraints=LinearConstraint(M, np.r_[-np.ones(n), req], np.inf),
        )
        assert result.status == 2, result.message
        counts["infeasible binary program"] += 1
    else:
        counts["no useful group"] += 1


def check_local(r, ws, labels, D, old, new, h):
    n = len(labels)
    assert sorted(w["iso3"] for w in ws) == labels
    # A split S and its complement works iff h-old <= D S <= new-h.
    A = np.vstack((D, -D))
    b = np.r_[new - h, old - h]

    def lp(i, exclude=None):
        bounds = [(0, 1)] * n
        bounds[i] = (1, 1)
        if exclude is not None:
            bounds[exclude] = (0, 0)
        return linprog(np.ones(n), A, b, bounds=bounds, method="highs")

    for w in ws:
        i = labels.index(w["iso3"])
        S = [labels.index(x) for x in w["witness"].split()]
        F = [labels.index(x) for x in w["always_together"].split()]
        assert len(S) == len(set(S)) == int(w["minimum"]) and i in F and set(F) <= set(S)
        assert (A[:, S].sum(axis=1) <= b).all()
        if len(S) > 1:
            assert np.any(A[:, i] > b)
        if len(S) > 2:
            q = lp(i)
            assert q.success and q.fun >= len(S) - 1e-6
            counts["LP size bound"] += 1
        for j in set(S) - {i}:
            q = lp(i, j)
            if j in F:
                assert q.status == 2
            else:
                # The rounded solution itself must be a valid split.
                assert q.success
                pick = np.rint(q.x).astype(int)
                assert pick[i] == 1 and pick[j] == 0 and (A @ pick <= b).all()
            counts["LP partner checks"] += 1
    assert int(r["largest_forced"]) == max(len(w["always_together"].split()) for w in ws)
    assert int(r["largest_local"]) == max(int(w["minimum"]) for w in ws)


def run():
    panel = defaultdict(list)
    local = defaultdict(list)
    key = lambda r: tuple(r[k] for k in ["design", "series", "target"])
    full = lambda r: key(r) + (r["a"], r["b"], r["rule"])
    for r in read(ROOT / "data/extended_scored.csv"):
        panel[key(r)].append(r)
    for w in read(OUT / "rows.csv"):
        local[full(w)].append(w)
    pairs = read(OUT / "pairs.csv")
    assert len(set(map(full, pairs))) == len(pairs) == 384
    for j, r in enumerate(pairs):
        names, D, old, new = direct(panel[key(r)], r)
        h = int(r["rule"] == "strict")
        assert D.shape == (int(r["eligible"]), int(r["changed"]))
        plan = [[names.index(s) for s in g.split()] for g in r["batches"].split(" | ")]
        assert sorted(x for g in plan for x in g) == list(range(len(names))) and all(plan)
        size = max(map(len, plan))
        assert size == int(r["peak"])
        floor = old + sum(np.minimum(0, D[:, g].sum(axis=1)) for g in plan)
        assert (floor >= h).all()
        impossible_smaller(D, h - old + (D < 0).sum(axis=1), size - 1)
        check_local(r, local[full(r)], names, D, old, new, h)
        if j % 64 == 63:
            print("Independent checks:", j + 1, dict(counts), flush=True)


if __name__ == "__main__":
    run()
