"""Finite audit of the hypotheses of the relative completion theorem for 138 masks.
Run from this directory. The proof of the global bound is in RELATIVE_COMPLETION.md.
"""
from itertools import combinations as C, combinations_with_replacement as CR, product
from collections import Counter
import json
P=tuple(range(4)); T=list(CR(P,4)); L=list(CR(P,2)); Z={0,1}
rows=list(map(json.loads,open('positive.jsonl')))
assert len(rows)==len({r['mask'] for r in rows})==138
# The sharp five-vertex obstacle, with missing triangle abc=012.
V=tuple(range(5)); h={(0,1,3):2,(0,2,3):2,(0,1,4):2,(0,2,4):3}
# Every irreducible induced substructure is complete; on >=4 vertices none is irreducible.
for n in range(2,6):
 for W in C(V,n):
  faces=[t for t in h if set(t)<=set(W)]
  covered={e for t in faces for e in C(t,2)}
  if covered==set(C(W,2)):
   assert n==3 and len(faces)==1
cnt=Counter()
for row in rows:
 ts={t for i,t in enumerate(T) if row['representative']>>i&1}
 ok=lambda xs: tuple(sorted(xs)) in ts
 ds={p:{u for u in Z if s>>u&1} for p,s in zip(L,row['sets'])}
 # The stored representatives include permutations of the displayed families.
 lo=[p for p in L if len(ds[p])==1 and p[0]==p[1]]
 hi=[p for p in L if len(ds[p])==1 and p[0]!=p[1]]
 assert len(hi)==1 and len(lo) in (1,2)
 assert all(ds[p]==ds[lo[0]] for p in lo) and ds[lo[0]]!=ds[hi[0]]
 assert all(ds[p]==Z for p in L if p not in lo+hi)
 assert all(ok((a,*v)) for a in P for v in CR(Z,3))
 assert all(ok((*p,u,v)) for p in L for u,v in CR(ds[p],2))
 def proj(p): return {u for u in P if any(ok((*p,u,v)) for v in P)}
 assert all(not proj(p)&proj(hi[0]) for p in lo)
 # Test the 5-vertex example in the representative's naming.
 p=lo[0][0]; q=next(c for c in hi[0] if c!=p)
 assert set(hi[0])=={p,q}
 h0={t:(p if c==2 else q) for t,c in h.items()}
 # Every <=4 vertex restriction completes, including empty/partial tetrahedra.
 for W in C(V,4):
  faces=list(C(W,3)); unknown=[t for t in faces if t not in h0]
  assert any(ok([h0[t] if t in h0 else dict(zip(unknown,z))[t] for t in faces]) for z in product(P,repeat=len(unknown)))
 # Check all identifications on the five vertices. Any homomorphism factors through
 # a partition into <=5 vertices, so it suffices to check functions V->V.
 # No distinct image completion is possible because the common missing triangle
 # must be in disjoint full projections. Verify distinctness requirement directly.
 for f in product(V,repeat=5):
  img={}; valid=True
  for t,c in h0.items():
   u=tuple(sorted(f[i] for i in t))
   if len(set(u))<3 or (u in img and img[u]!=c):valid=False;break
   img[u]=c
  if not valid:continue
  assert len({f[i] for i in (0,1,2,3)})==4
  assert len({f[i] for i in (0,1,2,4)})==4
 cnt[len(lo)]+=1
assert cnt=={1:128,2:10}
print('PASS: 138 relative completion bounds (128 asymmetric, 10 symmetric); sharp locally legal 5-vertex homomorphism obstruction in every case.')
