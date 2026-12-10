"""Ancillary orbit counts for proved constant and rank-one parity families."""
from learn4 import P,T,bit,PERMS,image,C,CR,permutations,product
from functools import reduce
from operator import or_

def cycles(p):
    seen=set();O=[]
    for i in range(len(p)):
        if i in seen:continue
        q=[];j=i
        while j not in seen:seen.add(j);q.append(j);j=p[j]
        O.append(q)
    return O
F=[sum(bit((a,b,c,c)) for a,b in CR(P,2)) for c in P]
s=0
for p,pm in zip(permutations(P),PERMS):
    R=[reduce(or_,(F[c] for c in o)) for o in cycles(p)];B=[sum(1<<j for j in o) for o in cycles(pm)]
    for k in range(1,len(R)+1):
        for rr in C(R,k):
            x=reduce(or_,rr);s+=(-1)**(k+1)*2**sum(not(x&b) for b in B)
assert s%24==0 and s//24==5593616
print('constant orbits',s//24)
for D,expected in [((0,),268),((0,1),72)]:
    pi=lambda x:int(x in D);even={t for t in T if sum(map(pi,t))%2==0};S=set()
    for d,e in product(D,tuple(x for x in P if x not in D)):
        req={t for t in even if sum(x in (d,e) for x in t)>=2};opt=sorted(even-req);f=sum(bit(t) for t in req)
        for k in range(1<<len(opt)):
            m=f|sum(bit(t) for i,t in enumerate(opt) if k>>i&1);S.add(min(image(m,p) for p in PERMS))
    assert len(S)==expected;print('rank-one split',len(D),len(S))
