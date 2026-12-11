#!/usr/bin/env python3
"""Independent four-part local legality and unrestricted coverage audit."""
from itertools import combinations as C, combinations_with_replacement as CR,product
from functools import lru_cache
from pathlib import Path
import hashlib,json,numpy as np,sys
P=tuple(range(4));T=tuple(CR(P,4));idx={x:i for i,x in enumerate(T)}
def mask(ts):return sum(1<<idx[t] for t in {tuple(sorted(t)) for t in ts})
Z=np.array(list(product(P,repeat=4)),dtype=np.int64)
@lru_cache(None)
def local(t,s,A):
    F={(t,)*4}
    for bits in CR((0,1),3):
        opts=[A if bits[i]!=bits[j] else (s,) for i,j in C(range(3),2)]
        F.update((t,*x) for x in product(*opts))
    return mask(F)
@lru_cache(None)
def table(A,B):
    return np.array([[mask((a,b,u,v) for a,b in product(A,B)) for v in P] for u in P],dtype=np.uint64)
def data(src):
    t,s,r,A,B=(src[k] for k in ('t','s','r','A','B'));A=tuple(A);B=tuple(B)
    assert all(c in P for c in (t,s,r,*A,*B)) and A and B and not(s==r and A==B==(s,))
    F=local(t,s,A)|local(t,r,B)
    M=np.zeros(len(Z),dtype=np.uint64)
    # Coordinates are (b,e), ordered lexicographically. Enumerate each pair of parts.
    parts=list(product((0,1),repeat=2))
    for i,j in CR(range(4),2):
        b,e=parts[i];c,f=parts[j]
        left=(s,) if e==f else A;right=(r,) if (e+b)%2==(f+c)%2 else B
        M|=table(left,right)[Z[:,i],Z[:,j]]
    return F,np.unique(M)
def main():
    d=Path(sys.argv[1] if len(sys.argv)>1 else '.');raw=(d/'after_blocks.bin').read_bytes();assert hashlib.sha256(raw).hexdigest()=='5ef3e42bd3e9b9dc37de7a5443eeaccc0ed3bc5b6080a5d625558eedb498b4f2'
    pool=np.frombuffer(raw,dtype='<u8');reason=np.fromfile(d/'checker_reasons.bin',dtype='<u4');assert len(reason)==len(pool)==625477
    sources=[json.loads(l) for l in (d/'checker_sources.jsonl').open()];rules=[list(map(int,l.split())) for l in (d/'checker_rules.txt').open()];assert len(sources)==len(rules)==6304 and max(reason)<=len(rules)
    # Sort reason indices once, then audit every group without repeatedly scanning pool.
    order=np.argsort(reason,kind='stable');counts=np.bincount(reason,minlength=len(rules)+1);offsets=np.cumsum(counts);ordered=pool[order]
    for j,(r,row) in enumerate(zip(sources,rules)):
        i,p,F,k,*terms=row;assert i==j and p==0 and k==len(terms)
        f,M=data(r);assert f==F
        Mproj=np.unique(M&~np.uint64(F));tt=np.array(terms,dtype=np.uint64)
        assert len(set(terms))==k and np.all(tt!=0) and np.all(np.isin(tt,Mproj))
        assert np.all(np.any((Mproj[:,None]&tt)==tt,axis=1))
        xs=ordered[offsets[j]:offsets[j+1]];assert np.all(xs&np.uint64(F)==F)
        for m in M:assert not np.any(xs&m==m),(j,r,m)
    mono=mask([(c,)*4 for c in P]);rem=pool[reason==0];removed=pool[reason!=0];assert len(removed)==181835 and int(np.count_nonzero(removed&mono))==len(removed)
    rem.astype('<u8').tofile(d/'after_checker.bin')
    print('PASS: all',len(sources),'four-part local/assignment rules and',len(removed),'removal reasons')
    print('remaining',len(rem),'unbounded',int(np.count_nonzero(rem&mono)),'bounded',int(np.count_nonzero((rem&mono)==0)))
    print('sha256',hashlib.sha256(rem.tobytes()).hexdigest())
if __name__=='__main__':main()
