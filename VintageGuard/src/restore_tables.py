"""Restore omitted CSVs from the local supplement. Existing results are never overwritten."""
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
VISIBLE = {"summary.csv", "peak/pairs.csv", "peak/worker_cuts.csv",
           "peak/worker_frontier.csv", "peak/worker_weights.csv"}


def restore():
    expected = {}
    for line in (ROOT / "CHECKSUMS.sha256").read_text().splitlines():
        digest, path = line.split("  ", 1)
        if path.startswith("results/") and path.endswith(".csv") and path[8:] not in VISIBLE:
            if not (ROOT / path).resolve().is_relative_to((ROOT / "results").resolve()):
                raise ValueError("Invalid table path")
            expected[path] = digest
    if len(expected) != 28:
        raise ValueError("Expected 28 supplementary tables")
    count = 0
    with ZipFile(ROOT / "supplement.zip") as z:
        for path, digest in expected.items():
            target = ROOT / path
            data = z.read(path)
            if sha256(data).hexdigest() != digest:
                raise ValueError("Bad supplementary table: " + path)
            if not target.exists():
                target.parent.mkdir(parents=True, exist_ok=True)
                with target.open("xb") as f:
                    f.write(data)
                count += 1
    print(f"Verified {len(expected)} archived tables. Restored {count} missing files.")


if __name__ == "__main__":
    restore()
