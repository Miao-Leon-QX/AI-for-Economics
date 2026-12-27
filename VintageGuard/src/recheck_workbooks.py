"""Read selected workbook rows independently via the openpyxl worksheet parser."""

from openpyxl.worksheet._reader import WorkSheetParser
from openpyxl.reader.strings import read_string_table
from openpyxl.xml.functions import fromstring
import argparse, zipfile, json, re, csv, io, hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def read_csv(path):
    with (ROOT / path).open() as f:
        return list(csv.DictReader(f))


def run(cache):
    rows = read_csv("local/wdi_inputs.csv")
    codes = {"NY.GDP.PCAP.KD.ZG": "capita", "SL.GDP.PCAP.EM.KD": "worker"}
    allowed = {r["iso3"] for r in read_csv("data/areas.csv")}
    alln = 0
    for r in json.loads((ROOT / "data/wdi_sources.json").read_text())["archives"]:
        v = r["year"]
        y = str(v)
        fn = cache / r["url"].split("/")[-1]
        with fn.open("rb") as blob:
            if hashlib.file_digest(blob, "sha256").hexdigest() != r["sha256"]:
                raise ValueError(fn)
        target = {
            (i["series"], i["iso3"], int(i["year"])): float(i["growth_pct"])
            for i in rows
            if i["vintage"] == y
        }
        with zipfile.ZipFile(fn) as archive:
            book = next(x for x in archive.namelist() if x.endswith(".xlsx"))
            with zipfile.ZipFile(io.BytesIO(archive.read(book))) as f:
                ss = read_string_table(f.open("xl/sharedStrings.xml"))
                pattern = re.compile(
                    b"<v>(?:" + b"|".join(str(ss.index(q)).encode() for q in codes) + b")</v>"
                )
                raw = []
                p = WorkSheetParser(None, ss, data_only=True)
                sheet = max(
                    (
                        i
                        for i in f.infolist()
                        if re.match("xl/worksheets/sheet[0-9]+.xml", i.filename)
                    ),
                    key=lambda i: i.file_size,
                )
                with f.open(sheet) as ff:
                    carry = b""
                    years = None
                    data = {}
                    while block := ff.read(4 << 20):
                        allb = carry + block
                        end = allb.rfind(b"</row>") + 6
                        if end <= 5:
                            carry = allb
                            continue
                        carry = allb[end:]
                        proper = allb[:end]
                        ranges = set()
                        if years is None:
                            ranges.add((proper.index(b"<row"), proper.index(b"</row>") + 6))
                        for match in pattern.finditer(proper):
                            left = proper.rfind(b"<row", 0, match.start())
                            right = proper.index(b"</row>", match.end()) + 6
                            ranges.add((left, right))
                        for l, h in sorted(ranges):
                            xml = (
                                b'<doc xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:x14ac="http://schemas.microsoft.com/office/spreadsheetml/2009/9/ac">'
                                + proper[l:h]
                                + b"</doc>"
                            )
                            values = {
                                c["column"]: c["value"] for c in p.parse_row(fromstring(xml)[0])[1]
                            }
                            if years is None:
                                assert values[4] == "Indicator Code"
                                years = {k: int(float(u)) for k, u in values.items() if k >= 5}
                                continue
                            if values.get(4) not in codes or values[2] not in allowed:
                                continue
                            s = codes[values[4]]
                            x = values[2]
                            obs = {
                                t: float(values[k])
                                for k, t in years.items()
                                if values.get(k) not in ("", "..", None, "NA")
                            }
                            for t in range(2000, v - 1):
                                if t not in obs:
                                    continue
                                if s == "worker":
                                    if obs.get(t - 1, 0) <= 0 or obs[t] <= 0:
                                        continue
                                    val = (obs[t] - obs[t - 1]) * 100 / obs[t - 1]
                                else:
                                    val = obs[t]
                                data[s, x, t] = val
                    assert data.keys() == target.keys(), (
                        v,
                        len(data),
                        len(target),
                        list(data.keys() ^ target.keys())[:5],
                    )
                    err = max(abs(data[k] - target[k]) for k in target)
                    assert err < 1.0e-8
                    alln += len(data)
                    print(v, len(data), err, alln, flush=True)
    if alln != len(rows):
        raise ValueError("Total mismatch")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cache", type=Path, default=ROOT / "local" / "archives")
    run(p.parse_args().cache)
