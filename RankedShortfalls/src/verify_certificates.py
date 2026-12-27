"""Independently check each rational feasibility construction and separating vector.
No solver, floating arithmetic, analytic threshold or import of study.py is used.
"""
from fractions import Fraction as Q
from pathlib import Path
import csv, json

BASE=Path(__file__).resolve().parents[1]

def check():
    if not __debug__: raise SystemExit("Run without -O")
    raw = (BASE/"data/wdi_quintiles.csv").open(encoding="utf-8",newline="")
    result = (BASE/"results/bounds.csv").open(encoding="utf-8",newline="")
    certs = (BASE/"results/certificates.jsonl").open(encoding="utf-8")
    seen=set()
    with raw, result, certs:
        inputs=csv.reader(raw)
        next(inputs)
        for row, report, text in zip(inputs,csv.DictReader(result),certs,strict=True):
            iso,name,year,*fields=row
            assert (iso,year) not in seen
            seen.add((iso,year))
            entry=json.loads(text)
            assert (iso,year)==(entry["iso3"],entry["year"])==(report["iso3"],report["year"])
            shares=list(map(Q,fields))
            m=[Q(5)*z/sum(shares) for z in shares]
            assert m==list(map(Q,entry["means"])) and len(m)==5
            gaps=[m[j+1]-m[j] for j in range(4)]
            assert min(gaps)>0
            cap=[1/(1/gaps[i]+1/gaps[i+1]) for i in range(3)]
            lo=Q(entry["feasible"])
            hi=Q(entry["infeasible"])
            assert lo==Q(report["lambda_feasible"]) and hi==Q(report["lambda_infeasible"])
            assert hi-lo==Q(1,10**12) and 0<lo<hi<1
            floor=m[0]
            atoms=entry["atoms_and_probabilities"]
            assert len(atoms)==3
            for j,law in enumerate(atoms):
                support=[(Q(x),Q(p)) for x,p in law]
                assert all(p>=0 and x>=floor for x,p in support)
                assert sum(p for _,p in support)==1
                floor=max(x for x,_ in support)
                mu=m[j+1]
                assert sum(x*p for x,p in support)==mu
                assert sum(p*abs(x-mu) for x,p in support)==2*lo*cap[j]
            assert floor<=m[-1]
            w=list(map(Q,entry["negative_test_vector"]))
            assert len(w)==4
            energy=sum(gaps[i]*w[i]**2 for i in range(4))
            for i in range(3):
                energy-=hi*cap[i]*(w[i]+w[i+1])**2
            assert energy==Q(entry["energy"])<0
    assert len(seen)==729
    print("All",len(seen),"lower constructions and upper countercertificates verified exactly.")
    print("Each interval has width 1/1000000000000.")

if __name__=="__main__":
    check()

