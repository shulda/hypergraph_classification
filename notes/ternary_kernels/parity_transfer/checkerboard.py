#!/usr/bin/env python3
"""General independent two-cut / four-part Ramsey construction."""
from itertools import combinations as C, combinations_with_replacement as CR, permutations,product
import json,sys
from functools import lru_cache
P=tuple(range(4));T=tuple(CR(P,4));ix={t:i for i,t in enumerate(T)}
def bit(*x):return 1<<ix[tuple(sorted(x))]
def U(xs):
    m=0
    for x in xs:m|=x
    return m
pm=list(permutations(P));maps=[[ix[tuple(sorted(p[a] for a in t))] for t in T] for p in pm]
subsets=[tuple(a for a in P if m>>a&1) for m in range(1,16)]
def norm(x):
    t,s,r,A,B=x
    return min(x,(t,r,s,B,A))
def permute(x,p):
    t,s,r,A,B=x
    return (p[t],p[s],p[r],tuple(sorted(p[a] for a in A)),tuple(sorted(p[b] for b in B)))
def image(m,p):return U(1<<j for i,j in enumerate(maps[p]) if m>>i&1)
def key(x):return min(norm(permute(x,p)) for p in pm if p[0]==0)
@lru_cache(None)
def tab(A,B):return [[U(bit(a,b,u,v) for a,b in product(A,B)) for v in P] for u in P]
def rule(x):
    t,s,r,A,B=x
    F=U([bit(t,t,t,t),bit(t,s,s,s),bit(t,r,r,r)]+[bit(t,s,a,b) for a,b in CR(A,2)]+[bit(t,r,a,b) for a,b in CR(B,2)])
    tables=[(i,j,tab(A if i%2!=j%2 else (s,),B if ((i%2)^(i//2))!=((j%2)^(j//2)) else (r,))) for i,j in CR(range(4),2)]
    M=set()
    for z in product(P,repeat=4):
        m=U(T[z[i]][z[j]] for i,j,T in tables)&~F
        if not m:return None
        M.add(m)
    terms=[]
    for m in sorted(M,key=lambda m:(m.bit_count(),m)):
        if not any(m&k==k for k in terms):terms.append(m)
    return F,tuple(terms)
def main():
    reps=set();rules={};tried=0;good=0
    # every colour orbit contains a representative with base colour 0.
    for s,r,A,B in product(P,P,subsets,subsets):
        if s==r and A==B==(s,):continue
        reps.add(key((0,s,r,A,B)))
    for x in sorted(reps):
        tried+=1;r=rule(x)
        if r is None:continue
        good+=1;F,M=r
        for i,p in enumerate(pm):
            y=(image(F,i),tuple(sorted((image(m,i) for m in M),key=lambda m:(m.bit_count(),m))))
            rules.setdefault(y,permute(x,p))
    with open('checker_sources.jsonl','w') as fs,open('checker_rules.txt','w') as fr:
        for i,((F,M),(t,s,r,A,B)) in enumerate(sorted(rules.items(),key=lambda x:(x[0][0].bit_count(),x[0]))):
            fs.write(json.dumps(dict(t=t,s=s,r=r,A=A,B=B))+'\n');fr.write(' '.join(map(str,[i,0,F,len(M),*M]))+'\n')
    print('canonical templates',tried,'nontrivial',good,'labelled distinct rules',len(rules),'maxterms',max(len(M) for F,M in rules),flush=True)
if __name__=='__main__':main()
