#!/usr/bin/env python3
"""Independent local-legality and exact block predicate audit, no import of compiler."""
from itertools import combinations as C, combinations_with_replacement as CR, product
from collections import Counter
from pathlib import Path
import hashlib,json,numpy as np,sys
P=tuple(range(4));T=tuple(CR(P,4));idx={x:i for i,x in enumerate(T)}
def mask(ts):return sum(1<<idx[t] for t in {tuple(sorted(t)) for t in ts})
def local_and_completion(r):
    s,D,u,v,w=(r[k] for k in ('s','D','u','v','w'));kind=r['kind'];assert s not in D and D and len(set(D))==len(D) and set(D)<=set(P)
    factors=set();mixed=[]
    if kind=='pair':
        # enumerate base triples' four-part assignments, then possible link
        # colours in each factor separately, and the monochromatic base.
        factors.add((s,)*4)
        for parts in CR(range(4),3):
            for side in range(2):
                values=[D if ((parts[i]%2)^(side*(parts[i]//2)))!=((parts[j]%2)^(side*(parts[j]//2))) else [s] for i,j in C(range(3),2)]
                for x in product(*values):factors.add((s,*x))
        for i,j in CR(range(4),2):
            if i==j:L=[(s,s)]
            elif i//2==j//2:L=list(product(D,repeat=2))
            else:L=list(product([s],D))
            mixed.append((i,j,L))
        n=4
    else:
        assert kind in ('mono','ordered') and u in P and v in P and u!=s and v!=s
        if kind=='ordered':assert w in P and w!=v and w!=s
        n=2
        for k in (3,4):
            for split in range(k+1):
                E=list(C(range(k),2));within=[e for e in E if (e[0]<split)==(e[1]<split)]
                for b in range(1<<len(within)):
                    G={e for j,e in enumerate(within) if b>>j&1}
                    if any(all(e in G for e in C(t,2)) for t in C(range(k),3)):continue
                    # base rule derives from first link with s on all cross pairs/nonedges
                    def col(t):
                        es=[e for e in C(t,2) if e in G]
                        if len(es)!=1:return s
                        if kind=='mono':return v
                        if t[-1]<split or t[0]>=split:
                            e=es[0];return v if next(x for x in t if x not in e)>min(e) else w
                        return v if sum(i<split for i in t)==2 else w
                    if k==4:factors.add(tuple(col(t) for t in C(range(4),3)));continue
                    # all legal old-link values, each side separately
                    for side in range(2):
                        opts=[D if e in G else [s if e in within or side==0 else u] for e in E]
                        for xs in product(*opts):factors.add((col(tuple(range(3))),*xs))
        for i in range(2):mixed.append((i,i,[(s,s)]+list(product(D,repeat=2))))
        mixed.append((0,1,[(s,u)]))
    M=[]
    for z in product(P,repeat=n):
        M.append(mask((a,b,z[i],z[j]) for i,j,L in mixed for a,b in L))
    return mask(factors),set(M)

def main():
    p=Path(sys.argv[1] if len(sys.argv)>1 else '.')
    raw=(p/'pool.bin').read_bytes();assert hashlib.sha256(raw).hexdigest()=='896037adc5a92acabf2a653515e4d055a1667cc5f7dcc5a3a059ab7bca834a61'
    pool=np.frombuffer(raw,dtype='<u8');assert len(pool)==967916 and np.all(pool[1:]>pool[:-1])
    reason=np.fromfile(p/'block_reasons.bin',dtype='<u4');assert len(reason)==len(pool)
    sources=[json.loads(l) for l in (p/'block_sources.jsonl').open()];rules=[list(map(int,l.split())) for l in (p/'block_rules.txt').open()];assert len(sources)==len(rules)==532 and max(reason)<=len(rules)
    for j,(r,row) in enumerate(zip(sources,rules)):
        i,per,F,k,*terms=row;assert i==j and per==0 and len(terms)==k
        f,M=local_and_completion(r);assert f&~F==0,(j,r,f,F)
        # no reliance on minimization: direct unprojected completion masks
        projected={m&~F for m in M};expected={m for m in projected if not any(n!=m and n&m==n for n in projected)}
        assert 0 not in expected and expected==set(terms),(j,r)
        xs=pool[reason==j+1];assert np.all(xs&np.uint64(F)==F)
        for m in M:assert not np.any(xs&np.uint64(m)==m),(j,r,m)
    mono=mask([(c,)*4 for c in P]);rem=pool[reason==0];removed=pool[reason!=0]
    assert len(removed)==342439 and int(np.count_nonzero(removed&mono))==len(removed)
    rem.astype('<u8').tofile(p/'after_blocks.bin')
    print('PASS: all',len(sources),'local block certificates and',len(removed),'unrestricted removal reasons')
    print('remaining',len(rem),'unbounded',int(np.count_nonzero(rem&mono)),'bounded',int(np.count_nonzero((rem&mono)==0)))
    print('sha256',hashlib.sha256(rem.tobytes()).hexdigest())
if __name__=='__main__':main()
