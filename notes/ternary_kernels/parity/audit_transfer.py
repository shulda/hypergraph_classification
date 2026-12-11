#!/usr/bin/env python3
"""Independent exact-condition and removal-reason audit, including unrestricted colours."""
from itertools import combinations as C, combinations_with_replacement as CR, permutations
from pathlib import Path
from collections import defaultdict
import argparse,json, numpy as np
P=tuple(range(4));T=tuple(CR(P,4));ix={t:i for i,t in enumerate(T)}
bit=lambda a:1<<ix[tuple(sorted(a))]
perms=list(permutations(P));maps=[tuple(ix[tuple(sorted(p[a] for a in t))] for t in T) for p in perms]
def image(m,p):return sum(1<<j for i,j in enumerate(maps[p]) if m>>i&1)
def data(r):
    n=r['n'];E=list(C(range(n),2));B=list(C(range(n),3));a,b,t=r['a'],r['b'],r['t'];assert a!=b
    base=dict(zip(B,t));F=set()
    for X in (a,b):
        H=base|{(*e,n):c for e,c in zip(E,X)}
        F|={bit(H[u] for u in C(v,3)) for v in C(range(n+1),4)}
    f=sum(F);assert f&r['mask']==f
    z=np.arange(4**n,dtype=np.uint32);M=np.zeros(z.size,dtype=np.uint64)
    for k,(i,j) in enumerate(E):
        table=np.array([bit((a[k],b[k],u,v)) for u in P for v in P],dtype=np.uint64)
        M|=table[4*((z>>(2*i))&3)+((z>>(2*j))&3)]
    assert np.all(M&~np.uint64(r['mask']))
    S=set(map(int,np.unique(M&~np.uint64(f))));terms=[]
    for x in sorted(S,key=lambda x:(x.bit_count(),x)):
        if all(x&y!=y for y in terms):terms.append(x)
    assert terms and terms[0]
    return f,terms

def main():
    ap=argparse.ArgumentParser();ap.add_argument('pool');ap.add_argument('dir');ap.add_argument('out');ap.add_argument('--limit',type=int,default=0);args=ap.parse_args();d=Path(args.dir)
    xs=[json.loads(l) for l in (d/'sources.jsonl').open()];rules=[];by_source=defaultdict(list);actual=set()
    for line in (d/'rules.txt').open():
        j,p,F,k,*M=map(int,line.split());assert 0<=j<len(xs) and 0<=p<24 and k==len(M) and k>0
        key=(F,tuple(M));assert key not in actual;actual.add(key);rules.append((F,tuple(M)));by_source[j].append((p,key))
    for j,r in enumerate(xs[:args.limit or None]):
        f,terms=data(r)
        expected=[(image(f,p),tuple(sorted((image(x,p) for x in terms),key=lambda x:(x.bit_count(),x)))) for p in range(24)]
        assert set(expected)<=actual
        for p,key in by_source[j]:assert key==expected[p],(j,p,key)
    if args.limit:print('PASS rule pilot',args.limit);return
    pool=np.fromfile(args.pool,dtype='<u8');reason=np.fromfile(d/'reasons.bin',dtype='<u4');assert len(pool)==len(reason) and reason.max()<=len(rules)
    order=np.argsort(reason,kind='stable');keys,indices,counts=np.unique(reason[order],return_index=True,return_counts=True)
    for k,i,n in zip(keys,indices,counts):
        if not k:continue
        f,M=rules[int(k)-1];v=pool[order[i:i+n]]
        assert np.all(v&f==f)
        for t in M:assert np.all(v&t!=t),(k,t)
    remain=pool[reason==0];
    # No parity cut remains, even on the bounded branch.
    for k in (1,2,3):
        for D in C(P,k):
            odd=np.uint64(sum(bit(t) for t in T if sum(a in D for a in t)%2))
            assert np.all(remain&odd)
    remain.tofile(args.out);mono=np.uint64(sum(bit((a,)*4) for a in P));nr=len(remain);inf=int(np.count_nonzero(remain&mono));print('PASS',len(xs),'sources',len(rules),'rules',len(keys)-int(0 in keys),'used',len(pool)-nr,'removed',nr,'remaining',inf,'unbounded',nr-inf,'bounded')
if __name__=='__main__':main()
