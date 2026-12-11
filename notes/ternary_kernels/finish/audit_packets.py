"""Independent local verification and exact full-palette transfer of packet certificates."""
from itertools import combinations as C, combinations_with_replacement as CR,product,permutations
from pathlib import Path
import json,sys,numpy as np
P=tuple(range(4));T=tuple(CR(P,4));ix={t:i for i,t in enumerate(T)}
bit=lambda a:1<<ix[tuple(sorted(a))]
perms=list(permutations(P));maps=[tuple(ix[tuple(sorted(p[a] for a in t))] for t in T) for p in perms]
def image(m,p):return sum(1<<j for i,j in enumerate(maps[p]) if m>>i&1)

def req(r):
    p=tuple(r['p']);W=(p,)+tuple(map(tuple,r['U']));h=tuple(r['h']);k=len(W);assert len(set(W))==k and all(a in P for l in (*W,h) for a in l)
    tr=list(t for t in CR(range(k),3) if 0 in t);assert len(r['g'])==len(tr) and len(r['q'])==2*k and set(r['g']+r['q'])<=set(P);g=dict(zip(tr,r['g']));F=0
    assert any(a!=b for a,b in (*W,h))
    # Enumerate ordered partitions of <=4 points with packet sizes 1,2.
    # Each graph on packet indices must be a forest; test via union-find.
    for N in (3,4):
        for K in range(2,N+1):
            E=list(C(range(K),2))
            for sizes in product((1,2),repeat=K):
                if sum(sizes)!=N:continue
                V=tuple(i for i,s in enumerate(sizes) for _ in range(s));
                for labels in product(range(k),repeat=len(E)):
                    root=list(range(K));d=dict(zip(E,labels));good=True
                    def rep(i):
                        while root[i]!=i:i=root[i]
                        return i
                    for (i,j),l in d.items():
                        if not l:continue
                        a,b=rep(i),rep(j)
                        if a==b:good=False;break
                        root[a]=b
                    if not good:continue
                    cols=[]
                    for v in C(range(N),3):
                        i,j,l=(V[x] for x in v)
                        if i==j:c=r['q'][2*d[i,l]]
                        elif j==l:c=r['q'][2*d[i,j]+1]
                        else:c=g[tuple(sorted((d[i,j],d[i,l],d[j,l])))]
                        cols.append(c)
                        ls=[h if V[a]==V[b] else W[d[V[a],V[b]]] for a,b in C(v,2)]
                        for b in range(2):F|=bit([c]+[l[b] for l in ls])
                    if N==4:F|=bit(cols)
    assert F&r['mask']==F,(r,F)
    # Exact necessary uniform packet state. All four cross combinations, including loops.
    Ms=set()
    for u,v in CR(P,2):
        M=bit((*h,u,v))
        for a,b in W:
            for x,y in product((u,v),repeat=2):M|=bit((a,b,x,y))
        assert M&~r['mask'],r
        Ms.add(M&~F)
    terms=tuple(sorted(x for x in Ms if not any(x!=y and x&y==y for y in Ms)))
    return F,terms

def main():
    pool=np.fromfile(sys.argv[1],dtype='<u8');alive=np.ones(len(pool),dtype=bool);mono=np.uint64(sum(bit((a,)*4) for a in P));cert=[json.loads(l) for f in sys.argv[4:] for l in open(f)];seen=set();count=0
    with open(sys.argv[3],'w') as f:
        for j,r in enumerate(cert):
            F,M=req(r)
            for p in range(24):
                fr=image(F,p);terms=tuple(sorted(image(x,p) for x in M));key=(fr,terms)
                if key in seen:continue
                seen.add(key)
                # Exact predicate, applied on original pool so indices stable.
                bad=alive & ((pool & fr)==fr)
                for t in terms:bad &= (pool&t)!=t
                ids=np.flatnonzero(bad)
                for i in ids:f.write(f'{int(pool[i])}\t{j}\t{p}\n')
                alive[ids]=False
    out=pool[alive];out.tofile(sys.argv[2]);unb=int(np.count_nonzero(out&mono));print('PASS',len(cert),'packet certs',len(seen),'distinct rules',len(pool)-len(out),'removed',len(out),'remaining',unb,'unbounded',len(out)-unb,'bounded')
if __name__=='__main__':main()
