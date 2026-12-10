"""Compile sufficient non-AP certificates to forbidden mask cubes (F,H)."""
from itertools import combinations as C, combinations_with_replacement as CR, permutations,product
import csv,json,time
P=tuple(range(4));T=list(CR(P,4));ix={t:i for i,t in enumerate(T)}
PERMS=[[ix[tuple(sorted(p[c] for c in t))] for t in T] for p in permutations(P)]
def bit(t):return 1<<ix[tuple(sorted(t))]
def image(m,p):return sum(1<<p[i] for i in range(len(T)) if m>>i&1)
def canon(F,H):return min((image(F,p),image(H,p)) for p in PERMS)
def hit(m,F,sets):
    assert F&m==F
    sets=set(s&~m for s in sets);assert 0 not in sets and sets
    H=0
    for s in sets:H|=s
    for i in range(len(T)):
        h=H&~(1<<i)
        if all(s&h for s in sets):H=h
    return F,H

def finite(m,n,a,b,t):
    E=list(C(range(n),2));B=list(C(range(n),3));assert a!=b
    F=0
    for l in (a,b):
        H=dict(zip(B,t));H.update({(*e,n):c for e,c in zip(E,l)})
        for v in C(range(n+1),4):F|=bit(H[u] for u in C(v,3))
    sets=[]
    for z in product(P,repeat=n):
        s=0
        for k,(i,j) in enumerate(E):s|=bit((a[k],b[k],z[i],z[j]))
        sets.append(s)
    return hit(m,F,sets)

def sparse(r):
    m=r['mask'];W=[tuple(r['p'])]+list(map(tuple,r['U']));assert any(a!=b for a,b in W)
    vs=[t for t in CR(range(len(W)),3) if 0 in t];g=dict(zip(vs,r['g']));F=0
    for t,c in g.items():
        for i in range(2):F|=bit((c,*(W[j][i] for j in t)))
    E=list(C(range(4),2));tri=[tuple(E.index(e) for e in C(b,2)) for b in C(range(4),3)]
    for k in range(4):
        for es in C(range(6),k):
            if k==3 and any(set(es)==set(t) for t in tri):continue
            for vv in product(range(1,len(W)),repeat=k):
                d=[0]*6
                for i,v in zip(es,vv):d[i]=v
                F|=bit(g[tuple(sorted(d[i] for i in t))] for t in tri)
    sets=[]
    for d in P:
        s=0
        for w in W:s|=bit((*w,d,d))
        sets.append(s)
    return hit(m,F,sets)

if __name__=='__main__':
    start=time.monotonic();cs={};n=0
    for r in csv.DictReader(open('../six_witnesses.tsv'),delimiter='\t'):
        if r['q']!='4' or r['failure']!='AP':continue
        m=int(r['allowed_mask_decimal']);a,b,t=[list(map(int,r[k])) for k in ('link_x_01_02_03_12_13_23','link_y_01_02_03_12_13_23','base_012_013_023_123')]
        key=canon(*finite(m,4,a,b,t));cs.setdefault(key,dict(mask=m,n=4,a=a,b=b,t=t));n+=1
    for r in map(json.loads,open('sat.jsonl')):
        key=canon(*finite(r['mask'],r['n'],r['a'],r['b'],r['t']));cs.setdefault(key,r);n+=1
    for r in map(json.loads,open('sparse.jsonl')):
        if r['kind'] not in ('mono','forest'):continue
        key=canon(*sparse(r));cs.setdefault(key,r);n+=1
    with open('learned.jsonl','w') as f:
        for (F,H),r in sorted(cs.items(),key=lambda x:((x[0][0]|x[0][1]).bit_count(),x[0])):
            f.write(json.dumps(dict(F=F,H=H,certificate=r))+'\n')
    from collections import Counter
    print('input certificates',n,'distinct cube orbits',len(cs),'lengths',dict(sorted(Counter((F|H).bit_count() for F,H in cs).items())),'time',round(time.monotonic()-start,3))
