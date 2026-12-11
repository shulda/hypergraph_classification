#!/usr/bin/env python3
"""Independent audit of strong-palette SAT witnesses, plus unrestricted reuse pilot.
The latter tests every stored literal diagram on the full palette. It does NOT
infer non-AP from rejection of a palette. No solver required.
"""
from itertools import combinations as C, combinations_with_replacement as CR, permutations,product
import csv,json,sys,hashlib,time
from pathlib import Path
import numpy as np
P=tuple(range(4));T=list(CR(P,4));ix={t:i for i,t in enumerate(T)}
H=sum(1<<i for i,t in enumerate(T) if sum(a<2 for a in t)>=2)
perms=list(permutations(P)); maps=[tuple(ix[tuple(sorted(p[a] for a in t))] for t in T) for p in perms]
def image(m,p):return sum(1<<j for i,j in enumerate(p) if m>>i&1)
def norm(m,s):return min((u&H,u) for p,pm in zip(perms,maps) if {p[i] for i in P if s>>i&1}=={0,1} for u in (image(m,pm),))
def read(name):return csv.DictReader(open(name),delimiter='\t')
W=[]
for w in map(json.loads,open('palette_sat_witnesses.jsonl')):
    n=w['n']; assert n==5; E=list(C(range(n),2)); B=list(C(range(n),3)); e={u:i for i,u in enumerate(E)}; b={u:i for i,u in enumerate(B)}
    F=set()
    A=dict(zip(B,w['t'])); X=dict(zip(E,w['a'])); Y=dict(zip(E,w['b'])); assert len(A)==len(B) and len(X)==len(Y)==len(E)
    for v in C(range(n),4):F.add(tuple(sorted(A[u] for u in C(v,3))))
    for L in (X,Y):
        for v in B:F.add(tuple(sorted([A[v]]+[L[u] for u in C(v,2)])))
    f=sum(1<<ix[t] for t in F);m=w['mask'];k=w['K'];assert f==w['F'] and f&m==f and m&H==k
    def completions(D):
        for z in product(D,repeat=n):
            yield sum(1<<i for i in {ix[tuple(sorted((X[u,v],Y[u,v],z[u],z[v])))] for u,v in E})
    assert all(c&~k for c in completions((0,1)))
    assert X!=Y # all these particular witnesses nonidentifiable
    M=set(completions(P));W.append((k,f,M))
assert len(W)==5
remain=[]
for r in read('env_full.flags.tsv'):
    for s in range(16):
        if int(r['AP6'])>>s&1:
            m=int(r['T']);k,u=norm(m,s);remain.append((m,s,k,u))
assert len(remain)==61
assert all(any(k==k0 and f&u==f for k0,f,M in W) for m,s,k,u in remain)
assert all(any(k==W[i][0] and W[i][1]&u==W[i][1] for i in (0,4)) for m,s,k,u in remain)
print('PASS all five palette SAT witnesses, covering 61 survivors; witnesses 0 and 4 suffice.',flush=True)
# No unrestricted witness conclusion until every completion over P is excluded.
# Full labelled completion sets (no antichain needed for independent audit).
raw=Path(sys.argv[1]).read_bytes();assert hashlib.sha256(raw).hexdigest()=='8e33adcded87940efe57ddd28a9295f4338d16e0236d35caebb64fb21b6067fd'
A=np.frombuffer(raw,dtype='<u8'); reason=np.full(len(A),-1,dtype=np.int16);rules=[]
for k,f,M in W:
    # Inclusion-minimal additional requirements under presence of F.
    opts=[]
    for u in sorted({m&~f for m in M},key=lambda x:(x.bit_count(),x)):
        if not any(v&u==v for v in opts):opts.append(u)
    for pm in maps:
        ff=image(f,pm);mm=tuple(sorted(image(m,pm) for m in opts));rules.append((ff,mm))
        idxs=np.flatnonzero((reason<0)&((A&ff)==ff))
        for m in mm:
            if not len(idxs):break
            idxs=idxs[(A[idxs]&m)!=m]
        reason[idxs]=len(rules)-1
out=np.flatnonzero(reason>=0)
# Check every excluded mask against all full completion masks of its literal relabelled diagram.
for j in np.unique(reason[out]):
    wi,pi=divmod(int(j),24);k,f,M=W[wi];pm=maps[pi];a=A[reason==j]
    assert np.all((a&image(f,pm))==image(f,pm))
    for m in M:
        mm=image(m,pm);assert np.all((a&mm)!=mm)
mono=sum(1<<ix[(a,)*4] for a in P);bounded=int(np.count_nonzero((A[out]&mono)==0))
print('Unrestricted exact reuse:',len(rules),'labelled rules;',len(out),'new non-AP orbits;',bounded,'bounded;',len(out)-bounded,'unbounded',flush=True)
with open('palette_sat_unrestricted_exclusions.tsv','w') as f:
    f.write('mask\twitness\tcolour_permutation_index\n')
    for i in out:
        wi,pi=divmod(int(reason[i]),24);f.write(f'{int(A[i])}\t{wi}\t{pi}\n')
