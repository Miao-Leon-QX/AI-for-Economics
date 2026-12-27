"""Audit one CSV with id,rank_a,rank_b,old,new columns."""

from guard import compare
from pathlib import Path
import argparse, csv, json


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("table", type=Path)
    parser.add_argument("--min-k", type=int, default=1)
    parser.add_argument("--max-k", type=int)
    parser.add_argument("--save", type=Path, help="Save the detailed audit as JSON")
    parser.add_argument(
        "--peak",
        action="store_true",
        help="Find exact strict and tie-permitting partitions. Exponential in the worst case.",
    )
    args = parser.parse_args()
    with args.table.open(encoding="utf-8-sig") as f:
        records = list(csv.DictReader(f))
    ids = [r["id"] for r in records]
    if (
        len(ids) < 2
        or len(set(ids)) != len(ids)
        or any(len(x.split()) != 1 or x != x.strip() for x in ids)
    ):
        raise ValueError("Supply at least two unique nonempty IDs without spaces")
    end = args.max_k if args.max_k is not None else len(ids) - 1
    if not 1 <= args.min_k <= end < len(ids):
        raise ValueError("Invalid k range")
    a, b, y, z = ({r["id"]: int(r[c]) for r in records} for c in ("rank_a", "rank_b", "old", "new"))
    stages, selected, _ = compare(a, b, y, z, range(args.min_k, end + 1))
    ok = [r for r in stages if r["eligible"]]
    out = {
        "shared_strict_winners": len(ok),
        "ties_or_worse": sum(r["floor"] <= 0 for r in ok),
        "strict_reversals_possible": sum(r["floor"] < 0 for r in ok),
        "minimum_joint_rows": len(selected),
        "one_optimum": sorted(selected),
    }
    if args.peak:
        from partition import analyze

        if any("|" in x for x in ids):
            parser.error("The plan separator | cannot occur in IDs")
        for tie in [False, True]:
            info, _ = analyze(a, b, y, z, range(args.min_k, end + 1), tie)
            out["ties" if tie else "strict"] = info
    print(json.dumps(out, indent=2))
    if args.save:
        with args.save.open("x", encoding="utf-8") as f:
            json.dump(dict(**out, capacities=stages), f, indent=2)


if __name__ == "__main__":
    main()
