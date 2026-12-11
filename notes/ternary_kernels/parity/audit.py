#!/usr/bin/env python3
"""Independent certificate checker. Full-palette CSP recursion (no parity restriction)."""
from itertools import combinations as C, combinations_with_replacement as CR,product
import argparse,json,struct
from pathlib import Path
from collections import Counter
P=tuple(range(4));T=tuple(CR(P,4));
def types(m):return {t for i,t in enumerate(T) if m>>i&1}
def check_lemma(c):
    m,h,s,D=c['mask'],c['cut'],c['s'],tuple(c['D']);A=types(m)
    ok=lambda *t:tuple(sorted(t)) in A
    assert 0<h<15 and all(sum((h>>a)&1 for a in t)%2==0 for t in A)
    assert tuple(sorted(D))==tuple(a for a in P if (h>>a&1)!=(h>>s&1))
    assert ok(s,s,s,s) and all(ok(s,s,a,b) for a,b in product(D,repeat=2))
    if c['kind']=='pair':
        for u,v in product(D,repeat=2):assert any(not ok(a,b,u,v) for a,b in product(D,repeat=2))
    elif c['kind']=='bridge':
        u,v=c['u'],c['v'];assert u in D and v in D and ok(v,v,v,v) and all(ok(u,u,v,a) for a in D)
        for d in D:assert any(not ok(a,b,d,d) for a,b in product(D,repeat=2))
    elif c['kind']=='ordered_bridge':
        u,v,w=c['u'],c['v'],c['w'];assert u in D and v in D and w in D and v!=w
        assert ok(v,v,v,w) and ok(v,v,w,w) and all(ok(u,u,x,a) for x,a in product((v,w),D))
        assert all(any(not ok(a,b,d,d) for a,b in product(D,repeat=2)) for d in D)
    elif c['kind']=='nonmono':
        assert len(D)>=3
        assert all(ok(*t) for t in CR(D,4) if len(set(t))>1)
        assert all(not ok(d,d,d,d) for d in D)
    else:raise AssertionError(c)

def check_finite(r,mask=None):
    m=r['mask'] if mask is None else mask;A=types(m);n=r['n'];E=list(C(range(n),2));B=list(C(range(n),3));a,b,t=r['a'],r['b'],r['t']
    assert len(a)==len(b)==len(E) and len(t)==len(B) and set(a+b+t)<=set(P) and a!=b
    base=dict(zip(B,t));F=set()
    for X in (a,b):
        factor=base|{(*e,n):v for e,v in zip(E,X)}
        F|={tuple(sorted(factor[u] for u in C(v,3))) for v in C(range(n+1),4)}
    assert F<=A
    relations={(i,j):{(x,y) for x,y in product(P,repeat=2) if tuple(sorted((a[k],b[k],x,y))) in A} for k,(i,j) in enumerate(E)}
    # Recursive exact enumeration, pruning a prefix only when an already
    # fully assigned binary constraint fails; no parity cut or SAT code.
    z=[];nodes=0
    def rec():
        nonlocal nodes
        nodes+=1;k=len(z)
        if k==n:return True
        for x in P:
            if all((z[i],x) in relations[i,k] for i in range(k)):
                z.append(x)
                if rec():return True
                z.pop()
        return False
    assert not rec(),(m,r,z)
    return nodes

def main():
    p=argparse.ArgumentParser();p.add_argument('pool');p.add_argument('data');p.add_argument('out');args=p.parse_args();d=Path(args.data);out=Path(args.out);out.mkdir(exist_ok=True,parents=True)
    masks=[x[0] for x in struct.iter_unpack('<Q',Path(args.pool).read_bytes())];assert all(a<b for a,b in zip(masks,masks[1:]));S=set(masks);found=set();cnt=Counter();nodes=0
    for c in map(json.loads,(d/'lemma_witnesses.jsonl').open()):
        assert c['mask'] in S and c['mask'] not in found;check_lemma(c);found.add(c['mask']);cnt[c['kind']]+=1
    c=json.loads((d/'last_nonmono.json').read_text());assert c['mask'] in S and c['mask'] not in found;check_lemma(c);found.add(c['mask']);cnt[c['kind']]+=1
    for folder in ('satfull','satdeep'):
        for p in sorted((d/folder).glob('worker[0-9].jsonl')):
            for r in map(json.loads,p.open()):
                assert r['mask'] in S and r['mask'] not in found;nodes+=check_finite(r);found.add(r['mask']);cnt['finite_n'+str(r['n'])]+=1
    extra=[json.loads(l) for l in (d/'ordered_bridge_extra.jsonl').open()]
    assert len(extra)==5 and len({c['mask'] for c in extra})==5
    for c in extra:assert c['mask'] in found;check_lemma(c)
    # Independently determine all nontrivial even-parity cuts on the input.
    mono=sum(1<<T.index((a,)*4) for a in P)
    odd=[sum(1<<i for i,t in enumerate(T) if sum(a in D for a in t)%2) for k in (1,2,3) for D in C(P,k)]
    target={m for m in masks if m&mono and any(not m&x for x in odd)}
    assert found==target,(len(found),len(target),target-found,found-target)
    remaining=[m for m in masks if m not in found];(out/'remaining.bin').write_bytes(b''.join(struct.pack('<Q',m) for m in remaining));print('PASS',dict(cnt),'finite_search_nodes',nodes,'all parity targets',len(found),'remaining',len(remaining),'unbounded',sum(bool(m&mono) for m in remaining),flush=True)
if __name__=='__main__':main()
