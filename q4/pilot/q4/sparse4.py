"""Bounded q4 sparse certificate search; lex tetrahedron masks, ordered link labels."""
from itertools import combinations as C, combinations_with_replacement as CR, product
from functools import lru_cache
import json, csv, argparse, time
P=tuple(range(4)); T=list(CR(P,4)); ix={t:i for i,t in enumerate(T)}
L=list(product(P,repeat=2)); E=list(C(range(4),2)); B=list(C(range(4),3)); triangles=[tuple(E.index(e) for e in C(b,2)) for b in B]
F=[f for k in range(4) for f in C(range(6),k) if k!=3 or not any(set(f)==set(t) for t in triangles)]
@lru_cache(None)
def patterns(k):
    vs=list(t for t in CR(range(k+1),3) if 0 in t); vi={t:i for i,t in enumerate(vs)}; cs=set()
    for f in F:
        for vals in product(range(1,k+1),repeat=len(f)):
            d=[0]*6
            for e,v in zip(f,vals):d[e]=v
            cs.add(tuple(sorted(vi[tuple(sorted(d[e] for e in tr))] for tr in triangles)))
    return vs,sorted(cs,key=lambda c:(len(set(c)),c))
@lru_cache(None)
def vals(b):return tuple(i for i in P if b>>i&1)

def find(m,maxk,mode,limit):
    start=time.monotonic(); allowed={t for i,t in enumerate(T) if m>>i&1}
    ok=lambda *t:tuple(sorted(t)) in allowed
    loops=[sum(1<<d for d in P if ok(*r,d,d)) for r in L]
    # all compatible link triangles; a sorted triple of label indices suffices
    tm={t:sum(1<<d for d in P if ok(d,*[L[j][0] for j in t]) and ok(d,*[L[j][1] for j in t])) for t in CR(range(16),3)}
    mon=sum(1<<d for d in P if ok(d,d,d,d))
    def tri(p,r,s):return tm[tuple(sorted((p,r,s)))]
    def cert(p,U,g,kind):return dict(mask=m,p=L[p],U=[L[r] for r in U],g=g,kind=kind)
    def solve(dom,cs):
        def rec(d):
            if time.monotonic()-start>limit:raise TimeoutError
            change=True
            while change:
                change=False
                for c in cs:
                    js=tuple(sorted(set(c))); support={j:0 for j in js}
                    for v in product(*(vals(d[j]) for j in js)):
                        h=dict(zip(js,v))
                        if ok(*(h[j] for j in c)):
                            for j in js:support[j]|=1<<h[j]
                    for j in js:
                        if not support[j]:return None
                        if d[j]!=support[j]:d[j]=support[j];change=True
            if all(x.bit_count()==1 for x in d):return [x.bit_length()-1 for x in d]
            j=min((j for j in range(len(d)) if d[j].bit_count()>1),key=lambda j:d[j].bit_count())
            for v in vals(d[j]):
                dd=d.copy();dd[j]=1<<v;r=rec(dd)
                if r is not None:return r
        return rec(dom.copy())
    for mono in ([True,False] if mode=='both' else [mode=='mono']):
        for p in range(16):
            # a forest with one/two edges of each special type requires these unary constraints
            possible=[r for r in range(16) if r!=p and tri(p,p,r) and tri(p,r,r)]
            d0=tri(p,p,p)
            if not d0:continue
            for k in range(1,maxk+1):
                vs,cs=patterns(k)
                for U in C(possible,k):
                    if time.monotonic()-start>limit:raise TimeoutError
                    pal=(p,)+U
                    if not any(L[r][0]!=L[r][1] for r in pal):continue
                    b=15
                    for r in pal:b&=loops[r]
                    if b:continue
                    dom=[tri(*(pal[j] for j in t)) for t in vs]
                    if not all(dom):continue
                    if mono:
                        b=mon
                        for d in dom:b&=d
                        if b:return cert(p,U,[vals(b)[0]]*len(vs),'mono')
                    else:
                        # a known constant solution would already have been found by mono pass
                        r=solve(dom,cs)
                        if r is not None:return cert(p,U,r,'forest')
    return None
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--input',default='sample.tsv');ap.add_argument('--output',default='sparse.jsonl');ap.add_argument('--maxk',type=int,default=3);ap.add_argument('--mode',choices=['both','mono','forest'],default='both');ap.add_argument('--limit',type=float,default=.3);args=ap.parse_args()
    ms=[int(r['mask']) for r in csv.DictReader(open(args.input),delimiter='\t')];start=time.monotonic();counts={}
    with open(args.output,'w') as f:
        for m in ms:
            try:r=find(m,args.maxk,args.mode,args.limit);status=r['kind'] if r else 'OPEN'
            except TimeoutError:r=None;status='TIMEOUT'
            counts[status]=counts.get(status,0)+1
            f.write(json.dumps(r or dict(mask=m,kind=status))+'\n');f.flush()
    print(counts,'time',round(time.monotonic()-start,3))
