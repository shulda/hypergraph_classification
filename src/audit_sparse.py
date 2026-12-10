"""Independent finite certificate audit for the lemmas in notes/sparse_obstructions.md."""
from itertools import combinations as C, combinations_with_replacement as CR, product
from pathlib import Path
from collections import Counter
import csv
root=Path(__file__).resolve().parents[1]
def read(name):
    with open(root/'results'/name) as f:return list(csv.DictReader(f,delimiter='\t'))
P=range(3); TYPES=list(CR(P,4))
S={int(r['mask']) for r in read('q3_remaining.tsv')}; assert len(S)==52
found=set(); counts=Counter()
for c in read('q3_sparse.tsv'):
    m=int(c['mask']);assert m in S-found;found.add(m)
    T={t for i,t in enumerate(TYPES) if m>>i&1}
    ok=lambda xs:tuple(sorted(xs)) in T
    pal=[tuple(map(int,c['p']))]+([] if c['U']=='-' else [tuple(map(int,r)) for r in c['U'].split(',')])
    patterns=[t for t in CR(range(len(pal)),3) if 0 in t]
    assert len(c['g'])==len(patterns)
    g=dict(zip(patterns,map(int,c['g'])))
    assert len(pal)==len(set(pal))
    two=c['s']!='-'
    if two:
        s=int(c['s']);h=tuple(map(int,c['h']));v=list(map(int,c['mixed']))
        assert all(t.count(s)%2==0 for t in T)
        assert all((a==s)==(b==s) for a,b in pal);assert (h[0]==s)!=(h[1]==s)
        assert len(v)==len(pal)
        D=set(P)-{s}
    else:
        D=set(P);assert any(a!=b for a,b in pal)
    assert not any(all(ok((*r,d,d)) for r in pal) for d in D)
    for n in (3,4):
        E=list(C(range(n),2)); B=list(C(range(n),3))
        for split in (range(n+1) if two else (n,)):
            within=[e for e in E if (e[0]<split)==(e[1]<split)]
            for values in product(range(len(pal)),repeat=len(within)):
                d=dict(zip(within,values)); parent=list(range(n))
                def rep(x):
                    while parent[x]!=x:x=parent[x]
                    return x
                acyclic=True
                for (i,j),r in d.items():
                    if not r:continue
                    a,b=rep(i),rep(j)
                    if a==b:acyclic=False;break
                    parent[a]=b
                if not acyclic:continue
                pair=lambda e:pal[d[e]] if e in d else h
                cols=[]
                for b in B:
                    es=list(C(b,2));inside=[d[e] for e in es if e in d]
                    col=g[tuple(sorted(inside))] if len(inside)==3 else v[inside[0]]
                    for i in range(2):assert ok([col]+[pair(e)[i] for e in es]),(m,b,d)
                    cols.append(col)
                if n==4:assert ok(cols),(m,d,cols)
    counts['two-block' if two else 'mono' if len(set(g.values()))==1 else 'forest']+=1
positive=set()
for c in read('q3_parity_sap.tsv'):
    m=int(c['mask']);assert m in S-found-positive;positive.add(m)
    pi=list(map(int,c['pi']));r=list(map(int,c['reps']))
    T={t for i,t in enumerate(TYPES) if m>>i&1}
    assert [pi[x] for x in r]==[0,1] and all(sum(pi[x] for x in t)%2==0 for t in T)
    for a,b,i in product(P,P,range(2)):
        assert tuple(sorted((a,b,r[i],r[i^pi[a]^pi[b]]))) in T
open_=sorted(S-found-positive)
assert len(found)==41 and len(positive)==4 and len(open_)==7
expected={m:('NON_AP_SPARSE' if m in found else 'SAP_PARITY' if m in positive else 'OPEN') for m in S}
assert {int(r['mask']):r['status'] for r in read('q3_status.tsv')}==expected
print('Verified negative certificates:',dict(counts),'total',len(found))
print('Verified parity SAP certificates:',sorted(positive))
print('OPEN:',open_)
