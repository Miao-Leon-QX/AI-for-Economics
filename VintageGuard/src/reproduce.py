"""Reproduce archived research outputs. Standard library for offline mode."""

import argparse, sys, os, subprocess, hashlib
from pathlib import Path

root = Path(__file__).resolve().parents[1]


def run(*args):
    print(">", *args, flush=True)
    subprocess.run(
        args,
        cwd=root,
        check=True,
        env=dict(os.environ, OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1"),
    )


def script(name, *args):
    run(sys.executable, "src/" + name + ".py", *args)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument(
        "--full", action="store_true", help="download archives, extract and train before auditing"
    )
    p.add_argument(
        "--refit", action="store_true", help="use local extracts and two mirrored CSVs to retrain"
    )
    p.add_argument("--cache", type=Path, default=root / "local" / "archives")
    p.add_argument(
        "--analysis",
        action="store_true",
        help="also run MILP, figures and paper (requires dependencies)",
    )
    p.add_argument("--lean", action="store_true", help="check formal results with Lean on PATH")
    p.add_argument(
        "--check",
        action="store_true",
        help="check numerical outputs against the distributed checksums",
    )
    args = p.parse_args()
    if not __debug__:
        raise RuntimeError("Run Python without -O")
    script("restore_tables")
    fit = args.full or args.refit
    for flags in [[], ["--worker"]]:
        if args.full:
            script("extract", "--cache", str(args.cache.resolve()), *flags)
        if fit:
            script("train", *flags)
        script("audit", *flags)
    if args.full:
        script("wdi", "--cache", str(args.cache.resolve()))
    if fit:
        script("extension", "--cache", str(args.cache.resolve()))
    script("extended_audit")
    script("partition")
    script("case_study")
    script("worker_lean")
    script("paired_extension")
    script("matched")
    script("paired_cells")
    script("explorer")
    run(sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v")
    if fit:
        script("sensitivity")
    if args.analysis or fit:
        script("verify")
        script("verify_peak")
        script("charts")
        script("paper")
    if args.lean:
        script("check_lean")
    if args.check:
        for line in (root / "CHECKSUMS.sha256").read_text().splitlines():
            h, path = line.split("  ", 1)
            if hashlib.sha256((root / path).read_bytes()).hexdigest() != h:
                raise ValueError("Hash mismatch: " + path)
        print("All numerical file hashes match.")


if __name__ == "__main__":
    main()
