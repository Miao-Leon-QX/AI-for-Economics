"""Rebuild the private panel from pinned UN archives. Python standard library."""

import csv, hashlib, json, io, zipfile, urllib.request, argparse
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
MANIFEST = BASE / "data" / "sources.json"
PANEL = BASE / "local" / "un_growth.csv"


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def fetch(src, directory):
    file = directory / src["url"].split("/")[-1]
    if not file.exists():
        print("Fetching", file.name, flush=True)
        tmp = file.with_suffix(".part")
        # The legacy World Bank URL can return HTTP 403 to urllib. Try the
        # direct public endpoint with curl, then verify the original digest.
        url = src["url"]
        done = False
        if url.startswith("https://databank.worldbank.org/data/download/archive/"):
            import subprocess
            import shutil
            url = "https://databankfiles.worldbank.org/public/ddpext_download/archive/" + file.name
            tool = shutil.which("curl")
            if tool is not None:
                result = subprocess.run([tool, "-q", "-fsSL", "--proto", "=https",
                                         "--max-time", "300", "--output", str(tmp), url])
                done = result.returncode == 0
        if not done:
            with urllib.request.urlopen(url, timeout=240) as r, tmp.open("wb") as f:
                while chunk := r.read(1 << 20):
                    f.write(chunk)
        if digest(tmp) != src["sha256"]:
            raise ValueError(f"Changed or incomplete upstream archive {tmp.name}. Inspect before reuse.")
        tmp.replace(file)
    if digest(file) != src["sha256"]:
        raise ValueError(f"Archive mismatch: {file.name}")
    return file


def extract(file, year, area, worker=False):
    series, indicator = ("SL_EMP_PCAP", "8.2.1") if worker else ("NY_GDP_PCAP", "8.1.1")
    marker = ('"' + series + '"').encode()
    found = {}
    total = 0
    expected = set()
    dropped = set()
    bases = set()
    releases = set()
    with zipfile.ZipFile(file) as z:
        (name,) = [n for n in z.namelist() if n.lower().endswith(".csv") and not n.startswith("__")]
        with z.open(name) as f:
            header = next(csv.reader([f.readline().decode("utf-8-sig")]))
            # In these fixed snapshots every retained GDP row fits on one line.
            # Scan to EOF (ZIP CRC) and reconcile with the UN count before use.
            for raw in f:
                if marker not in raw[:260]:
                    continue
                try:
                    line = raw.decode("utf-8")
                except UnicodeDecodeError:
                    line = raw.decode("latin-1")
                row = next(csv.reader([line], strict=True))
                if len(row) != len(header):
                    raise ValueError("CSV layout changed")
                r = dict(zip(header, row))
                if (r["Indicator"], r["SeriesCode"], r["Units"]) != (indicator, series, "PERCENT"):
                    raise ValueError("Unexpected series")
                total += 1
                expected.add(int(r["SeriesObservationCount"]))
                bases.add(r["BasePeriod"])
                releases.add(r["ReleaseName"])
                c = int(r["GeoAreaCode"])
                t = int(r["TimePeriod"])
                if c not in area:
                    dropped.add((c, r["GeoAreaName"]))
                    continue
                key = (year, c, t)
                if key in found:
                    raise ValueError(f"Nonunique {key}")
                if r["Value"] in ("NaN", "NA", ""):
                    continue
                if not -100 <= float(r["Value"]) <= 1000:
                    raise ValueError(r)
                found[key] = [year, c, area[c], t, r["Value"], r["Nature"], r["BasePeriod"]]
    if expected != {total}:
        raise ValueError((file, total, expected))
    print(
        year,
        total,
        len(found),
        min(k[2] for k in found),
        max(k[2] for k in found),
        bases,
        releases,
        flush=True,
    )
    return list(found.values()), sorted(dropped)


def build(cache, worker=False):
    panel = PANEL.with_name("un_worker.csv") if worker else PANEL
    key = "worker_hash" if worker else "panel_hash"
    cache.mkdir(exist_ok=True, parents=True)
    PANEL.parent.mkdir(parents=True, exist_ok=True)
    with (BASE / "data" / "areas.csv").open() as f:
        area = {int(r["m49"]): r["iso3"] for r in csv.DictReader(f)}
    sources = json.loads(MANIFEST.read_text())
    if digest(BASE / "data" / "areas.csv") != sources["area_hash"]:
        raise ValueError("area list changed")
    rows = []
    excluded = []
    for s in sources["archives"]:
        res, other = extract(fetch(s, cache), s["year"], area, worker)
        rows.extend(res)
        excluded.extend((s["year"], *a) for a in other)
    with panel.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["vintage", "m49", "iso3", "year", "growth_pct", "nature", "base_period"])
        w.writerows(sorted(rows))
    with (PANEL.parent / ("excluded_worker.csv" if worker else "excluded.csv")).open(
        "w", newline="", encoding="utf-8"
    ) as f:
        w = csv.writer(f)
        w.writerow(["vintage", "code", "name"])
        w.writerows(excluded)
    if sources.get(key) and digest(panel) != sources[key]:
        raise ValueError("Panel mismatch")
    print("Rows", len(rows), "SHA-256", digest(panel))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cache", type=Path, default=BASE / "local" / "archives")
    p.add_argument("--worker", action="store_true")
    args = p.parse_args()
    build(args.cache, args.worker)
