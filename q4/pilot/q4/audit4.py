"""Independent verification of q4 sample coverage (no SAT solver)."""
from itertools import combinations as C, combinations_with_replacement as CR, permutations,product
import csv,json
from collections import Counter
P=tuple(range(4));TYPES=list(CR(P,4)); ix={t:i for i,t in enumerate(TYPES)}
S={int(r['mask']) for r in csv.DictReader(open('sample.tsv'),delimiter='\t')}
perms=[[ix[tuple(sorted(p[c] for c in t))] for t in TYPES] for p in permutations(P)]
assert len(S)==303
assert all(m==min(sum(1<<p[i] for i in range(len(TYPES)) if m>>i&1) for p in perms) for m in S)
covered=set();counts=Counter()
for r in map(json.loads,open('sparse.jsonl')):
    m=r['mask'];assert m in S
    if r['kind'] not in ('mono','forest'):continue
    A={t for i,t in enumerate(TYPES) if m>>i&1};ok=lambda xs:tuple(sorted(xs)) in A
    W=[tuple(r['p'])]+list(map(tuple,r['U']));assert len(W)==len(set(W)) and all(set(w)<=set(P) and len(w)==2 for w in W)
    assert any(a!=b for a,b in W);assert not any(all(ok((*w,d,d)) for w in W) for d in P)
    pats=[t for t in CR(range(len(W)),3) if 0 in t];assert len(pats)==len(r['g']);assert set(r['g'])<=set(P);g=dict(zip(pats,r['g']))
    for n in (3,4):
        E=list(C(range(n),2)); B=list(C(range(n),3))
        for vals in product(range(len(W)),repeat=len(E)):
            # use transitive closure instead of discovery forest generation
            parent=list(range(n));acyclic=True
            def root(i):
                while parent[i]!=i:i=parent[i]
                return i
            for (i,j),v in zip(E,vals):
                if v:
                    a,b=root(i),root(j)
                    if a==b:acyclic=False;break
                    parent[a]=b
            if not acyclic:continue
            d=dict(zip(E,vals));col=[]
            for b in B:
                js=[d[e] for e in C(b,2)];c=g[tuple(sorted(js))];col.append(c)
                for i in (0,1):assert ok([c]+[W[j][i] for j in js]),(m,d,b)
            if n==4:assert ok(col),(m,d)
    assert m not in covered;covered.add(m);counts[r['kind']]+=1
for r in map(json.loads,open('sat.jsonl')):
    m,n=r['mask'],r['n'];a,b,t=r['a'],r['b'],r['t'];assert m in S-covered
    E=list(C(range(n),2));B=list(C(range(n),3));assert len(a)==len(b)==len(E) and len(t)==len(B) and a!=b
    assert set(a+b+t)<=set(P)
    A={t for i,t in enumerate(TYPES) if m>>i&1};ok=lambda xs:tuple(sorted(xs)) in A
    for l in (a,b):
        H=dict(zip(B,t));H.update({(*e,n):c for e,c in zip(E,l)})
        assert all(ok([H[u] for u in C(v,3)]) for v in C(range(n+1),4)),m
    assert not any(all(ok((a[k],b[k],z[i],z[j])) for k,(i,j) in enumerate(E)) for z in product(P,repeat=n)),m
    covered.add(m);counts['finite AP']+=1
assert covered==S,(S-covered)
print('Verified:',dict(counts),'total',len(covered))
