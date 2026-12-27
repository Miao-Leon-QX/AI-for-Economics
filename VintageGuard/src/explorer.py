"""Build the offline interactive figure with embedded derived data."""

import csv, json
from pathlib import Path

base = Path(__file__).resolve().parents[1]


def load(p):
    with (base / p).open() as f:
        return list(csv.DictReader(f))


def build():
    db = {}
    for label, prefix, folder in [("capita", "", ""), ("worker", "worker_", "worker/")]:
        table = load("data/" + prefix + "rank_panel.csv")
        bundles = load("results/" + folder + "pairs.csv")
        db[label] = {
            "rows": [
                {k: int(v) if v.isdecimal() else v for k, v in d.items()}
                for d in table
                if d["threshold"] == "0"
            ],
            "plans": {
                "-".join(r[k] for k in ["target", "old", "new", "a", "b"]): r["bundle"]
                for r in bundles
                if r["threshold"] == "0"
            },
        }
    table = load("data/extended_scored.csv")
    bundles = load("results/extended/pairs.csv")
    for design in ("forecast", "nowcast"):
        for label in ("capita", "worker"):
            rows = []
            for r in table:
                if r["design"] != design or r["series"] != label:
                    continue
                q = {k: int(r[k]) for k in ["target", "forest", "logit", "last", "mean5"]}
                q["iso3"] = r["iso3"]
                for j in ("old", "new"):
                    q["y" + r[j]] = int(r["y_" + j])
                rows.append(q)
            plans = {
                "-".join(r[k] for k in ["target", "old", "new", "a", "b"]): r["bundle"]
                for r in bundles
                if r["design"] == design and r["series"] == label
            }
            db[design + label] = dict(rows=rows, plans=plans)
    src = (base / "src" / "explorer.template").read_text()
    (base / "figures" / "Explorer.html").write_text(
        src.replace("__PANEL__", json.dumps(db, separators=(",", ":")).replace("<", "\\u003c"))
    )


if __name__ == "__main__":
    build()
