"""Exact minimum number of contiguous additive blocks when no row ties at an active cut."""
import itertools as it
import argparse
from study import ROOT, N, CAPS, scores, reserve, combine, read, table, fill

def side_plan(rows,k,side,slack):
    # For each fixed side, store the best (loss, list of additional breaks)
    # for each (last binary label, number of additional breaks).
    h=k+side
    items=[(t,q-h*c) for t,(q,c) in enumerate(rows) if side*(q-k*c)>0]
    limit=sum(abs(v)>0 and abs(u)>0 and i+1==j and v*u<0
              for (i,v),(j,u) in zip(items,items[1:]))
    # Charge at most one extra switch for each exact tie as well.
    limit+=sum(v==0 for i,v in items)
    D={(0,0):(0,()),(1,0):(0,())}
    prev=-2
    for t,v in items:
        E={}
        for (last,s),(value,plan) in D.items():
            for label,delta in enumerate((max(v,0),max(-v,0))):
                changed=last!=label and t==prev+1
                z=s+int(changed)
                if z>limit: continue
                key=label,z
                cand=value+delta
                if key not in E or cand<E[key][0]:
                    E[key]=(cand, plan+(t,) if changed else plan)
        D=E
        prev=t
    by_count={}
    for (label,s),(loss,plan) in D.items():
        if s not in by_count or by_count[s][0]>loss:
            by_count[s]=loss,plan
    s=min(z for z,(loss,_) in by_count.items() if loss<=slack)
    # Record the best loss over ALL strictly smaller numbers of extra breaks.
    lower=min((loss for z,(loss,_) in by_count.items() if z<s),default=None)
    assert lower is None or lower>slack
    return by_count[s][1],dict(side=side,extra=s,slack=slack,loss=by_count[s][0],smaller_best=lower)

def solve(rows,fees,k,v):
    sign=[q>k*c for q,c in rows]
    if not (0<k<len(fees) and v[k]==max(v) and all(q!=k*c for q,c in rows)):
        raise ValueError('Requires an interior maximizing cut without ties.')
    forced=[t for t in range(1,len(rows)) if sign[t]!=sign[t-1]]
    breaks=[0,*forced,len(rows)]
    details=[]
    for s in (-1,1):
        x,info=side_plan(rows,k,s,v[k]-v[k+s])
        details.append(info)
        breaks.extend(x)
    breaks.sort()
    assert len(set(breaks))==len(breaks)
    blocks=[combine(rows[x:y]) for x,y in zip(breaks,breaks[1:])]
    assert reserve(blocks,fees)==fill(blocks,fees)==v[k]
    return breaks,details

def brute():
    # Every contiguous partition of every eligible six-period instance.
    counter=0
    for qs in it.product((0,3,6),repeat=6):
        d=[(x,2) for x in qs]
        fees=[5,6,7]
        v=scores(d,fees)
        k=v.index(max(v))
        if k not in (1,2):continue
        breaks,_=solve(d,fees,k,v)
        best=7
        for bits in it.product((False,True),repeat=5):
            ends=[0,*[i+1 for i,b in enumerate(bits) if b],6]
            if len(ends)-1>=best:continue
            blocks=[combine(d[x:y]) for x,y in zip(ends,ends[1:])]
            if fill(blocks,fees)==v[k]: best=len(ends)-1
        assert len(breaks)-1==best
        counter+=1
    print('Minimum segmentation versus exhaustive optimum:',counter,'instances')
def run():
    data=read('periods.csv')
    out=[]; plans=[]
    for c in CAPS:
        q=[int(r[f'q_{c}_Wh']) for r in data]
        fees=[sum(q)]*N
        d=[(x*N,c*N) for x in q]
        v=scores(d,fees)
        k=v.index(max(v))
        breaks,info=solve(d,fees,k,v)
        print(c,'Wh:',len(breaks)-1,'contiguous blocks')
        for i in info:
            out.append(dict(cap_Wh=c,active=k,minimum=len(breaks)-1,**i))
        for j,(lo,hi) in enumerate(zip(breaks,breaks[1:]),1):
            plans.append(dict(cap_Wh=c,block=j,first_label=data[lo]['label'],last_label=data[hi-1]['label'],
                              intervals=hi-lo,block_Wh=sum(q[lo:hi]),cap_sum_Wh=c*(hi-lo)))
    return {'calendar.csv':table(out),'segments.csv':table(plans)}
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--write',action='store_true')
    args=ap.parse_args()
    brute()
    for name,buf in run().items():
        p=ROOT/'results'/name
        if args.write:p.write_bytes(buf)
        if p.read_bytes()!=buf:raise ValueError(f'Mismatch in {name}')
