#!/usr/bin/env python3
"""Independent positive-catalogue and universe audit; uses only stdlib.
Usage: python3 audit_catalogue.py EARLY_CUBES INITIAL_POOL FINAL_POOL
The pools must be the outputs of the audited extraction and filter chain.
This does not certify their provenance by itself: use reproduce-q4.sh.
"""
from itertools import combinations as C, combinations_with_replacement as CR, permutations, product
from collections import Counter
from pathlib import Path
import hashlib, struct, sys
P=tuple(range(4)); T=tuple(CR(P,4)); ix={t:i for i,t in enumerate(T)}; FULL=(1<<len(T))-1
bit=lambda t: 1<<ix[tuple(sorted(t))]
mask=lambda ts: sum(bit(t) for t in set(tuple(sorted(t)) for t in ts))
perms=list(permutations(P)); maps=[tuple(ix[tuple(sorted(p[c] for c in t))] for t in T) for p in perms]
def image(m,p):
    z=0
    while m:
        b=m&-m; z|=1<<p[b.bit_length()-1]; m-=b
    return z
canon=lambda m:min(image(m,p) for p in maps)
mono=mask((c,)*4 for c in P)
def cycles(p):
    unseen=set(range(35)); cs=[]
    while unseen:
        i=min(unseen); s=0
        while i in unseen: unseen.remove(i); s|=1<<i; i=p[i]
        cs.append(s)
    return cs
# A cube is (required allowed bits, required forbidden bits).
families={}
def add(name,L,U):
    assert L&~U==0; families.setdefault(name,set()).update((image(L,p),image(FULL^U,p)) for p in maps)
CONE=[mask((c,c,a,b) for a,b in CR(P,2)) for c in P]
add('constant',CONE[0],FULL)
for split in (1,2):
    A=set(P[:split]);B=set(P)-A; E={t for t in T if sum(c in A for c in t)%2==0};L=mask(t for t in E if t.count(0)+t.count(split)>=2);add(f'parity{split}+{4-split}',L,mask(E))
V=mask(t for t in T if t[0]^t[1]^t[2]^t[3]==0); assert V.bit_count()==11;add('parity_rank2',V,V)
for name,extra in [('rectangle_A',[]),('rectangle_B',['1233','1333','2333'])]:
    def D(a,b):
        if a==b==2 or (name=='rectangle_A' and a==b==3):return {0}
        if {a,b}=={2,3}:return {1}
        return {0,1}
    L=mask((a,b,u,v) for a,b in CR(P,2) for u,v in product(D(a,b),repeat=2))
    U=L|mask(tuple(map(int,t)) for t in ['0222','0333','2222','3333']+extra)
    # All local rectangle choices legal for lower mask, and opposing singleton
    # requirements cannot occur at a vertex even in upper mask.
    for a,b,c,d in product(P,repeat=4):
        if D(a,b)&D(c,d):continue
        assert not any((U&bit((a,c,t,x))) and (U&bit((b,d,t,y))) for t,x,y in product(P,repeat=3))
    assert (L.bit_count(),(U^L).bit_count())==((16,4) if name=='rectangle_A' else (18,7))
    add(name,L,U)
# Check the actual initial marked positive region, not merely its cardinality.
expected=set().union(*families.values()); actual=set()
for row in Path(sys.argv[1]).open():
    k,f,h=row.split(); f=int(f);h=int(h);assert k in ('N','P') and not f&h and not (f|h)&~FULL
    if k=='P':actual.add((f,h))
assert actual==expected and len(actual)==65
# Exact independent orbit and labelled counts for the constant family.
fixed=[]; universe=[]; bounded=[]
for p in maps:
    cs=cycles(p); universe.append(1<<len(cs)); bounded.append(1<<sum(not (s&mono) for s in cs))
    n=0
    for k in range(1,5):
        for sub in C(CONE,k):
            req=0
            for s in sub:req|=s
            n+=(-1)**(k+1)*(1<<sum(not (s&req) for s in cs))
    fixed.append(n)
assert sum(universe)%24==sum(bounded)%24==sum(fixed)%24==0
orbits=sum(universe)//24; b_orbits=sum(bounded)//24; c_orbits=sum(fixed)//24
assert (orbits,b_orbits,c_orbits)==(1432772864,89626752,5593616)
counts={'constant':c_orbits}; seen=set(); label_count=fixed[0]
for name,cubes in families.items():
    if name=='constant':continue
    labelled=set()
    for f,h in cubes:
        free=FULL^(f|h);s=free
        while True:
            labelled.add(f|s)
            if not s:break
            s=(s-1)&free
    assert all(not any(m&c==c for c in CONE) and m&mono for m in labelled)
    O={canon(m) for m in labelled};assert not (O&seen);seen|=O;counts[name]=len(O);label_count+=len(labelled)
assert counts=={'constant':5593616,'parity1+3':268,'parity2+2':72,'parity_rank2':1,'rectangle_A':10,'rectangle_B':128}
print('PASS exact 65 initial positive cubes; disjoint mechanism orbits',counts,'labelled positive masks',label_count)
# Check the regenerated final pool against the frozen mathematical checkpoint.
def read(p):
    raw=Path(p).read_bytes();assert len(raw)%8==0;v=[m[0] for m in struct.iter_unpack('<Q',raw)];assert all(x<y for x,y in zip(v,v[1:])) and all(0<=m<=FULL for m in v);return v,hashlib.sha256(raw).hexdigest()
initial,h0=read(sys.argv[2]);last,h1=read(sys.argv[3]);assert (len(initial),h0)==(4714117,'404a9fca21312c915441becbfb3096e8fe3a03a22d5a6b0e6997ac1444413d6a')
assert (len(last),h1)==(196380,'8a33d7f093309176b7d4f47e3b062bc134931fa9b36b3f895529fc9353adaf73')
assert not any(m&mono for m in last)
# Full independent canonicality of final list, rather than reliance on sortedness.
assert all(canon(m)==m for m in last)
positive=sum(counts.values()); assert positive==5594095
print('PASS regenerated checkpoint: all remaining masks bounded; no unbounded residual')
print('TOTAL',orbits,'BOUNDED_NON_AP',b_orbits,'UNBOUNDED_NON_AP',orbits-b_orbits-positive,'SAP',positive,'NON_AP',orbits-positive,'OPEN',0)
