"""Check the pinned source AND each theorem's reported dependencies."""

import re, subprocess
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]


def check():
    version = subprocess.check_output(["lean", "--version"], text=True)
    pinned = (BASE / "lean-toolchain").read_text().strip().split(":v")[-1]
    if not re.search(r"version " + re.escape(pinned) + r"(?:\s|,|\))", version):
        raise RuntimeError(f"Expected Lean {pinned}, got {version}")
    import worker_lean

    worker_lean.verify()
    reports = [one(name) for name in ("VintageGuard", "Peak", "Worker")]
    (BASE / "formal").mkdir(exist_ok=True)
    (BASE / "formal" / "lean.txt").write_text("".join(reports))
    print(
        f"Lean {pinned}, {sum(len(s.splitlines()) for s in reports)} theorems checked. Only allowed standard dependencies."
    )


def one(name):
    path = BASE / "formal" / (name + ".lean")
    s = path.read_text()
    if re.search(r"\b(sorry|admit|axiom|unsafe|native_decide|sorryAx)\b", s):
        raise RuntimeError("Check the proof source")
    expected = re.findall(r"^theorem (\w+)", s, re.M)
    run = subprocess.run(
        ["lean", "-DwarningAsError=true", str(path)],
        cwd=BASE,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
    )
    if run.returncode:
        print(run.stdout)
        run.check_returncode()
    seen = []
    for line in run.stdout.splitlines():
        match = re.fullmatch(
            rf"'{name}\.(\w+)' (?:depends on axioms: \[(.*?)\]|does not depend on any axioms)",
            line,
        )
        if not match:
            raise ValueError(line)
        seen.append(match[1])
        if match[2] and not set(match[2].split(", ")) <= {
            "propext",
            "Quot.sound",
            "Classical.choice",
        }:
            raise ValueError(line)
    if not expected or seen != expected:
        raise ValueError("Missing theorem dependency report")
    print(name, len(seen))
    return run.stdout


if __name__ == "__main__":
    check()
