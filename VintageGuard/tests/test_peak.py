"""Independent small-instance checks, including concrete rank permutations."""

from itertools import product
from pathlib import Path
import random, sys, unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from partition import make_instance, local, peak, analyze, inputs


def ring(n, h):
    hits = [f"H{i}" for i in range(h)]
    misses = [f"Z{i}" for i in range(h)]
    A = hits.copy()
    B = misses.copy()
    for j in range(n):
        i = (j + 1) % n
        A.extend([f"U{j}", f"F{i}", f"G{i}", f"R{j}", f"V{j}"])
        B.extend([f"V{j}", f"F{j}", f"G{j}", f"R{i}", f"U{j}"])
    A.extend(misses)
    B.extend(hits)
    assert len(set(A)) == len(set(B)) == len(A) == len(B) == 5 * n + 2 * h
    a, b = ({s: i + 1 for i, s in enumerate(q)} for q in (A, B))
    y = {s: int(s[0] in "HU") for s in A}
    z = {s: int(s[0] in "HUFRG") for s in A}
    return a, b, y, z


def partitions(x):
    if not x:
        yield []
        return
    for p in partitions(x[1:]):
        yield [[x[0]]] + p
        for i, g in enumerate(p):
            yield p[:i] + [[x[0]] + g] + p[i + 1 :]


def raw(args, requested=None):
    a, b, y, z = args
    cuts = []
    for k in requested or range(1, len(a)):

        def margin(w):
            return sum(((a[i] <= k) - (b[i] <= k)) * w[i] for i in y)

        m = margin(y)
        if m * margin(z) > 0:
            cuts.append(
                (
                    abs(m),
                    {
                        i: ((a[i] <= k) - (b[i] <= k)) * (z[i] - y[i]) * (1 if m > 0 else -1)
                        for i in y
                    },
                )
            )
    return cuts


def floor(cuts, p):
    return min(
        (m + sum(min(0, sum(d[x] for x in group)) for group in p) for m, d in cuts), default=1
    )


class TestPeak(unittest.TestCase):
    def test_constructed_lists(self):
        for n in range(3, 7):
            for h in range(1, 5):
                args = ring(n, h)
                cuts = raw(args)
                self.assertEqual(len(cuts), 5 * n + 2 * h - 1)
                for ties in [False, True]:
                    rows, _, bounds, arcs = make_instance(*args, ties=ties)
                    want = n if h + ties == 1 else (2 if h + ties < 4 else 1)
                    optimal, _ = peak(bounds, arcs)
                    self.assertEqual(max(map(len, optimal)), want)
                    self.assertGreaterEqual(
                        floor(cuts, [[rows[i] for i in g] for g in optimal]), 1 - int(ties)
                    )
                    if h == 1 and not ties:
                        w, f = local(bounds, arcs)
                        self.assertEqual(set(map(len, w.values())), {2})
                        self.assertEqual(set(map(len, f.values())), {1})
            a, b, y, z = ring(n, 1)
            for pick in product("FG", repeat=n):
                groups = [[s + str(i), "R" + str(i)] for i, s in enumerate(pick)]
                groups.append([("F" if s == "G" else "G") + str(i) for i, s in enumerate(pick)])
                # Directly score every non-final prefix for every visible subset.
                for mask in product([0, 1], repeat=n + 1):
                    new = {x for i, g in enumerate(groups) if mask[i] for x in g}
                    w = {x: (z[x] if x in new else y[x]) for x in y}
                    margin = 0
                    for k, (u, v) in enumerate(zip(sorted(a, key=a.get), sorted(b, key=b.get)), 1):
                        margin += w[u] - w[v]
                        if k < len(a):
                            self.assertGreater(margin, 0)
                    self.assertEqual(margin, 0)

    def test_every_partition(self):
        rng = random.Random(71328)
        for rep in range(120):
            n = rng.randint(3, 9)
            ids = list(range(n))
            a, b = (dict(zip(ids, rng.sample(range(1, n + 1), n))) for _ in range(2))
            y = {i: rng.randrange(2) for i in ids}
            z = y.copy()
            changed = sorted(rng.sample(ids, rng.randint(0, min(n, 7))))
            for x in changed:
                z[x] = 1 - y[x]
            ks = list(range(1, n, 1 + rep % 2))
            cuts = raw((a, b, y, z), ks)
            for ties in (False, True):
                best = n + 1
                mins = {i: n + 1 for i in changed}
                forced = {i: set(changed) for i in changed}
                for p in partitions(changed):
                    if floor(cuts, p) < 1 - int(ties):
                        continue
                    best = min(best, max(map(len, p), default=0))
                    for group in p:
                        for i in group:
                            mins[i] = min(mins[i], len(group))
                            forced[i] &= set(group)
                names, _, bounds, arcs = make_instance(a, b, y, z, ks, ties)
                w, f = local(bounds, arcs)
                plan, _ = peak(bounds, arcs)
                self.assertEqual(best, max(map(len, plan), default=0))
                for i, x in enumerate(names):
                    self.assertEqual(mins[x], len(w[i]))
                    self.assertEqual(forced[x], {names[j] for j in f[i]})

    def test_case(self):
        x = next(
            args
            for r, args in inputs()
            if r["series"] == "worker"
            and r["design"] == "forecast"
            and r["target"] == "2020"
            and r["a"] == "forest"
            and r["b"] == "mean5"
        )
        for ties, expected in [(False, (1, 2, 3)), (True, (1, 1, 2))]:
            r, _ = analyze(*x, ties=ties)
            self.assertEqual((r["largest_forced"], r["largest_local"], r["peak"]), expected)
