"""Independent q4 audit of original/learned negative cube certificates."""
from itertools import combinations as C, combinations_with_replacement as CR, permutations,product
from collections import Counter
from functools import lru_cache
import json, csv, time
P=tuple(range(4));T=list(CR(P,4));ix={t:i for i,t in enumerate(T)}
@lru_cache(None)
def bit(t):return 1<<ix[tuple(sorted(t))]
perms=[tuple(ix[tuple(sorted(p[c] for c in t))] for t in T) for p in permutations(P)]
def image(m,p):
    z=0
    while m:b=m&-m;z|=1<<p[b.bit_length()-1];m-=b
    return z

def data(r):
    m=r['mask'];F=0;bad=[]
    if 'n' in r:
        n=r['n'];E=list(C(range(n),2));B=list(C(range(n),3));a,b,t=r['a'],r['b'],r['t']
        assert len(a)==len(b)==len(E) and len(t)==len(B) and a!=b and set(a+b+t)<=set(P)
        for l in (a,b):
            h=dict(zip(B,t));h.update({(*e,n):c for e,c in zip(E,l)})
            for v in C(range(n+1),4):F|=bit(tuple(h[u] for u in C(v,3)))
        R=[[[bit((aa,bb,d,e)) for e in P] for d in P] for aa,bb in zip(a,b)]
        # Compute the set of types in every candidate completion independently.
        for z in product(P,repeat=n):
            b0=0
            for i,(u,v) in enumerate(E):b0|=R[i][z[u]][z[v]]
            bad.append(b0)
    else:
        W=[tuple(r['p'])]+list(map(tuple,r['U']));assert any(a!=b for a,b in W) and len(set(W))==len(W)
        pats=[t for t in CR(range(len(W)),3) if 0 in t];assert len(pats)==len(r['g']);g=dict(zip(pats,r['g']))
        for n in (3,4):
            E=list(C(range(n),2));B=list(C(range(n),3));ts=[[E.index(e) for e in C(b,2)] for b in B]
            for vals in product(range(len(W)),repeat=len(E)):
                # A forest on <=4 vertices has <=3 edges; every 3-edge nonforest is a triangle.
                nonzero=sum(bool(x) for x in vals)
                if nonzero>=n or any(all(vals[i] for i in t) for t in ts):continue
                cols=[]
                for t in ts:
                    l=[vals[i] for i in t];c=g[tuple(sorted(l))];cols.append(c)
                    for i in (0,1):F|=bit((c,*(W[j][i] for j in l)))
                if n==4:F|=bit(tuple(cols))
        for d in P:
            h=0
            for w in W:h|=bit((*w,d,d))
            bad.append(h)
    assert F&m==F and all(s&~m for s in bad),r
    return F,bad

def audit(r):
    c=r['certificate'];F,H=r['F'],r['H'];F0,bad=data(c)
    assert not F&H
    for p in perms:
        if image(F,p)!=F0:continue
        h=image(H,p)
        if h&c['mask']:continue
        if all(s&h for s in bad):return
    raise AssertionError(('cube invalid',r))
if __name__=='__main__':
    start=time.monotonic();counts=Counter();seen=set()
    for filename in ['learned.jsonl','cegar_500.jsonl','cegar_453.jsonl','cegar_808.jsonl']:
        for line in open(filename):
            r=json.loads(line)
            if 'F' not in r:continue
            audit(r);counts[filename]+=1
            if filename.startswith('cegar'):
                m=r['certificate']['mask'];assert m not in seen;seen.add(m)
                assert m==min(image(m,p) for p in perms)
        print(filename,counts[filename],round(time.monotonic()-start,3),flush=True)
    for r in map(json.loads,open('newpar.jsonl')):data(r);counts['newpar']+=1
    assert counts=={'learned.jsonl':6246,'cegar_500.jsonl':500,'cegar_453.jsonl':453,'cegar_808.jsonl':808,'newpar':1}
    print('all cubes and additional witness verified',dict(counts),round(time.monotonic()-start,3))
