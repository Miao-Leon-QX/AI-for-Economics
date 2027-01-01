"""Finite tests supplement the universal Lean proof. No third-party packages."""
import itertools as it
from study import release, fill, reserve, scores, combine
def direct(rows,fees):
    # Enumerate every feasible assignment. No use of a cut or a greedy rule.
    choices=[[x for x in it.product(range(c+1),repeat=len(fees)) if sum(x)==q]
             for q,c in rows]
    return max(sum(max(0,sum(y)-a) for y,a in zip(zip(*matrix),fees))
               for matrix in it.product(*choices))
def exhaustive():
    count=0
    for n in (1,2,3):
        alphabet=[(q,c) for c in range(3) for q in range(n*c+1)]
        for rows in it.combinations_with_replacement(alphabet,3):
            for a in it.combinations_with_replacement(range(5),n):
                fees=a[::-1]  # Deliberately unsorted inputs
                j,g,_=release(rows,fees)
                w=direct(rows,fees)
                assert fill(rows,fees)==reserve(rows,fees)==w==reserve(g,fees)==fill(g,fees)
                count+=1
    print('Explicit allocation checks:',count)
def menus():
    # Check the distinct-cut upper construction and lower family for m = 1..12.
    for m in range(1,13):
        n=3*m
        rows=[(3*t,2) for t in range(2*m+1)]
        cuts=set()
        for s in range(m):
            a=[4*m-4*s-1]*n
            val=scores(rows,a)
            j=3*s+1
            assert val[j]==val[j+1]==max(val)
            cuts.update((j,j+1))
        for i,l in it.combinations(range(2*m+1),2):
            assert any(rows[i][0]<t*2<rows[l][0] for t in cuts)
        # One common partition induced by all boundaries.
        groups=[combine([r for r in rows if sum(r[0]>r[1]*k for k in cuts)==t])
                for t in range(len(cuts)+1)]
        assert groups==rows
    print('Sharp menu family checked: 1..12 policies')
def witness():
    d=[(0,2),(3,2),(6,2)]
    a=[3]*3
    assert direct(d,a)==1
    results=[]
    for tag in it.product((0,1),repeat=3):
        b=[combine([r for r,t in zip(d,tag) if t==i]) for i in (0,1)]
        results.append(direct(b,a))
    assert min(results)==2
    print('Binary labelled assignments:',results)
    for r in range(1,25):
        d=[(0,1),(2,1)]*r
        assert reserve(d,[r]*2)==0
        for i in range(len(d)-1):
            assert reserve(d[:i]+[(2,2)]+d[i+2:],[r]*2)>0
    print('Alternating examples checked: 1..24 repetitions')
if __name__=='__main__':
    exhaustive(); witness(); menus()
