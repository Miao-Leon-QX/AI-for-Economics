"""Exact refresh certificates for two top-k lists. Standard library only."""

from fractions import Fraction
from functools import lru_cache
from itertools import combinations
from math import comb


def greedy(intervals, demand):
    """Minimum interval multicover. Keys are distinct row identifiers."""
    selected = set()
    for k, d in sorted(demand.items()):
        if d <= 0:
            continue
        active = {x for x, (l, r) in intervals.items() if l <= k < r}
        need = d - len(active & selected)
        if need <= 0:
            continue
        if len(active) < d:
            raise ValueError("Infeasible demand")
        selected.update(sorted(active - selected, key=lambda x: (-intervals[x][1], x))[:need])
    return selected


def risk(m, p, n):
    """Exact chance of touching zero under uniform relative update order."""
    if m <= 0 or m + p - n <= 0:
        return Fraction(1)
    if m > n:
        return Fraction(0)
    # Reflection at the first visit to zero, given a strictly positive endpoint.
    return Fraction(comb(p + n, n - m), comb(p + n, n))


def compare(a, b, old, new, ks):
    """Map row IDs to ranks and binary labels. Return records, optimal set, constraints."""
    if not a.keys() == b.keys() == old.keys() == new.keys():
        raise ValueError("Misaligned inputs")
    if not a or any(not isinstance(x, str) or x.split() != [x] for x in a):
        raise ValueError("Use nonempty row names without whitespace")
    if any(type(r) is not int for v in [a, b] for r in v.values()):
        raise ValueError("Expect integer ranks")
    if any(type(y) not in (int, bool) or y not in (0, 1) for y in [*old.values(), *new.values()]):
        raise ValueError("Expect binary")
    if any(sorted(v.values()) != list(range(1, len(a) + 1)) for v in [a, b]):
        raise ValueError("Expect permutations")
    spans = {1: {}, -1: {}}
    for x in a:
        delta = (new[x] - old[x]) * ((a[x] < b[x]) - (a[x] > b[x]))
        if delta:
            spans[delta][x] = (min(a[x], b[x]), max(a[x], b[x]))
    demand = {}
    records = []
    constraints = []
    for k in sorted(set(ks)):
        if type(k) is not int or k < 1 or k > len(a):
            raise ValueError("Invalid capacity")
        hits = [sum(y[x] for x in a if r[x] <= k) for y in [old, new] for r in [a, b]]
        m0 = hits[0] - hits[1]
        m1 = hits[2] - hits[3]
        row = dict(
            k=k,
            a_old=hits[0],
            b_old=hits[1],
            a_new=hits[2],
            b_new=hits[3],
            m0=m0,
            m1=m1,
            eligible=int(m0 * m1 > 0),
        )
        records.append(row)
        if not row["eligible"]:
            continue
        s = 1 if m0 > 0 else -1
        plus, minus = [{x for x, (l, r) in spans[q].items() if l <= k < r} for q in [s, -s]]
        p, n = len(plus), len(minus)
        assert abs(m1) == abs(m0) + p - n
        floor = abs(m0) - n
        d = max(0, 1 - floor)
        demand[k] = d
        if d:
            constraints.extend([(frozenset(u), d) for u in [plus, minus]])
        row.update(
            p=p,
            n=n,
            floor=floor,
            need=d,
            uniform_touch=float(risk(abs(m0), p, n)),
            uniform_flip=float(risk(abs(m0) + 1, p, n)),
            adverse=" ".join(sorted(minus)),
            favourable=" ".join(sorted(plus)),
        )
    bundle = greedy(spans[1], demand) | greedy(spans[-1], demand)
    for row in records:
        if not row["eligible"]:
            continue
        row["protected"] = row["floor"] + min(
            len(bundle & set(row[c].split())) for c in ["adverse", "favourable"]
        )
        assert row["protected"] >= 1
    return records, bundle, constraints


def satisfies(rows, constraints):
    return all(len(rows & s) >= d for s, d in constraints)


def joint_minimum(constraints):
    """Exact dashboard optimum by branching on an unsatisfied constraint.
    This handles different pairs sharing rows; greedy cannot be pooled."""

    def canonical(cs):
        dct = {}
        for s, d in cs:
            if d > len(s):
                raise ValueError("infeasible")
            if d > 0:
                dct[s] = max(d, dct.get(s, 0))
        return tuple(
            sorted(
                ((tuple(sorted(s)), d) for s, d in dct.items()),
                key=lambda v: (comb(len(v[0]), v[1]), v),
            )
        )

    @lru_cache(None)
    def solve(state):
        if not state:
            return ()
        s, d = state[0]
        best = None
        for group in combinations(s, d):
            chosen = set(group)
            sub = canonical(
                (frozenset(v) - chosen, h - len(chosen.intersection(v))) for v, h in state
            )
            candidate = tuple(sorted(group + solve(sub)))
            if best is None or (len(candidate), candidate) < (len(best), best):
                best = candidate
        return best

    constraints = list(constraints)
    ans = set(solve(canonical(constraints)))
    assert satisfies(ans, constraints)
    return ans
