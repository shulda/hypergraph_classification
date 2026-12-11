"""Finite search for two-point packet certificates. A special-edge graph on
packets has girth >=5, rich labels. Cross labels uniform per packet pair.
See PACKETS.md. Output is flushed explicit certificate JSONL."""
from itertools import combinations as C, combinations_with_replacement as CR,product,permutations
import json,sys,time
from collections import Counter
P=tuple(range(4));T=list(CR(P,4));ix={t:i for i,t in enumerate(T)}

def geometry(k):
    E=list(C(range(4),2)); B=list(C(range(4),3)); tri=[tuple(E.index(e) for e in C(b,2)) for b in B];
    triples=list(t for t in CR(range(k),3) if 0 in t);ti={t:i for i,t in enumerate(triples)};nv=len(triples);cs=set()
    for j in range(4):
        for F in C(range(6),j):
            if j==3 and any(set(F)==set(t) for t in tri):continue
            for vals in product(range(1,k),repeat=j):
                d=[0]*6
                for i,v in zip(F,vals):d[i]=v
                cs.add(tuple(sorted(ti[tuple(sorted(d[i] for i in t))] for t in tri)))
    # 3 packets: double packet sees two incident cross labels r,s. Other
    # two faces have same g. Two signs can be independently chosen by order.
    for t,i in ti.items():
        for r,s,w in set(permutations(t)):
            for a,b in product(range(2),repeat=2):cs.add(tuple(sorted((i,i,nv+2*r+a,nv+2*s+b))))
    # 2 packets, two vertices each
    for r in range(k):cs.add((nv+2*r,nv+2*r,nv+2*r+1,nv+2*r+1))
    return triples,sorted(cs)
from functools import lru_cache
geometry=lru_cache(None)(geometry)

def find(m,p,U,h,deadline):
    ok=lambda a:bool(m>>ix[tuple(sorted(a))]&1)
    W=(p,)+tuple(U);k=len(W)
    if not any(a!=b for a,b in (*W,h)):return None
    # no uniform state on sufficiently many packets
    if any(ok((*h,u,v)) and all(ok((*r,x,y)) for r in W for x in (u,v) for y in (u,v)) for u,v in CR(P,2)):return None
    tr,cs=geometry(k);nv=len(tr);ds=[]
    for t in tr:
        dom={c for c in P if all(ok((c,*(W[j][i] for j in t))) for i in range(2))}
        if not dom:return None
        ds.append(dom)
    for r in W:
        dom={c for c in P if all(ok((c,h[i],r[i],r[i])) for i in range(2))}
        if not dom:return None
        ds.extend((dom.copy(),dom.copy()))
    # Compile local type constraints as tables on distinct variables.
    tables=[]
    for c in cs:
        vs=tuple(sorted(set(c)));j=[vs.index(v) for v in c];rows=[]
        for t in product(*(sorted(ds[v]) for v in vs)):
            if ok(tuple(t[i] for i in j)):rows.append(t)
        if not rows:return None
        if len(rows)<__import__('math').prod(len(ds[v]) for v in vs):tables.append((vs,rows))
    def rec(d):
        if time.monotonic()>deadline:raise TimeoutError
        while True:
            changed=False
            for vs,rows in tables:
                live=[r for r in rows if all(a in d[v] for a,v in zip(r,vs))]
                if not live:return None
                for j,v in enumerate(vs):
                    nd={r[j] for r in live}
                    if nd!=d[v]:d[v]=nd;changed=True
            if not changed:break
        if all(len(x)==1 for x in d):return [next(iter(x)) for x in d]
        v=min((v for v in range(len(d)) if len(d[v])>1),key=lambda v:len(d[v]))
        for a in sorted(d[v]):
            dd=d.copy();dd[v]={a};r=rec(dd)
            if r is not None:return r
        return None
    ans=rec(ds)
    if ans is not None:return dict(mask=m,p=p,U=U,h=h,g=ans[:nv],q=ans[nv:])

def main():
    ms=json.load(open(sys.argv[1]));limit=float(sys.argv[3]);deadline=time.monotonic()+limit;n=0;good=0
    # For the common seven forbidden types, h=(3,3), p=(2,2),
    # special 00 and 11 prohibit 0 and 1. One asymmetric label prevents identification.
    # Vary colours modulo the fixed role assignment, rather than a full search.
    ps=list(permutations(P))
    with open(sys.argv[2],'w') as f:
        try:
            for m in ms:
                if time.monotonic()>deadline:break
                n+=1;res=None
                for a,b,c,d in ps:
                    p=(c,c);h=(d,d);u=( (a,a),(b,b),(a,b) )
                    res=find(m,p,u,h,deadline)
                    if res:break
                if res:
                    f.write(json.dumps(res,separators=(',',':'))+'\n');f.flush();good+=1
        except TimeoutError:pass
    print('packets tested',n,'found',good,'elapsed',time.monotonic()+limit-deadline,flush=True)
if __name__=='__main__':main()
