"""Finite regression for the path obstruction theorem; the proof is symbolic."""
from itertools import combinations as C, combinations_with_replacement as CR, permutations
P=tuple(range(4))
T={tuple(map(int,t)) for t in '0000 0001 0002 0003 0011 0012 0013 0022 0033 0111 0112 0113 1111 1112 1113 1123 2222'.split()}
types=list(CR(P,4)); ix={t:i for i,t in enumerate(types)}
assert min(sum(1<<ix[tuple(sorted(p[i] for i in t))] for t in T) for p in permutations(P))==1097867007
assert {t for t in T if t.count(2)>=3}=={(2,2,2,2)}
assert {t.count(2) for t in T if set(t)<={0,2}}=={0,1,2,4}
# Check the local SAP certificate directly.
L=list(CR(P,2)); D={p:({1} if p==(2,3) else {0} if p in [(2,2),(3,3)] else {0,1}) for p in L}
ok=lambda x:tuple(sorted(x)) in T
assert all(ok((*p,u,v)) for p in L for u in D[p] for v in D[p])
for p in [(2,2),(3,3)]:
    for r in [(2,3),(3,2)]:
        assert not any(ok((p[0],r[0],t,a)) and ok((p[1],r[1],t,b)) for t in P for a in P for b in P)

def check(n):
    r,s=0,1; A=list(range(2,n+3)); V=[r,s]+A
    H={(r,A[i],A[i+1]):2 for i in range(n)}|{(s,A[i],A[i+1]):2 for i in range(n)}|{(r,s,A[0]):2,(r,s,A[-1]):0}
    # Any homomorphism preserves all distinctness pairs required at each step.
    G={e for t in H for e in C(t,2)}
    assert all(set(C((r,s,A[i],A[i+1]),2))<=G for i in range(n))
    def complete(W,h):
        B=[a for a in A if a in W]; groups={}; k=0
        for i,a in enumerate(B):
            if i and (a!=B[i-1]+1 or (r in W and s in W and not ((r,B[i-1],a) in h and (s,B[i-1],a) in h))): k+=1
            groups[a]=k
        forced={}
        for a in (A[0],A[-1]):
            if (r,s,a) in h:
                c=h[r,s,a]; g=groups[a]
                assert g not in forced or forced[g]==c
                forced[g]=c
        full={}
        for t in C(W,3):
            points=[a for a in t if a>=2]
            if len(points)==1: c=forced.get(groups[points[0]],0)
            else: c=2 if len({groups[a] for a in points})==1 else 0
            full[t]=h.get(t,c)
        assert all(full[t]==c for t,c in h.items())
        assert all(ok([full[t] for t in C(v,3)]) for v in C(W,4))
    for x in V:
        complete([v for v in V if v!=x],{t:c for t,c in H.items() if x not in t})
    for t in H:
        complete(V,{u:c for u,c in H.items() if u!=t})
for n in range(1,11):check(n)
print('PASS: mask 1097867007, local SAP certificate, all single-vertex and single-fact deletions for path lengths 1..10.')
