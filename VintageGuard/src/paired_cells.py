"""Hold lists, eligible cells and optionally signed endpoint margins fixed."""

from itertools import combinations
from audit import BASE, MODELS, save
from matched import load


def run():
    data = {"capita": load(""), "worker": load("worker_")}
    out = []
    for t in range(2020, 2024):
        ids = sorted(set(data["capita"][t]) & set(data["worker"][t]))
        for train in data:
            origin = data[train][t]
            ranks = {m: sorted(ids, key=lambda x: int(origin[x][m])) for m in MODELS}
            for v in range(t + 2, 2026):
                labels = [
                    {x: (int(g[t][x]["y" + str(v)]), int(g[t][x]["y" + str(v + 1)])) for x in ids}
                    for g in data.values()
                ]
                for a, b in combinations(MODELS, 2):
                    for k in range(1, len(ids)):
                        A, B = set(ranks[a][:k]), set(ranks[b][:k])
                        res = {}
                        for name, y in zip(data, labels):
                            m, n = (
                                sum(y[x][j] for x in A - B) - sum(y[x][j] for x in B - A)
                                for j in (0, 1)
                            )
                            if m * n <= 0:
                                break
                            h = sum(y[x][0] != y[x][1] for x in A ^ B)
                            res[name] = (m, n, h, int(h > abs(m) + abs(n)))
                        if len(res) != 2:
                            continue
                        c, w = res.values()
                        out.append(
                            dict(
                                train=train,
                                target=t,
                                old=v,
                                new=v + 1,
                                a=a,
                                b=b,
                                k=k,
                                c0=c[0],
                                c1=c[1],
                                cH=c[2],
                                cFlip=c[3],
                                w0=w[0],
                                w1=w[1],
                                wH=w[2],
                                wFlip=w[3],
                                common_leader=int(c[0] * w[0] > 0),
                                matched_margin=int(c[:2] == w[:2]),
                            )
                        )
    save(BASE / "results", "paired_cells", out)
    stats = []
    for start in (2020, 2021, 2022):
        for train in data:
            for subset in ("all", "common_leader", "matched_margin"):
                for window in ("all", "10-50"):
                    keep = [
                        r
                        for r in out
                        if r["train"] == train
                        and r["target"] >= start
                        and (subset == "all" or r[subset])
                        and (window == "all" or 10 <= r["k"] <= 50)
                    ]
                    stats.append(
                        dict(
                            train=train,
                            from_year=start,
                            subset=subset,
                            window=window,
                            n=len(keep),
                            capita=sum(r["cFlip"] for r in keep),
                            worker=sum(r["wFlip"] for r in keep),
                            both=sum(r["cFlip"] * r["wFlip"] for r in keep),
                            H_capita=sum(r["cH"] for r in keep),
                            H_worker=sum(r["wH"] for r in keep),
                        )
                    )
    save(BASE / "results", "paired_summary", stats)


if __name__ == "__main__":
    run()
