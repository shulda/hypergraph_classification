"""Discover one-block and symmetric two-block sparse certificates for q=3.

Run from repository root:
  timeout 15s python3 src/sparse_search.py forest
  timeout 10s python3 src/sparse_search.py parity
  timeout 10s python3 src/sparse_search.py asymmetric

The finite certificates in results/q3_sparse.tsv are authoritative, independently
checked by audit_sparse.py. Search output is not itself a proof.
"""
from itertools import combinations as C, combinations_with_replacement as CR, product
from pathlib import Path
import csv, json, sys

P=tuple(range(3)); T=list(CR(P,4))
labels=list(product(P,repeat=2))
E=list(C(range(4),2)); B=list(C(range(4),3))
tri=[tuple(E.index(e) for e in C(b,2)) for b in B]
root=Path(__file__).resolve().parents[1]
with open(root/'results/q3_remaining.tsv') as f:
    ms=[int(r['mask']) for r in csv.DictReader(f,delimiter='\t')]
POS={5293,5805,21677,21867}
forests=[]
for k in range(4):
    for F in C(range(6),k):
        if k==3 and any(set(F)==set(t) for t in tri):continue
        forests.append(F)
assert len(forests)==38

def solve(dom,constraints,allowed):
    cs=sorted(constraints,key=lambda c:(len(set(c)),c))
    incident=[[] for _ in dom]
    for c in cs:
        for j in set(c):incident[j].append(c)
    def rec(d):
        if not all(d):return None
        changed=True
        while changed:
            changed=False
            for c in cs:
                js=tuple(sorted(set(c))); support={j:0 for j in js}
                for vals in product(*[tuple(a for a in P if d[j]>>a&1) for j in js]):
                    f=dict(zip(js,vals))
                    if allowed[tuple(sorted(f[j] for j in c))]:
                        for j in js:support[j]|=1<<f[j]
                for j in js:
                    if not support[j]:return None
                    if d[j]!=support[j]:d[j]=support[j];changed=True
        if all(x.bit_count()==1 for x in d):return tuple(x.bit_length()-1 for x in d)
        j=min((j for j in range(len(d)) if d[j].bit_count()>1),key=lambda j:(d[j].bit_count(),-len(incident[j])))
        for a in P:
            if d[j]>>a&1:
                dd=d.copy();dd[j]=1<<a;ans=rec(dd)
                if ans is not None:return ans
        return None
    return rec(dom.copy())

def setup(m):
    allowed={t:bool(m>>i&1) for i,t in enumerate(T)}
    def ok(*t):return allowed[tuple(sorted(t))]
    loops={p:sum(1<<d for d in P if ok(*p,d,d)) for p in labels}
    return allowed,ok,loops

def options(labels_,loops,D,ks,ok,offdiag=False):
    for k in ks:
        for p in labels_:
            for U in C([r for r in labels_ if r!=p],k):
                pal=(p,)+U
                if offdiag and not any(a!=b for a,b in pal):continue
                v=D
                for r in pal:v&=loops[r]
                if v:continue
                vs=[t for t in CR(range(k+1),3) if 0 in t]
                dom=[sum(1<<a for a in P if ok(a,*[pal[j][0] for j in t]) and ok(a,*[pal[j][1] for j in t])) for t in vs]
                if all(dom):yield pal,vs,dom

def forest_constraints(pal,vs):
    vi={t:i for i,t in enumerate(vs)}; cs=set()
    for F in forests:
        for col in product(range(1,len(pal)),repeat=len(F)):
            d=[0]*6
            for e,r in zip(F,col):d[e]=r
            cs.add(tuple(sorted(vi[tuple(sorted(d[e] for e in tr))] for tr in tri)))
    return cs

def mixed_constraints(vs):
    n=len(vs)
    return {tuple(sorted((i,)+tuple(n+j for j in t))) for i,t in enumerate(vs)}

def mixed_domains(pal,h,ok):
    return [sum(1<<a for a in P if ok(a,r[0],h[0],h[0]) and ok(a,r[1],h[1],h[1])) for r in pal]

def block(pal,vs,ans,two=False):
    d=dict(p=pal[0],U=pal[1:],patterns=vs,values=ans[:len(vs)])
    if two:d['mixed']=ans[len(vs):]
    return d

def find_forest(m):
    allowed,ok,loops=setup(m)
    for mono in (True,False):
        for pal,vs,dom in options(labels,loops,7,(1,2,3),ok,True):
            if mono:
                v=7
                for d in dom:v&=d
                for a in P:
                    if v>>a&1 and ok(a,a,a,a):
                        return dict(mask=m,kind='mono',**block(pal,vs,[a]*len(vs)))
            else:
                ans=solve(dom,forest_constraints(pal,vs),allowed)
                if ans is not None:return dict(mask=m,kind='forest',**block(pal,vs,ans))
    return None

def parity_data(allowed,s):
    if any(v and t.count(s)%2 for t,v in allowed.items()):return None
    same=[r for r in labels if (r[0]==s)==(r[1]==s)]
    return same,[r for r in labels if r not in same],7^(1<<s)

def find_parity(m):
    allowed,ok,loops=setup(m)
    for s in P:
        pd=parity_data(allowed,s)
        if pd is None:continue
        same,diff,D=pd
        for pal,vs,dom in options(same,loops,D,(0,1,2,3),ok):
            n=len(vs)
            cs=forest_constraints(pal,vs)|mixed_constraints(vs)|{(n+a,n+a,n+b,n+b) for a,b in CR(range(len(pal)),2)}
            for h in diff:
                ans=solve(dom+mixed_domains(pal,h,ok),cs,allowed)
                if ans is not None:return dict(mask=m,s=s,h=h,**block(pal,vs,ans,True))
    return None

def find_asymmetric(m):
    allowed,ok,loops=setup(m)
    for s in P:
        pd=parity_data(allowed,s)
        if pd is None:continue
        same,diff,D=pd
        opts=[(pal,vs,dom,forest_constraints(pal,vs)|mixed_constraints(vs))
              for pal,vs,dom in options(same,loops,D,(0,1,2),ok)]
        for h in diff:
            blocks=[]
            for pal,vs,dom,cs in opts:
                dd=dom+mixed_domains(pal,h,ok)
                if solve(dd,cs,allowed) is not None:blocks.append((pal,vs,dd,cs))
            for i,(pal,vs,dd,cs) in enumerate(blocks):
                n=len(dd)
                for pal2,vs2,dd2,cs2 in blocks[i:]:
                    cc=cs|{tuple(j+n for j in c) for c in cs2}|{(a,a,b,b) for a in range(len(vs),n) for b in range(n+len(vs2),n+len(dd2))}
                    ans=solve(dd+dd2,cc,allowed)
                    if ans is not None:
                        return dict(mask=m,s=s,h=h,blocks=[block(pal,vs,ans[:n],True),block(pal2,vs2,ans[n:],True)])
    return None

if __name__=='__main__':
    mode=sys.argv[1]
    if mode=='forest':
        targets=[m for m in ms if m not in POS]; fn=find_forest
    elif mode=='parity':
        targets=[4153,5177,5292,5769,5772,5773,5801,5804,8126,14067,14270,19513,21561,21859];fn=find_parity
    elif mode=='asymmetric':
        targets=[4153,5292,5772,5804,8126,14067,14270];fn=find_asymmetric
    else:raise SystemExit('unknown mode')
    for m in targets:
        c=fn(m)
        print(json.dumps(c or dict(mask=m,status='OPEN')),flush=True)
