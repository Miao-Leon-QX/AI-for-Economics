"""Recreate the frozen screening lists. No outcome date enters a feature vector."""

from pathlib import Path
import argparse
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import roc_auc_score, average_precision_score
from extract import BASE, PANEL, digest, MANIFEST
import json

MODELS = ("forest", "logit", "mean5", "last")
TARGETS = (2020, 2021, 2022, 2023)
CUTS = (0, 2)


def features(panel, t):
    # Same cutoff for both series. Discard values later than t-3.
    w = panel.reindex(columns=range(t - 7, t - 2)).dropna()
    h = w.to_numpy()
    m = h.mean(1)
    v = np.column_stack(
        [
            h,
            m,
            h.std(axis=1),
            h.min(1),
            h.max(1),
            h[:, -1] - h[:, 0],
            (h < 0).mean(1),
            h[:, -1] - np.median(h[:, -1]),
            m - np.median(m),
        ]
    )
    return pd.DataFrame(v, index=w.index)


def rank(scores):
    # Stable across platforms for tiny differences. ISO3 ascending breaks ties.
    return scores.round(10).rank(ascending=False, method="first").astype(int)


def train(worker=False):
    panel = PANEL.with_name("un_worker.csv") if worker else PANEL
    prefix = "worker_" if worker else ""
    if digest(panel) != json.loads(MANIFEST.read_text())["worker_hash" if worker else "panel_hash"]:
        raise ValueError("Use the pinned panel")
    raw = pd.read_csv(panel)
    panels = {
        v: g.pivot(index="iso3", columns="year", values="growth_pct").sort_index()
        for v, g in raw.groupby("vintage")
    }
    pred = []
    stats = []
    for t in TARGETS:
        orig = panels[t - 1].loc[:, : t - 3]
        assert orig.columns.max() == t - 3 and t not in orig
        z = []
        for s in range(2007, t - 2):
            x = features(orig, s)
            x["response"] = orig[s]
            z.append(x.dropna())
        data = pd.concat(z, ignore_index=True)
        y = data.pop("response")
        test = features(orig, t)
        obs = pd.DataFrame({f"g{v}": panels[v][t] for v in range(t + 2, 2027)}).reindex(test.index)
        if worker:
            obs = obs.dropna()
            test = test.loc[obs.index]
        if not obs.notna().all().all():
            raise ValueError("Missing evaluation outcome")
        for tau in ((0,) if worker else CUTS):
            target = (y < tau).astype(int)
            forest = RandomForestClassifier(
                n_estimators=300,
                min_samples_leaf=25,
                max_features="sqrt",
                random_state=1701,
                n_jobs=1,
            )
            logit = make_pipeline(
                StandardScaler(), LogisticRegression(C=1.0, max_iter=2000, tol=1e-9)
            )
            scores = {
                "forest": forest.fit(data, target).predict_proba(test)[:, 1],
                "logit": logit.fit(data, target).predict_proba(test)[:, 1],
                "mean5": -test[5],
                "last": -test[4],
            }
            out = pd.DataFrame(index=test.index)
            out["target"] = t
            out["threshold"] = tau
            for model, values in scores.items():
                v = pd.Series(values, index=test.index)
                out[model] = rank(v)
                for col in obs:
                    flag = (obs[col] < tau).astype(int)
                    out["y" + col[1:]] = flag
                    stats.append(
                        dict(
                            target=t,
                            threshold=tau,
                            origin=t - 1,
                            train_from=2007,
                            train_until=t - 3,
                            n_fit=len(y),
                            n_areas=len(test),
                            n_origin=len(orig),
                            vintage=int(col[1:]),
                            model=model,
                            events=int(flag.sum()),
                            auc=roc_auc_score(flag, -out[model]),
                            ap=average_precision_score(flag, -out[model]),
                            hits20=int(flag[out[model] <= 20].sum()),
                            hits50=int(flag[out[model] <= 50].sum()),
                        )
                    )
            pred.append(out.reset_index())
    rows = pd.concat(pred, ignore_index=True)
    for c in rows.columns:
        if c.startswith("y"):
            rows[c] = rows[c].astype("Int64")
    rows.to_csv(BASE / "data" / (prefix + "rank_panel.csv"), index=False)
    pd.DataFrame(stats).to_csv(
        BASE / "results" / (prefix + "model_performance.csv"), index=False, float_format="%.7f"
    )
    print("Wrote", len(rows), "area-year-threshold records.")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--worker", action="store_true")
    train(p.parse_args().worker)
