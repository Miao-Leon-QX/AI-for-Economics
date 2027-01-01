"""Exact bill protection calculations. Python 3.11+ standard library only.
Qixin Miao. Rows are (debit total, cap per account) in integer ticks.
"""
from itertools import accumulate, groupby
from pathlib import Path
import argparse, csv, hashlib, io
from decimal import Decimal, ROUND_HALF_UP
ROOT=Path(__file__).resolve().parents[1]
N=370
CAPS=[1000,5000,10000,25000]
SCALE=N*10000 # number of ticks per EUR
def combine(rows):
    return sum(q for q,c in rows),sum(c for q,c in rows)
def check(rows,fees):
    if not (all(isinstance(a,int) and a>=0 for a in fees)
            and all(isinstance(q,int) and isinstance(c,int) and 0<=q<=len(fees)*c for q,c in rows)):
        raise ValueError('Use nonnegative integer ticks and feasible period totals.')
def scores(rows,fees):
    check(rows,fees)
    return [sum(min(q,k*c) for q,c in rows)-cost
            for k,cost in enumerate(accumulate(sorted(fees),initial=0))]
def release(rows,fees):
    check(rows,fees)
    j=0
    for k,a in enumerate(sorted(fees),1):
        if sum(c for q,c in rows if q>k*c)<=a: break
        j=k
    def band(row):
        q,c=row
        return int(q>j*c)+int(q>(j+1)*c)
    tags=list(map(band,rows))
    return j,[combine([x for x,t in zip(rows,tags) if t==i]) for i in range(3)],tags
def reserve(rows,fees):
    return max(scores(rows,fees))
def fill(rows,fees):
    # Independent evaluation using realized stacked account debits, with no k scan.
    check(rows,fees)
    whole=[0]*(len(fees)+1)
    extra=[0]*(len(fees)+1)
    for q,c in rows:
        if c==0: continue
        n,rem=divmod(q,c)
        whole[0]+=c
        whole[n]-=c
        extra[n]+=rem
    return sum(max(0,b+u-a) for b,u,a in zip(accumulate(whole),extra,sorted(fees)))
def euros(x):
    return str((Decimal(x)/SCALE).quantize(Decimal('.01'),rounding=ROUND_HALF_UP))
def read(filename):
    with (ROOT/'data'/filename).open(encoding='utf-8',newline='') as f:
        return list(csv.DictReader(f))
def table(rows):
    f=io.StringIO()
    w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
    w.writeheader(); w.writerows(rows)
    return f.getvalue().encode()
def run():
    data=read('periods.csv')
    assert len(data)==5840 and len({r['label'] for r in data})==5840
    summary=[];certs=[];curves=[]
    for c,b in zip(CAPS,read('benchmark.csv'),strict=True):
        q=[int(i[f'q_{c}_Wh']) for i in data]
        assert c==int(b['cap_Wh']) and sum(q)==int(b['total_Wh'])
        raw=int(b['panel_credit_numerator'])
        rows=[(v*N,c*N) for v in q]
        fees=[sum(q)]*N
        full=scores(rows,fees)
        worst=max(full)
        assert worst==fill(rows,fees) and 0<=raw<=worst
        k=full.index(worst)
        j,groups,tags=release(rows,fees)
        compact=scores(groups,fees)
        annual=scores([combine(rows)],fees)
        assert all(f<=g<=a for f,g,a in zip(full,compact,annual))
        assert max(compact)==worst==fill(groups,fees)
        # With strict signs on both sides, a lossless binary report must split at k.
        sign=[(x>k*c)-(x<k*c) for x in q]
        assert set(sign)=={1,-1}
        forced=[combine([r for r,s in zip(rows,sign) if s==i]) for i in (-1,1)]
        binary=scores(forced,fees)
        assert max(binary)>worst
        chrono_min=sum(1 for _ in groupby(sign))
        chrono_max=sum(1 for _ in groupby(tags))
        assert 1<=chrono_min<=chrono_max
        summary.append(dict(cap_Wh=c,pivot=j,active_k=k,panel_eur=euros(raw),full_eur=euros(worst),
                grouped_eur=euros(max(compact)),annual_eur=euros(max(annual)),
                annual_excess_eur=euros(max(annual)-worst),forced_binary_eur=euros(max(binary)),
                calendar_lower=chrono_min,calendar_feasible=chrono_max,full_ticks=worst,
                grouped_ticks=max(compact),annual_ticks=max(annual),forced_binary_ticks=max(binary)))
        for i,(u,v) in enumerate(groups):
            certs.append(dict(cap_Wh=c,band=['low','middle','high'][i],intervals=tags.count(i),
                       debit_Wh=u//N,cap_sum_Wh=v//N,offset_ticks=fees[0]))
        for h,(x,y,z,w) in enumerate(zip(full,compact,annual,binary)):
            curves.append(dict(cap_Wh=c,k=h,full_ticks=x,three_ticks=y,annual_ticks=z,forced_binary_ticks=w))
    return {'summary.csv':table(summary),'reports.csv':table(certs),'curves.csv':table(curves)}
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--write',action='store_true',help='replace derived output tables')
    for name,data in run().items():
        f=ROOT/'results'/name
        if ap.parse_args().write: f.write_bytes(data)
        if f.read_bytes()!=data: raise ValueError(f'Mismatch in {name}')
        print(name,hashlib.sha256(data).hexdigest(),'verified')
