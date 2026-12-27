"""Check the finite premises of the two certificates by integer arithmetic.

Five witness plans were found by set packing. This replay reads them as
candidate solutions only. It verifies the lower bounds and every plan.
"""

import csv
from audit import BASE, save
from partition import inputs, OUT


def run():
    [(key, args)] = [
        (r, args)
        for r, args in inputs()
        if [r[k] for k in ("design", "series", "target", "a", "b")]
        == ["forecast", "worker", "2020", "forest", "mean5"]
    ]
    A, B, y, z = args
    changes = {x for x in y if y[x] != z[x]}
    assert len(changes) == 36 and (key["old"], key["new"]) == ("2022", "2023")
    data = {}
    cuts = []
    for k in range(1, len(A)):

        def hits(rank, values):
            return sum(values[x] for x in rank if rank[x] <= k)

        a, b, c, d = [hits(r, v) for v in (y, z) for r in (A, B)]
        old, new = a - b, c - d
        if old * new <= 0:
            continue
        delta = {x: ((A[x] <= k) - (B[x] <= k)) * (z[x] - y[x]) for x in changes}
        P = {x for x in delta if delta[x] == 1}
        N = {x for x in delta if delta[x] == -1}
        floor = abs(old) - (len(N) if old > 0 else len(P))
        need = max(0, 1 - floor)
        data[k] = P, N, need
        cuts.append(
            dict(
                k=k,
                forest_old=a,
                mean5_old=b,
                forest_new=c,
                mean5_new=d,
                old=old,
                new=new,
                raw_plus=" ".join(sorted(P)),
                raw_minus=" ".join(sorted(N)),
                unbatched_floor=floor,
                required=need,
            )
        )
    assert len(data) == 90
    # With pairs only, each cancellation needs a distinct member of P1 | P2.
    p1, n1, d1 = data[44]
    p2, n2, d2 = data[152]
    union = p1 | p2
    assert not n1 & n2 and not union & (n1 | n2) and (d1, d2, len(union)) == (3, 3, 5)
    # Two anchors (44 and 147) among the five selected cuts.
    ks = [44, 91, 114, 147, 158]
    assert [data[k][2] for k in ks] == [3, 6, 9, 5, 2]
    P = set.union(*(data[k][0] for k in ks))
    N = set.union(*(data[k][1] for k in ks))
    assert not P & N and len(P) == 13
    assert all(len(data[k][0]) == data[k][2] for k in ks)
    assert len(data[44][1] & data[114][1]) == 2
    anchors = [44, 147]
    overlap = data[44][1] & data[147][1]
    weights = []
    for x in sorted(changes):
        # The highest residual multiplicity after deleting either anchor.
        t = max(0, max(sum(x in data[k][0] for k in ks if k != j) for j in anchors) - 1)
        weights.append(
            dict(
                iso3=x,
                positive_extra=t,
                negative_overlap=int(x in overlap),
                **{"sign_" + str(k): int(x in data[k][0]) - int(x in data[k][1]) for k in ks}
            )
        )
    assert sum(r["positive_extra"] for r in weights) == 10 and len(overlap) == 1
    with (BASE / "data/worker_plans.csv").open() as f:
        plans = list(csv.DictReader(f))
    assert [int(r["triple_limit"]) for r in plans] == list(range(1, 6))
    result = []
    for r in plans:
        t = int(r["triple_limit"])
        groups = [g.split() for g in r["coordinated_batches"].split(" | ")]
        flat = [i for g in groups for i in g]
        assert len(flat) == len(set(flat)) and set(flat) <= changes
        assert all(len(g) in (2, 3) for g in groups)
        assert sum(len(g) == 3 for g in groups) == t
        remaining = sorted(changes - set(flat))
        groups.extend([[i] for i in remaining])
        assert len(groups) == 22 and len(flat) == max(23, 28 - t)
        # Exact worst lead over all subsets of these batches, at every cut.
        floors = []
        for row in cuts:
            p, n, required = data[row["k"]]
            gain = sum(min(len(p.intersection(g)), len(n.intersection(g))) for g in groups)
            assert gain >= required
            floor = row["unbatched_floor"] + gain
            row["floor_t" + str(t)] = floor
            floors.append(floor)
        assert min(floors) >= 1
        result.append(
            dict(
                triple_limit=t,
                minimum_rows=len(flat),
                triples=t,
                pairs=(len(flat) - 3 * t) // 2,
                singletons=len(remaining),
                all_batches=len(groups),
                worst_lead=min(floors),
                plan=" | ".join(" ".join(g) for g in groups),
            )
        )
    OUT.mkdir(parents=True, exist_ok=True)
    for name, rs in [
        ("worker_cuts", cuts),
        ("worker_weights", weights),
        ("worker_frontier", result),
    ]:
        save(OUT, name, rs)
    print(
        "Verified two lower bounds and five frontier witnesses across all 90 eligible capacities."
    )


if __name__ == "__main__":
    run()
