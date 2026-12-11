#!/usr/bin/env python3
"""Parity-free block Ramsey templates; emits exact rules for existing filter.
See BLOCK_TRANSFER.md for proof. All colour choices in P, no parity condition.
"""
from itertools import combinations as C, combinations_with_replacement as CR, product
from pathlib import Path
import json,sys
P=tuple(range(4));T=tuple(CR(P,4));ix={t:i for i,t in enumerate(T)}
def bit(*x):return 1<<ix[tuple(sorted(x))]
def union(types):
    m=0
    for t in types:m|=bit(*t)
    return m

def template(kind,s,D,u=None,v=None,w=None):
    # W[i,j] is a set of unordered link-colour pairs, including i=j.
    diag=[(s,s)];DD=list(CR(D,2));sD=[(s,a) for a in D]
    F=[(s,s,s,s)]+[(s,s,a,b) for a,b in DD]
    if kind=='pair':
        n=4;W={(i,i):diag for i in range(n)}
        for i,j in C(range(n),2):W[i,j]=DD if i//2==j//2 else sD
    else:
        n=2;W={(0,0):diag+DD,(1,1):diag+DD,(0,1):[(s,u)]}
        F += [(s,s,u,u)]
        if kind=='mono':
            F += [(v,)*4,(s,s,v,v)]
            for a in D:F += [(s,s,a,v),(u,u,v,a)]
        elif kind=='ordered':
            F += [(v,v,v,w),(v,v,w,w)]
            for t in (v,w):
                F += [(s,s,t,t)]
                for a in D:F += [(s,s,a,t),(u,u,t,a)]
            F += [(s,s,v,w)]
        else:raise ValueError(kind)
    f=union(F);terms=[]
    for z in product(P,repeat=n):
        m=union((a,b,z[i],z[j]) for (i,j),R in W.items() for a,b in R)&~f
        if m==0:return None
        terms.append(m)
    minimal=[]
    for m in sorted(set(terms),key=lambda x:(x.bit_count(),x)):
        if not any(m&k==k for k in minimal):minimal.append(m)
    return f,tuple(minimal)

def main():
    rules={};tried=0;counts={}
    for s in P:
        others=tuple(a for a in P if a!=s)
        for k in range(1,4):
            for D in C(others,k):
                opts=[('pair',s,D,None,None,None)]
                # Broaden auxiliary colours beyond D. Distinct from s for transparent proof.
                opts += [('mono',s,D,u,v,None) for u,v in product(others,repeat=2)]
                opts += [('ordered',s,D,u,v,w) for u,v,w in product(others,repeat=3) if v!=w]
                for args in opts:
                    tried+=1;r=template(*args)
                    if r is not None:rules.setdefault(r,args)
    with open('block_sources.jsonl','w') as fs,open('block_rules.txt','w') as fr:
        for i,((f,M),a) in enumerate(sorted(rules.items(),key=lambda x:(x[0][0].bit_count(),x[0]))):
            kind,s,D,u,v,w=a;fs.write(json.dumps(dict(kind=kind,s=s,D=D,u=u,v=v,w=w))+'\n');fr.write(' '.join(map(str,[i,0,f,len(M),*M]))+'\n');counts[kind]=counts.get(kind,0)+1
    print('templates tried',tried,'distinct nontrivial labelled rules',len(rules),'by representative kind',counts,flush=True)
if __name__=='__main__':main()
