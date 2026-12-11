"""Independent explicit diagram verifier, adapted from parity audit (full P)."""
from itertools import combinations as C, combinations_with_replacement as CR,product,permutations
import numpy as np, json, hashlib, sys
from pathlib import Path
P=tuple(range(4));T=tuple(CR(P,4))
def types(m):return {t for i,t in enumerate(T) if m>>i&1}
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
    d=Path(sys.argv[1] if len(sys.argv)>1 else '.');raw=(d/'after_checker.bin').read_bytes();assert hashlib.sha256(raw).hexdigest()=='6c43bb37cf194b589615135f1849610d29c36cf9cf5089833a31bc7038a850da'
    pool=np.frombuffer(raw,dtype='<u8');sources=[json.loads(l) for l in (d/'deep_sources.jsonl').open()];ps=list(permutations(P));seen=set();nodes=0
    for r in sources:check_finite(r)
    for line in (d/'deep_reasons.tsv').open():
        m,j,p=map(int,line.split());assert m not in seen and m in pool and 0<=j<len(sources) and 0<=p<24;seen.add(m);r=dict(sources[j]);
        for k in ('a','b','t'):r[k]=[ps[p][a] for a in r[k]]
        nodes+=check_finite(r,m)
    assert len(seen)==1109;rem=np.array([m for m in pool if int(m) not in seen],dtype='<u8');rem.tofile(d/'after_deep.bin');mono=sum(1<<T.index((a,)*4) for a in P);bounded=int(np.count_nonzero((rem&mono)==0))
    print('PASS: all',len(sources),'sources and',len(seen),'unrestricted reasons, nodes',nodes)
    print('remaining',len(rem),'unbounded',len(rem)-bounded,'bounded',bounded,'sha256',hashlib.sha256(rem.tobytes()).hexdigest())
if __name__=='__main__':main()
