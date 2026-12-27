"""Compile one Lean module, check named theorem dependencies, optionally replay it."""
from pathlib import Path
import argparse, hashlib, tempfile, os, re, subprocess, shutil

BASE = Path(__file__).resolve().parents[1]
SRC = BASE / "formal" / "RankedShortfalls.lean"
REV = "0df444a360eaa60ab8c11dca51a86af692955474"
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--mathlib", type=Path, required=True, help="Prepared checkout at Mathlib v4.33.1")
parser.add_argument("--replay", action="store_true", help="Replay this module from its imports using leanchecker")
args = parser.parse_args()
lib = args.mathlib.resolve()

def query(*cmd):
    return subprocess.check_output(cmd, cwd=lib, text=True).strip()

if query("git","rev-parse","HEAD") != REV:
    raise SystemExit("Mathlib revision mismatch. Expected "+REV)
lean = query("lake","env","which","lean")
v = query(lean,"--version")
if "version 4.33.1" not in v:
    raise SystemExit(v)
paths = [str((lib/x).resolve()) for x in query("lake","env","printenv","LEAN_PATH").split(os.pathsep) if x]
print(v,flush=True)
print("Mathlib",REV,flush=True)
print("Source SHA-256", hashlib.sha256(SRC.read_bytes()).hexdigest(),flush=True)
src = SRC.read_text(encoding="utf-8")
names = re.findall(r"^theorem (\w+)",src,re.M)
if len(names)!=44 or len(set(names))!=44:
    raise SystemExit("Expected the 44 theorems of this edition")
with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    env = dict(os.environ, LEAN_PATH=os.pathsep.join([tmp]+paths))
    def run(prog,*cmd):
        print("$", Path(prog).name, *cmd,flush=True)
        p = subprocess.run([prog,*cmd],cwd=root,env=env,text=True,
                           stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
        print(p.stdout.replace(tmp,".").replace(str(lib),"<mathlib>"), end="",flush=True)
        if p.returncode:
            raise SystemExit(p.returncode)
        return p.stdout
    shutil.copy(SRC,root)
    shutil.copy(BASE/"lean-toolchain",root)
    run(lean,"-DwarningAsError=true","-o","RankedShortfalls.olean",SRC.name)
    audit="import RankedShortfalls\n"+"".join("#print axioms RankedShortfalls."+n+"\n" for n in names)
    (root/"Audit.lean").write_text(audit, encoding="utf-8")
    output = run(lean,"-DwarningAsError=true","Audit.lean")
    if not all("'RankedShortfalls."+n+"'" in output for n in names):
        raise SystemExit("Missing theorem audit")
    deps = {s.strip() for row in re.findall(r"depends on axioms:\s*\[([^\]]*)\]",output)
            for s in row.split(",")}
    if "sorryAx" in output or deps-{"propext","Classical.choice","Quot.sound"}:
        raise SystemExit("Unexpected proof dependency")
    print("Theorem audits",len(names),"| Axioms",sorted(deps),flush=True)
    if args.replay:
        run(query("lake","env","which","leanchecker"),"-v","RankedShortfalls")
    print("All selected checks passed.")

