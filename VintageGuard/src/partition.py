"""Batch-size audit of a fixed pair of rankings. No solver dependency."""

from bisect import bisect_left
from collections import defaultdict, deque
from functools import lru_cache
from audit import BASE, save
import csv


def inputs():
    groups = defaultdict(list)
    with (BASE / "data/extended_scored.csv").open() as f:
        for r in csv.DictReader(f):
            groups[r["design"], r["series"], r["target"]].append(r)
    with (BASE / "results/extended/pairs.csv").open() as f:
        for r in csv.DictReader(f):
            g = groups[r["design"], r["series"], r["target"]]
            yield r, tuple(
                {a["iso3"]: int(a[k]) for a in g} for k in (r["a"], r["b"], "y_old", "y_new")
            )


def make_instance(a, b, y, z, ks=None, ties=False):
    if not a.keys() == b.keys() == y.keys() == z.keys():
        raise ValueError("Unmatched keys")
    n = len(a)
    for rank in [a, b]:
        if sorted(rank.values()) != list(range(1, n + 1)):
            raise ValueError("Invalid ranks")
    if any(t not in [0, 1] for t in list(y.values()) + list(z.values())):
        raise ValueError("Binary outcomes only")
    tests = sorted(set(range(1, n) if ks is None else ks))
    if any(not 1 <= k < n for k in tests):
        raise ValueError("Invalid capacity")
    A = sorted(a, key=a.get)
    B = sorted(b, key=b.get)
    rows = sorted(x for x in a if y[x] != z[x])

    def margin(t):
        m = 0
        out = []
        for i, j in zip(A, B):
            m += t[i] - t[j]
            out.append(m)
        return out

    m0, m1 = map(margin, (y, z))
    bounds = []
    order = []
    for k in tests:
        x, w = m0[k - 1], m1[k - 1]
        if x * w <= 0:
            continue
        # Raw A minus B. A split into S and its complement is safe exactly
        # when the change due to S lies within [-minus, plus].
        minus, plus = (x - 1, w - 1) if x > 0 else (-w - 1, -x - 1)
        order.append(k)
        bounds.append((minus + int(ties), plus + int(ties)))
    arcs = []
    for x in rows:
        u, v = bisect_left(order, a[x]), bisect_left(order, b[x])
        arcs.append((u, v) if z[x] > y[x] else (v, u))
    return rows, order, tuple(bounds), tuple(arcs)


def cross(arc, k):
    return int(arc[0] <= k) - int(arc[1] <= k)


def adjacency(bounds, arcs, remaining):
    adj = [[] for _ in range(len(bounds) + 1)]
    for i, (minus, plus) in enumerate(bounds):
        if plus:
            adj[i + 1].append((i, -1))
        if minus:
            adj[i].append((i + 1, -1))
    for i in remaining:
        u, v = arcs[i]
        adj[u].append((v, i))
    return adj


def shortest(adj, arc, exclude=-2):
    # BFS with 0/1 arc costs. One row arc of cost 1 is already prescribed.
    u, v = arc
    if u == v:
        return ()
    dist = {v: 0}
    par = {}
    q = deque([v])
    while q:
        x = q.popleft()
        if x == u:
            path = []
            while x != v:
                x, index = par[x]
                if index >= 0:
                    path.append(index)
            return tuple(reversed(path))
        for y, index in adj[x]:
            if index == exclude:
                continue
            cost = int(index >= 0)
            d = dist[x] + cost
            if y not in dist or d < dist[y]:
                par[y] = x, index
                dist[y] = d
                if cost:
                    q.append(y)
                else:
                    q.appendleft(y)
    return None


def local(bounds, arcs):
    rem = tuple(range(len(arcs)))
    adj = adjacency(bounds, arcs, rem)
    witnesses = {}
    forced = {}
    for i, e in enumerate(arcs):
        p = shortest(adj, e)
        if p is None:
            raise AssertionError("Full update must be feasible")
        witnesses[i] = tuple(sorted((i,) + p))
        # Only rows on a known cycle can be compulsory partners.
        forced[i] = tuple(sorted([i] + [j for j in p if shortest(adj, e, j) is None]))
    assert all(forced[j] == part for i, part in forced.items() for j in part)
    return witnesses, forced


def fits(bounds, arcs, groups):
    for k, (m, p) in enumerate(bounds):
        diff = [sum(cross(arcs[x], k) for x in g) for g in groups]
        if sum(max(0, -d) for d in diff) > m or sum(max(0, d) for d in diff) > p:
            return False
    return True


def cycles(adj, arc, limit):
    # Enumerate simple return paths. No step can use the prescribed arc.
    u, v = arc
    if u == v:
        yield ()
        return

    def walk(x, visited, chosen):
        for y, ix in adj[x]:
            if y in visited or (ix >= 0 and len(chosen) >= limit - 1):
                continue
            step = chosen + (ix,) if ix >= 0 else chosen
            if y == u:
                yield step
            else:
                yield from walk(y, visited | {y}, step)

    yield from walk(v, {v}, ())


def peak(bounds, arcs, lower=1, cap=None):
    """Smallest maximum batch, including singletons. Empty instance has peak zero."""
    if not arcs:
        return (), 0
    rem = tuple(range(len(arcs)))
    counts = 0

    @lru_cache(None)
    def solve(rem, slack, K):
        nonlocal counts
        counts += 1
        if not rem:
            return ()
        if len(rem) <= K:
            return (rem,)
        adj = adjacency(slack, arcs, rem)
        hard = None
        width = 0
        for i in rem:
            path = shortest(adj, arcs[i])
            if path is None or 1 + len(path) > K:
                return None
            if len(path) + 1 > width:
                hard = i
                width = len(path) + 1
        # A simple cycle uses a spine edge in at most one direction.
        for path in cycles(adj, arcs[hard], K):
            group = tuple(sorted((hard,) + path))
            delta = [0] * (len(slack) + 1)
            for j in group:
                u, v = arcs[j]
                delta[u] += 1
                delta[v] -= 1
            new = []
            d = 0
            for k, (m, p) in enumerate(slack):
                d += delta[k]
                assert -m <= d <= p
                new.append((m + min(0, d), p - max(0, d)))
            tail = tuple(i for i in rem if i not in group)
            plan = solve(tail, tuple(new), K)
            if plan is not None:
                return (group,) + plan
        return None

    for size in range(max(1, lower), 1 + (cap if cap is not None else len(arcs))):
        ans = solve(rem, bounds, size)
        if ans is not None:
            assert fits(bounds, arcs, ans)
            assert sorted(i for batch in ans for i in batch) == list(rem)
            return ans, counts
    return None, counts


KEYS = ("design", "series", "target", "old", "new", "a", "b")
OUT = BASE / "results" / "peak"


def analyze(a, b, y, z, ks=None, ties=False):
    labels, order, bounds, arcs = make_instance(a, b, y, z, ks, ties)
    witness, must = local(bounds, arcs)
    largest = max(map(len, witness.values()), default=0)
    forced = max(map(len, must.values()), default=0)
    plan, _ = peak(bounds, arcs, largest)
    size = max(map(len, plan), default=0)
    assert forced <= largest <= size

    def ids(g):
        return " ".join(labels[i] for i in g)

    rowdata = [
        dict(iso3=x, minimum=len(witness[i]), witness=ids(witness[i]), always_together=ids(must[i]))
        for i, x in enumerate(labels)
    ]
    summary = dict(
        changed=len(labels),
        eligible=len(order),
        largest_forced=forced,
        largest_local=largest,
        peak=size,
        excess=size - largest,
        batches=" | ".join(map(ids, plan)),
    )
    return summary, rowdata


def run():
    OUT.mkdir(parents=True, exist_ok=True)
    rows = []
    pairs = []
    summary = []
    for r, args in inputs():
        key = {k: r[k] for k in KEYS}
        for ties in (False, True):
            tag = dict(**key, rule="ties" if ties else "strict")
            info, detail = analyze(*args, ties=ties)
            assert info["eligible"] == int(r["eligible"])
            pairs.append(dict(**tag, **info))
            rows.extend(dict(**tag, **q) for q in detail)
    for name, design, first in [
        ("forecast_10", "forecast", 2014),
        ("forecast_fixed_7", "forecast", 2017),
        ("nowcast_6", "nowcast", 2018),
    ]:
        for series in ["all", "capita", "worker"]:
            subset = [
                r
                for r in pairs
                if r["design"] == design
                and int(r["target"]) >= first
                and (series == "all" or r["series"] == series)
            ]
            strict, relaxed = subset[::2], subset[1::2]
            assert len(strict) == len(relaxed) > 0 and all(
                a["peak"] >= b["peak"] for a, b in zip(strict, relaxed)
            )
            for sample in [strict, relaxed]:
                summary.append(
                    dict(
                        scope=name,
                        series=series,
                        rule=sample[0]["rule"],
                        n=len(sample),
                        **{"peak_" + str(j): sum(r["peak"] == j for r in sample) for j in range(7)},
                        over_two=sum(r["peak"] > 2 for r in sample),
                        over_local=sum(r["excess"] > 0 for r in sample),
                        peak_falls_if_ties=sum(
                            a["peak"] > b["peak"] for a, b in zip(strict, relaxed)
                        )
                    )
                )
                assert max(r["peak"] for r in sample) <= 6
    for name, table in [("pairs", pairs), ("rows", rows), ("summary", summary)]:
        save(OUT, name, table)
    print("Peak audit:", len(pairs), "plans,", len(rows), "local witnesses.")


if __name__ == "__main__":
    run()
