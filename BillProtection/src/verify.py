"""Independent segmentation check by direct interval lengths and discrete convolution."""
import csv, hashlib
from itertools import groupby, accumulate
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def load(name):
    with (ROOT/name).open(encoding='utf8') as f: return list(csv.DictReader(f))
def per_run(excess,limit):
    # One block pays the smaller of the positive and negative mass at the neighbor.
    p=list(accumulate((max(x,0) for x in excess),initial=0))
    m=list(accumulate((max(-x,0) for x in excess),initial=0))
    t=len(excess)
    opt=[min(p[t],m[t])]
    if not opt[0] or not limit: return opt
    old=[min(p[i],m[i]) for i in range(t+1)]
    for s in range(1,min(t-1,limit)+1):
        new=[0]*(t+1)
        for j in range(s+1,t+1):
            new[j]=min(old[i]+min(p[j]-p[i],m[j]-m[i]) for i in range(s,j))
        old=new
        opt.append(old[-1])
        if not old[-1]:break
    return opt
def direct(g,cap,k,s,limit):
    costs=[0]
    for run in g:
        local=per_run([v-(k+s)*cap for v in run],limit)
        costs=[min(costs[j-i]+local[i] for i in range(max(0,j-len(costs)+1),min(j+1,len(local))))
               for j in range(min(limit+1,len(costs)+len(local)-1))]
    return [v*370 for v in costs]
def check():
    panel=load('data/periods.csv')
    for f in load('results/summary.csv'):
        c,k=int(f['cap_Wh']),int(f['active_k'])
        q=[int(x[f'q_{c}_Wh']) for x in panel]
        assert all(v!=k*c for v in q)
        T=sum(q)
        def obj(t):return 370*sum(min(u,t*c) for u in q)-T*t
        w=obj(k)
        assert w==int(f['full_ticks'])==int(f['grouped_ticks']) and max(obj(k-1),obj(k+1))<=w
        runs=[(sgn,list(it)) for sgn,it in groupby(q,key=lambda v:1 if v>k*c else -1)]
        result=len(runs)
        for r in load('results/calendar.csv'):
            if int(r['cap_Wh'])!=c: continue
            s,m=int(r['side']),int(r['extra'])
            costs=direct([run for t,run in runs if s==t],c,k,s,m)
            assert len(costs)==m+1 and costs[-1]==int(r['loss'])<=w-obj(k+s)
            if m: assert min(costs[:-1])==int(r['smaller_best'])>w-obj(k+s)
            result+=m
            assert int(r['minimum'])==len([p for p in load('results/segments.csv') if int(p['cap_Wh'])==c])
        plan=[p for p in load('results/segments.csv') if int(p['cap_Wh'])==c]
        i=0
        for r in plan:
            j=i+int(r['intervals'])
            assert panel[i]['label']==r['first_label'] and panel[j-1]['label']==r['last_label']
            assert sum(q[i:j])==int(r['block_Wh']) and (j-i)*c==int(r['cap_sum_Wh'])
            i=j
        assert i==len(q) and len(plan)==result
        print(c,'Wh: interval recurrence confirms',result,'blocks')
if __name__=='__main__':check()
