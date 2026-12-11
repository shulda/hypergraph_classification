#!/usr/bin/env python3
"""Maximal Boolean intervals of the PROVED positive family union, q=3,4.
Not a classification of all q=4 SAP masks. Mask bits are lex multisets, allowed.
Each derivation is a checked consensus; final antichain saturated under consensus.
"""
from itertools import combinations as C, combinations_with_replacement as CR, permutations
from pathlib import Path
import json, time

def catalogue(q):
    P=tuple(range(q)); T=list(CR(P,4)); ix={t:i for i,t in enumerate(T)}; allbits=(1<<len(T))-1
    def mask(ts): return sum(1<<ix[t] for t in set(ts))
    permaps=[tuple(ix[tuple(sorted(p[x] for x in t))] for t in T) for p in permutations(P)]
    def image(m,p): return sum(1<<p[i] for i in range(len(T)) if m>>i&1)
    def orbit(l,h):return {(image(l,p),image(h,p)) for p in permaps}
    reps=[]
    def add(name,l,u):
        assert l&~u==0
        reps.append((name,l,allbits^u))
    add('constant',mask(tuple(sorted((a,b,0,0))) for a,b in CR(P,2)),allbits)
    for k in range(1,q//2+1):
        # choose 0 in first fibre, k in second as completion representatives
        even=[t for t in T if sum(x<k for x in t)%2==0]
        req=[t for t in even if sum(x in (0,k) for x in t)>=2]
        add('parity_'+str(k)+'+'+str(q-k),mask(req),mask(even))
    if q==4:
        even2=[t for t in T if t[0]^t[1]^t[2]^t[3]==0]
        add('parity_rank2',mask(even2),mask(even2))
        def fromstr(s):return mask(tuple(map(int,t)) for t in s.split())
        A=fromstr('0000 0001 0002 0003 0011 0012 0013 0022 0033 0111 0112 0113 1111 1112 1113 1123')
        B=A|fromstr('0133 1133')
        add('rect_A',A,A|fromstr('0222 0333 2222 3333'))
        add('rect_B',B,B|fromstr('0222 0333 1233 1333 2222 2333 3333'))
    return T,allbits,reps,orbit

def subsumes(a,b):return not(a[0]&~b[0] or a[1]&~b[1])
def consensus(a,b):
    clash=(a[0]&b[1])|(a[1]&b[0])
    if not clash or clash&(clash-1):return None
    return ((a[0]|b[0])&~clash,(a[1]|b[1])&~clash)

def run(q):
    T,A,reps,orbit=catalogue(q); start=time.monotonic()
    records=[]; index={}; active=[]
    def insert(v,proof):
        if v in index:return False
        assert not(v[0]&v[1])
        if any(subsumes(records[i]['cube'],v) for i in active):return False
        i=len(records);index[v]=i;records.append(dict(cube=v,proof=proof));active[:]=[j for j in active if not subsumes(v,records[j]['cube'])]+[i];return True
    initial=[]
    for name,l,n in reps:
        images=sorted(orbit(l,n));initial.extend(images)
        for v in images:insert(v,['initial',name])
    initial_count=len(set(initial));rounds=[]
    while True:
        new=0
        for i,j in C(tuple(active),2):
            v=consensus(records[i]['cube'],records[j]['cube'])
            if v is not None:new+=insert(v,['consensus',i,j])
        rounds.append((new,len(active)))
        if not new:break
        assert len(records)<10000,'record cap'
    primes=sorted(records[i]['cube'] for i in active)
    canon=sorted({min(orbit(*v)) for v in primes})
    print('q=',q,'initial labelled',initial_count,'initial orbit templates',len(reps),'rounds',rounds,'records',len(records),'prime labelled',len(primes),'prime orbits',len(canon),'time',round(time.monotonic()-start,5),flush=True)
    rows=[]
    for l,n in canon:
        row=dict(required=[ ''.join(map(str,t)) for i,t in enumerate(T) if l>>i&1],forbidden=[''.join(map(str,t)) for i,t in enumerate(T) if n>>i&1],free=len(T)-(l|n).bit_count(),orbit_size=len(orbit(l,n)),cube=[l,n])
        rows.append(row)
        print(json.dumps(row),flush=True)
    Path(f'q{q}_proof.json').write_text(json.dumps(dict(q=q,initial=[dict(family=name,cube=[l,n]) for name,l,n in reps],records=records,active=active,prime_orbits=rows),indent=2)+'\n')

if __name__=='__main__':
    for q in (3,4):run(q)
