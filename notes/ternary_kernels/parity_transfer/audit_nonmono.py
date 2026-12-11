#!/usr/bin/env python3
"""Check every new nonmonochromatic four-part certificate without compiler."""
from itertools import combinations as C,combinations_with_replacement as CR,product
from functools import lru_cache
from pathlib import Path
import hashlib,numpy as np,sys
P=tuple(range(4));T=tuple(CR(P,4));idx={t:i for i,t in enumerate(T)}
def mask(ts):return sum(1<<idx[t] for t in {tuple(sorted(t)) for t in ts})
parts=list(product((0,1),repeat=2))
@lru_cache(None)
def domain_data(s,r,A,B):
    AA=[a for a in P if A>>a&1];BB=[a for a in P if B>>a&1];assert AA and BB and not(s==r and AA==BB==[s]);
    def flags(i):b,e=parts[i];return e,(b+e)%2
    def cross(i,j,k):return flags(i)[k]!=flags(j)[k]
    def h(p):return sum((len({flags(i)[k] for i in p})>1)<<k for k in (0,1))
    # All local configurations are included, even with repeated part labels.
    links={i:[set(),set()] for i in range(4)}
    for tri in CR(range(4),3):
        a=h(tri)
        for k,default,active in [(0,s,AA),(1,r,BB)]:
            opts=[active if cross(tri[i],tri[j],k) else [default] for i,j in C(range(3),2)]
            links[a][k].update(product(*opts))
    bases=[tuple(h(tuple(v[i] for i in t)) for t in C(range(4),3)) for v in CR(range(4),4)]
    terms=set()
    for z in product(P,repeat=4):
        terms.add(mask((a,b,z[i],z[j]) for i,j in CR(range(4),2) for a,b in product(AA if cross(i,j,0) else [s],BB if cross(i,j,1) else [r])))
    return links,bases,terms

def main():
    d=Path(sys.argv[1] if len(sys.argv)>1 else '.');raw=(d/'after_deep.bin').read_bytes();assert hashlib.sha256(raw).hexdigest()=='bb26d628b58dd7b08133bed436943c8d819134d0d381bbc69711fba2dbc35fff'
    pool=np.frombuffer(raw,dtype='<u8');S=set(map(int,pool));seen=set();mono=mask([(c,)*4 for c in P])
    for l in (d/'nonmono_reasons.tsv').open():
        m,s,r,A,B,g=map(int,l.split());assert m in S and m not in seen;seen.add(m);assert 0<=g<256 and 0<=s<4 and 0<=r<4
        links,bases,terms=domain_data(s,r,A,B);G=[g>>(2*i)&3 for i in range(4)]
        F=mask([tuple(G[i] for i in base) for base in bases]+[(G[i],*t) for i in range(4) for side in links[i] for t in side])
        assert F&m==F and all(m&t!=t for t in terms),(m,s,r,A,B,g)
    assert len(seen)==578 and all(m&mono for m in seen)
    rem=np.array([m for m in pool if int(m) not in seen],dtype='<u8');rem.tofile(d/'after_nonmono.bin');print('PASS',len(seen),'nonmonochromatic reasons',domain_data.cache_info())
    print('remaining',len(rem),'unbounded',int(np.count_nonzero(rem&mono)),'bounded',int(np.count_nonzero((rem&mono)==0)),'sha256',hashlib.sha256(rem.tobytes()).hexdigest())
if __name__=='__main__':main()
