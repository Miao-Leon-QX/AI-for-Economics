"""Ten pre-target forecasts and a separate six-year target-year UN replay."""

import argparse, json, csv
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import roc_auc_score
from extract import BASE, PANEL, MANIFEST, digest, fetch
from wdi import SOURCES, OUT
from train import features, rank, MODELS
from audit import save

DEST = BASE / "results" / "extended"


def sdg(what):
    source = PANEL.with_name("un_worker.csv") if what == "worker" else PANEL
    if (
        digest(source)
        != json.loads(MANIFEST.read_text())["worker_hash" if what == "worker" else "panel_hash"]
    ):
        raise ValueError("SDG hash mismatch")
    df = pd.read_csv(source)
    return {
        v: g.pivot(index="iso3", columns="year", values="growth_pct").sort_index()
        for v, g in df.groupby("vintage")
    }


def inputs(cache):
    meta = json.loads(SOURCES.read_text())
    if digest(OUT) != meta["panel_hash"]:
        raise ValueError("World Bank hash mismatch")
    raw = pd.read_csv(OUT)
    area = pd.read_csv(BASE / "data" / "areas.csv").set_index("m49")["iso3"]
    histories = {}
    for item in meta["un_2018_mirror"]:
        data = pd.read_csv(fetch(item, cache))
        data["iso3"] = data.geo_area.map(area)
        histories[item["series"]] = (
            data.dropna(subset=["iso3"])
            .pivot(index="iso3", columns="year", values=data.columns[2])
            .sort_index()
        )
    return raw, histories


def predictions(orig, t, lag, seed=1701):
    """This function cannot see the later scoring snapshots."""
    if orig.columns.max() != t - lag:
        raise ValueError("Unexpected cutoff")
    # Same method as v0.1.0 with five annual observations ending s-lag.
    x = lambda s: features(orig, s - (lag - 3))
    fit = pd.concat(
        [x(s).assign(y=orig[s]) for s in range(2004 + lag, t - lag + 1)], ignore_index=True
    ).dropna()
    y = (fit.pop("y") < 0).astype(int)
    test = x(t)
    forest = RandomForestClassifier(
        n_estimators=300, min_samples_leaf=25, max_features="sqrt", random_state=seed, n_jobs=1
    )
    logit = make_pipeline(StandardScaler(), LogisticRegression(C=1, max_iter=2000, tol=1e-9))
    scores = pd.DataFrame(
        {
            "forest": forest.fit(fit, y).predict_proba(test)[:, 1],
            "logit": logit.fit(fit, y).predict_proba(test)[:, 1],
            "mean5": -test[5],
            "last": -test[4],
        },
        index=test.index,
    )
    if scores.isna().any().any() or y.nunique() != 2:
        raise ValueError("Invalid fit")
    return scores.apply(rank), len(y)


def check_labels():
    """Rejoin the frozen rank universe to each source series without using the pivot code."""
    for what in ("capita", "worker"):
        panel = PANEL.with_name("un_worker.csv") if what == "worker" else PANEL
        with panel.open() as fp:
            flags = {
                (int(r["vintage"]), int(r["year"]), r["iso3"]): int(float(r["growth_pct"]) < 0)
                for r in csv.DictReader(fp)
            }
        with (BASE / "data" / "extended_frozen.csv").open() as fp:
            expected = {}
            for r in csv.DictReader(fp):
                if r["series"] != what:
                    continue
                t = int(r["target"])
                x = r["iso3"]
                v = max(2019, t + 2)
                values = tuple(flags.get((i, t, x)) for i in (v, v + 1))
                if None not in values:
                    expected[r["design"], t, x] = values
        with (BASE / "data" / "extended_scored.csv").open() as fp:
            written = {
                (r["design"], int(r["target"]), r["iso3"]): (int(r["y_old"]), int(r["y_new"]))
                for r in csv.DictReader(fp)
                if r["series"] == what
            }
        if expected != written:
            raise ValueError("Independent UN label rejoin failed")
        print(what, len(expected), "scoring rows rechecked from source")


def fit_all(cache):
    DEST.mkdir(parents=True, exist_ok=True)
    raw, mirror = inputs(cache)
    frozen = []
    scored = []
    stats = []
    perf = []
    for what in ("capita", "worker"):
        un = sdg(what)
        for design, start, lag in [("forecast", 2014, 4), ("nowcast", 2018, 3)]:
            for t in range(start, 2024):
                if design == "forecast":
                    origin = t - 1
                    src = (
                        raw[(raw.vintage == origin) & (raw.series == what)]
                        .pivot(index="iso3", columns="year", values="growth_pct")
                        .sort_index()
                    )
                else:
                    origin = t
                    src = mirror[what] if t == 2018 else un[t]
                if src.columns.max() >= t:
                    raise ValueError("Target already available at origin")
                before = src.loc[:, : t - lag]
                ranks, n = predictions(before, t, lag)
                ids = dict(design=design, series=what, target=t)
                frozen.extend([dict(**ids, **r) for r in ranks.reset_index().to_dict("records")])
                old = max(2019, t + 2)
                # Keep the first two annual scoring snapshots. No conditioning on later coverage.
                actual = (
                    pd.DataFrame({v: un[v][t] for v in (old, old + 1)})
                    .reindex(ranks.index)
                    .dropna()
                )
                common = ranks.loc[actual.index].rank(method="first", ascending=True).astype(int)
                labels = (actual < 0).astype(int)
                stats.append(
                    dict(
                        **ids,
                        origin=origin,
                        last_input=t - lag,
                        fit_start=2004 + lag,
                        fit_end=t - lag,
                        n_fit=n,
                        n_frozen=len(ranks),
                        n_scored=len(common),
                        old=old,
                        new=old + 1,
                        excluded=" ".join(sorted(set(ranks.index) - set(common.index)))
                    )
                )
                for x, row in common.iterrows():
                    scored.append(
                        dict(
                            **ids,
                            iso3=x,
                            **row.to_dict(),
                            old=old,
                            new=old + 1,
                            y_old=int(labels.loc[x, old]),
                            y_new=int(labels.loc[x, old + 1])
                        )
                    )
                for m in MODELS:
                    for v in labels.columns:
                        perf.append(
                            dict(
                                **ids,
                                model=m,
                                vintage=v,
                                n=len(labels),
                                events=int(labels[v].sum()),
                                auc=round(roc_auc_score(labels[v], -common[m]), 8),
                                hits20=int(labels.loc[common[m] <= 20, v].sum()),
                                hits50=int(labels.loc[common[m] <= 50, v].sum())
                            )
                        )
                print(design, what, t, n, len(ranks), len(common), flush=True)
    save(BASE / "data", "extended_frozen", frozen)
    save(BASE / "data", "extended_scored", scored)
    check_labels()
    save(DEST, "origins", stats)
    save(DEST, "performance", perf)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cache", type=Path, default=BASE / "local" / "archives")
    fit_all(p.parse_args().cache)
