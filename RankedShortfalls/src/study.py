"""Joint shortfall bounds. All feasibility and data checks use rational arithmetic.
Python 3.10 or later. Qixin Miao. Run without Python's -O flag.
"""
from fractions import Fraction as F
from pathlib import Path
import argparse, csv, json, statistics, math, hashlib, io
from decimal import Decimal, localcontext

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT/"data"
N = 10**12

def fmt(x, n=12):
    v = F(x)
    with localcontext() as ctx:
        ctx.prec = 48
        return f"{Decimal(v.numerator)/Decimal(v.denominator):.{n}f}"

def cap(a,b):
    return a*b/(a+b)

def psi(a,b,c,d):
    return a*c/((a+b)*(b+c))+b*d/((b+c)*(c+d))

def threshold_interval(r):
    """Enclose 1/(1+sqrt(r)) between consecutive multiples of 10^-12."""
    l,h = 0,N+1
    assert 0 < r <= 1
    while h-l>1:
        m=(l+h)//2
        if m*m*r.numerator <= (N-m)**2*r.denominator:
            l=m
        else:
            h=m
    return F(l,N),F(h,N)

def rounding_outer(g):
    """Outer bounds if each input share differs from its display by at most 0.05 pp."""
    lo=[x-F(1,10) for x in g]
    hi=[x+F(1,10) for x in g]
    if min(lo)<=0:
        return F(1,2),F(1)
    def ratio(i,j):
        return lo[i]/(lo[i]+hi[j]),hi[i]/(hi[i]+lo[j])
    e,f=ratio(0,1)
    u,v=ratio(2,1)
    z,w=ratio(3,2)
    small=e*u+z*(1-v)
    large=min(F(1),f*v+w*(1-u))
    return threshold_interval(large)[0],threshold_interval(small)[1]

def fit(L,R,bench,short,excess):
    """Left-to-right test with explicit atoms. An empty list is feasible when L <= R."""
    l=F(L)
    out=[]
    for b,u,v in zip(bench,short,excess,strict=True):
        b,u,v=F(b),F(u),F(v)
        d=b-l
        if min(u,v)<0 or d<u or (d==u and u*v!=0):
            return None
        t=v if d==u else d*v/(d-u)
        r=b+t
        if r>R:
            return None
        p=(u/d if d else F(0))
        q=(v/t if t else F(0))
        w=(p,1-p-q,q)
        data=list(zip((l,b,r),w))
        assert min(w)>=0 and sum(w)==1 and l<=b<=r
        assert sum(a*max(b-z,0) for z,a in data)==u
        assert sum(a*max(z-b,0) for z,a in data)==v
        assert sum(a*z for z,a in data)==b+v-u
        out.append(data)
        l=r
    return out if l<=R else None

def test_energy(g,q,x):
    return (sum(t*z*z for t,z in zip(g,x,strict=True))
            -sum(v*(a+b)**2 for a,b,v in zip(x[:-1],x[1:],q,strict=True)))

def certify(means):
    a,b,c,d=g=[r-l for l,r in zip(means,means[1:])]
    assert len(means)==5 and min(g)>0
    M=[cap(a,b),cap(b,c),cap(c,d)]
    r=psi(*g)
    assert 1-r==b*c*sum(g)/((a+b)*(b+c)*(c+d))
    low,high=threshold_interval(r)
    assert F(1,2)<low<high<1
    u=[low*m for m in M]
    path=fit(means[0],means[4],means[1:4],u,u)
    assert path is not None
    v=[high*m for m in M]
    assert fit(means[0],means[4],means[1:4],v,v) is None
    # Independently refute the upper endpoint using one negative quadratic form.
    x=1/(b-a*v[0]/(a-v[0]))
    y=1/(c-d*v[2]/(d-v[2]))
    dual=[v[0]*x/(a-v[0]),x,y,v[2]*y/(d-v[2])]
    negative=test_energy(g,v,dual)
    assert negative<0
    return low,high,M,path,dual,negative

def to_strings(items):
    if isinstance(items,(tuple,list)):
        return [to_strings(x) for x in items]
    if isinstance(items,dict):
        return {k:to_strings(v) for k,v in items.items()}
    if isinstance(items,F):
        return str(items)
    return items

def wdi():
    csvpath=DATA/"wdi_quintiles.csv"
    result=io.StringIO()
    out=csv.writer(result,lineterminator="\n")
    out.writerow(["iso3","economy","year","published_total_pct","lambda_feasible",
        "lambda_infeasible","rounding_outer_lower","rounding_outer_upper",
        "cap_Q2_rel_mean","cap_Q3_rel_mean","cap_Q4_rel_mean"])
    vals, outer, certificates, stats, keys = [], [], [], [], set()
    with csvpath.open(encoding="utf-8",newline="") as f:
        rr=csv.reader(f)
        next(rr)
        for iso,name,year,*fields in rr:
            assert (iso,year) not in keys
            keys.add((iso,year))
            q=list(map(F,fields))
            m=[5*s/sum(q) for s in q]
            low,high,M,path,dual,negative=certify(m)
            gaps=[j-i for i,j in zip(q,q[1:])]
            bounds=rounding_outer(gaps)
            assert bounds[0]<=low and high<=bounds[1]
            out.writerow([iso,name,year,fmt(sum(q),1)]+[fmt(s) for s in (low,high,*bounds,*M)])
            vals.append(low)
            outer.append(bounds)
            stats.append((low,iso,year))
            certificates.append(dict(iso3=iso,year=year,means=m,feasible=low,infeasible=high,
                atoms_and_probabilities=path,negative_test_vector=dual,energy=negative))
    summary=dict(economies=len({i for i,_ in keys}),rows=len(vals),
        year_counts={int(y):sum(k[1]==y for k in keys) for y in sorted({k[1] for k in keys})},
        minimum=fmt(min(vals)),median=fmt(statistics.median(vals)),maximum=fmt(max(vals)),
        minimum_record=min(stats)[1:],maximum_record=max(stats)[1:],
        rounding_all_lower=fmt(min(k[0] for k in outer)),
        rounding_all_upper=fmt(max(k[1] for k in outer)),
        rounding_median_lower=fmt(statistics.median(k[0] for k in outer)),
        rounding_median_upper=fmt(statistics.median(k[1] for k in outer)),
        exact_primal_dual_checks=len(certificates))
    return result.getvalue(),summary,certificates

def engel():
    with (DATA/"engel.csv").open(newline="",encoding="utf-8") as f:
        z=sorted(F(row["income"]) for row in csv.DictReader(f))
    assert len(z)==235
    n=len(z)//5
    groups=[z[i:i+n] for i in range(0,len(z),n)]
    m=[sum(x)/n for x in groups]
    low,high,M,_,test,_=certify(m)
    costs=[sum(max(b-z,0) for z in group)/n for b,group in zip(m,groups)][1:4]
    ratio=[x/u for x,u in zip(costs,M,strict=True)]
    assert max(ratio)<=1 and min(ratio)<high
    assert fit(m[0],m[-1],m[1:4],costs,costs) is not None
    # Compare the true population top-up with the cost on group means.
    row=[]
    for j in range(1,4):
        exact=sum(max(m[j]-x,0) for x in z)/len(z)
        grouped=sum(max(m[j]-x,0) for x in m)/5
        assert exact-grouped==costs[j-1]/5
        row.append(dict(group=j+1,mean=fmt(m[j]),shortfall=fmt(costs[j-1]),
            separate_cap=fmt(M[j-1]),share_of_cap=fmt(ratio[j-1]),
            population_cost=fmt(exact),collapsed_cost=fmt(grouped),
            difference=fmt(exact-grouped)))
    # The final outer cutoff is the upper mean. The two interior separators
    # are actual sample midpoints. Check all three prefixes of the error bound.
    cuts=[(groups[j][-1]+groups[j+1][0])/2 for j in (1,2)]+[m[-1]]
    gaps=[b-a for a,b in zip(m,m[1:])]
    E=test_energy(gaps,costs,test)
    assert E>=0
    v=m[0]*test[0]
    for j,c in enumerate(cuts):
        v=m[j+1]*(test[j]+test[j+1])-v
        assert (c*test[j+1]-v)**2 <= (c-m[0])*E
    return dict(n=len(z),households_per_group=n,means=list(map(fmt,m)),lambda_interval=[fmt(low),fmt(high)],
        groups=row,cut_checks=len(cuts))

def run():
    g=list(map(F, range(5)))
    assert fit(0,1,[0,1],[0,0],[1,0]) is not None
    assert fit(0,1,[1],[1],[1]) is None
    assert fit(0,1,[0],[0],[0]) is not None
    assert fit(0,5,[1,3],[F(1,3),F(1,2)],[F(1,4),F(2,3)]) is not None
    for i in range(3):
        q=[F(3,10)]*3
        q[i]=F(0)
        assert fit(0,4,g[1:-1],q,q) is not None
    q=[F(3,10)]*3
    assert fit(0,4,g[1:-1],q,q) is None
    assert test_energy([F(1)]*4,q,[F(3),F(7),F(7),F(3)])<0
    out,summary,certs=wdi()
    example=engel()
    files={"bounds.csv":out,"summary.json":json.dumps(dict(wdi=summary,engel=example),indent=2)+"\n",
        "certificates.jsonl":"".join(json.dumps(to_strings(c),separators=(',',':'))+"\n" for c in certs)}
    return files

if __name__=="__main__":
    if not __debug__: raise SystemExit("Run without -O. This program uses assertions.")
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out",type=Path,help="Write results into a new directory. Default checks the supplied results.")
    opt=p.parse_args()
    files=run()
    if opt.out: opt.out.mkdir(parents=True,exist_ok=False)
    for filename,content in files.items():
        b=content.encode("utf-8")
        if opt.out: (opt.out/filename).write_bytes(b)
        else: assert b==(ROOT/"results"/filename).read_bytes(),filename
        print(filename,hashlib.sha256(b).hexdigest())
    print(files["summary.json"])
    print("All selected numerical checks passed.")

