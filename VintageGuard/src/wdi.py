"""Extract two annual series from the pinned World Bank workbooks, using streaming XML."""

from xml.etree import ElementTree as ET
from pathlib import Path
from decimal import Decimal, localcontext
import argparse, io, csv, json, zipfile, re
from extract import BASE, fetch, digest

SOURCES = BASE / "data" / "wdi_sources.json"
OUT = BASE / "local" / "wdi_inputs.csv"
CODES = {"NY.GDP.PCAP.KD.ZG": "capita", "SL.GDP.PCAP.EM.KD": "worker"}


def cells(row, strings):
    i = 0
    out = {}
    for c in ET.fromstring(
        b'<r xmlns:x14ac="http://schemas.microsoft.com/office/spreadsheetml/2009/9/ac">'
        + row
        + b"</r>"
    )[0]:
        ref = c.get("r")
        if ref:
            i = 0
            for a in re.match("[A-Z]+", ref)[0]:
                i = i * 26 + ord(a) - 64
        else:
            i += 1
        v = c.findtext("v")
        if v is None:
            continue
        out[i] = strings[int(v)] if c.get("t") == "s" else v
    return out


def scan(z):
    wb = ET.fromstring(z.read("xl/workbook.xml"))
    rel = ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))
    rid = next(s for s in wb.find("{*}sheets") if s.get("name") == "Data").get(
        "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"
    )
    name = "xl/" + next(x.get("Target") for x in rel if x.get("Id") == rid)
    strings = ["".join(e.itertext()) for e in ET.fromstring(z.read("xl/sharedStrings.xml"))]
    needles = [("<v>" + str(strings.index(c)) + "</v>").encode() for c in CODES]
    with z.open(name) as f:
        tail = b""
        headers = None
        while block := f.read(1 << 20):
            split = (tail + block).split(b"</row>")
            tail = split.pop()
            for row in split:
                if headers is not None and not any(k in row[:480] for k in needles):
                    continue
                values = cells(row[row.index(b"<row") :] + b"</row>", strings)
                if headers is None:
                    if values[2] != "Country Code" or values[4] != "Indicator Code":
                        raise ValueError(values)
                    headers = {
                        k: int(float(v))
                        for k, v in values.items()
                        if k >= 5 and v.replace(".0", "").isdigit()
                    }
                    if len(headers) < 45:
                        raise ValueError(values)
                elif values.get(4) in CODES:
                    yield values[2], CODES[values[4]], values[3], {
                        year: Decimal(values[k])
                        for k, year in headers.items()
                        if k in values and values[k] not in ("", "..", "NA")
                    }
        if b"</sheetData>" not in tail:
            raise ValueError("Incomplete sheet")


def produce(archive, v, allowed):
    with zipfile.ZipFile(archive) as outer:
        (fn,) = [x for x in outer.infolist() if x.filename.lower().endswith(".xlsx")]
        if fn.date_time[0] > v:
            raise ValueError("Timestamp after forecast origin")
        with zipfile.ZipFile(io.BytesIO(outer.read(fn))) as z:
            seen = set()
            names = set()
            data = []
            for x, measure, title, series in scan(z):
                if x not in allowed:
                    continue
                names.add((measure, title))
                if (measure, x) in seen:
                    raise ValueError("Duplicate workbook row")
                seen.add((measure, x))
                for y in range(2000, v - 1):
                    if y not in series:
                        continue
                    if measure == "worker":
                        if y - 1 not in series or series[y - 1] <= 0 or series[y] <= 0:
                            continue
                        with localcontext() as ctx:
                            ctx.prec = 34
                            rate = 100 * (series[y] / series[y - 1] - 1)
                    else:
                        rate = series[y]
                    if not rate.is_finite() or rate < -100:
                        raise ValueError((x, y, rate))
                    data.append([v, measure, x, y, format(rate, ".10f")])
    if len(names) != 2 or any(
        sum(row[1] == m and row[3] == 2009 for row in data) < 100 for m in CODES.values()
    ):
        raise ValueError((v, len(data), names))
    print(
        v,
        len(data),
        sorted(names),
        [
            [sum(r[1] == m and r[3] == j for r in data) for j in range(v - 5, v - 1)]
            for m in CODES.values()
        ],
        flush=True,
    )
    return data


def build(cache):
    cache.mkdir(exist_ok=True, parents=True)
    OUT.parent.mkdir(exist_ok=True, parents=True)
    src = json.loads(SOURCES.read_text())
    with (BASE / "data" / "areas.csv").open() as f:
        allowed = {x["iso3"] for x in csv.DictReader(f)}
    rows = []
    for s in src["archives"]:
        rows += produce(fetch(s, cache), s["year"], allowed)
    with OUT.open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["vintage", "series", "iso3", "year", "growth_pct"])
        w.writerows(sorted(rows))
    if src.get("panel_hash") and digest(OUT) != src["panel_hash"]:
        raise ValueError("Input hash mismatch")
    print(len(rows), digest(OUT))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--cache", type=Path, default=BASE / "local" / "archives")
    build(p.parse_args().cache)
