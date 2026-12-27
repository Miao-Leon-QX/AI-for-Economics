"""Common-area, common-ranking comparison of the extended outcomes."""

from itertools import combinations
from extended_audit import load, DEST, MODELS, save


def run():
    data = load("scored")
    rows = []
    for design, start in [("forecast", 2014), ("nowcast", 2018)]:
        for year in range(start, 2024):
            panels = [data[design, what, year] for what in ("capita", "worker")]
            ids = sorted(panels[0].keys() & panels[1].keys())
            for train, ranks in zip(("capita", "worker"), panels):
                ordered = {m: sorted(ids, key=lambda x: ranks[x][m]) for m in MODELS}
                for a, b in combinations(MODELS, 2):
                    A = set()
                    B = set()
                    for k in range(1, len(ids)):
                        A.add(ordered[a][k - 1])
                        B.add(ordered[b][k - 1])
                        result = []
                        for panel in panels:
                            u, v = (
                                sum(panel[x][c] for x in A - B) - sum(panel[x][c] for x in B - A)
                                for c in ("y_old", "y_new")
                            )
                            if u * v <= 0:
                                break
                            orient = 1 if u > 0 else -1
                            # Direct rowwise lower envelope, recomputed on restricted ranks.
                            low = sum(
                                min(q * panel[x]["y_old"], q * panel[x]["y_new"])
                                for x in A ^ B
                                for q in [orient * (1 if x in A else -1)]
                            )
                            h = sum(panel[x]["y_old"] != panel[x]["y_new"] for x in A ^ B)
                            assert 2 * low == abs(u) + abs(v) - h
                            result.append((u, v, low))
                        if len(result) != 2:
                            continue
                        c, w = result
                        rows.append(
                            dict(
                                design=design,
                                target=year,
                                train=train,
                                n_areas=len(ids),
                                a=a,
                                b=b,
                                k=k,
                                c0=c[0],
                                c1=c[1],
                                w0=w[0],
                                w1=w[1],
                                floor_capita=c[2],
                                floor_worker=w[2],
                                matched_margin=int(c[:2] == w[:2]),
                            )
                        )
    save(DEST, "paired_cells", rows)
    out = []
    for design, start in [("forecast", 2014), ("forecast", 2017), ("nowcast", 2018)]:
        for train in ("capita", "worker"):
            for match in (0, 1):
                for window in ("all", "10-50"):
                    q = [
                        r
                        for r in rows
                        if r["design"] == design
                        and r["target"] >= start
                        and r["train"] == train
                        and r["matched_margin"] >= match
                        and (window == "all" or 10 <= r["k"] <= 50)
                    ]
                    years = sorted({r["target"] for r in q})

                    def count(what, yy=None):
                        return sum(
                            r["floor_" + what] < 0 for r in q if yy is None or r["target"] == yy
                        )

                    out.append(
                        dict(
                            design=design,
                            start=start,
                            end=2023,
                            train=train,
                            exact_match=match,
                            window=window,
                            cells=len(q),
                            capita=count("capita"),
                            worker=count("worker"),
                            years=len(years),
                            more_worker=sum(count("worker", y) > count("capita", y) for y in years),
                            more_capita=sum(count("worker", y) < count("capita", y) for y in years),
                        )
                    )
    save(DEST, "paired_summary", out)


if __name__ == "__main__":
    run()
