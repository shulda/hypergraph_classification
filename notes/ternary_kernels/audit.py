#!/usr/bin/env python3
"""Independent set-of-literals audit of complete prime-interval census.
No reliance on discovery insertion/subsumption implementation.
"""
from itertools import combinations as C, combinations_with_replacement as CR, permutations
from pathlib import Path
import json

def audit(q):
    data=json.loads(Path(f'q{q}_proof.json').read_text()); P=tuple(range(q)); T=list(CR(P,4)); ix={t:i for i,t in enumerate(T)}; U=set(range(len(T)))
    def lits(l,n):
        assert not l&n and (l|n)<1<<len(T)
        return frozenset([i+1 for i in U if l>>i&1]+[-i-1 for i in U if n>>i&1])
    def rule(req,allowed):
        return frozenset([ix[t]+1 for t in req]+[-ix[t]-1 for t in set(T)-set(allowed)])
    templates={}
    for c in P:
        req={tuple(sorted((c,c,a,b))) for a in P for b in P}; templates.setdefault('constant',set()).add(rule(req,T))
    # all labelled 2-colour quotients, all choices of one representative per fibre
    for k in range(1,q//2+1):
        name='parity_'+str(k)+'+'+str(q-k)
        for A in C(P,k):
            B=set(P)-set(A); even={t for t in T if sum(x in A for x in t)%2==0}
            for a in A:
                for b in B:
                    S={a,b}; req={t for t in even if sum(x in S for x in t)>=2}
                    templates.setdefault(name,set()).add(rule(req,even))
    if q==4:
        even={t for t in T if t[0]^t[1]^t[2]^t[3]==0}
        templates['parity_rank2']={rule(even,even)}
        # derive required types directly from the two fixed rectangle rules
        for name in ('rect_A','rect_B'):
            for p in permutations(P):
                d,e,a,b=p
                req=set()
                for u,v in CR(P,2):
                    ss=({d} if {u,v}=={a} or (name=='rect_A' and {u,v}=={b}) else {e} if {u,v}=={a,b} else {d,e})
                    req|={tuple(sorted((u,v,x,y))) for x in ss for y in ss}
                opt=[(d,a,a,a),(d,b,b,b),(a,a,a,a),(b,b,b,b)]
                if name=='rect_B':opt.extend([(e,a,b,b),(e,b,b,b),(a,b,b,b)])
                upper=req|{tuple(sorted(t)) for t in opt}
                templates.setdefault(name,set()).add(rule(req,upper))
    base=set().union(*templates.values()); records=[]
    for i,r in enumerate(data['records']):
        a=lits(*r['cube']); p=r['proof']
        if p[0]=='initial':assert a in templates[p[1]],(q,i,p)
        else:
            assert p[0]=='consensus' and 0<=p[1]<i and 0<=p[2]<i
            x,y=records[p[1]],records[p[2]]
            conflict={t for t in x if -t in y}
            assert len(conflict)==1
            t=next(iter(conflict)); assert a==(x|y)-{t,-t}
        records.append(a)
    primes={records[i] for i in data['active']}
    assert len(primes)==len(data['active'])
    assert all(any(p<=a for p in primes) for a in base), 'coverage'
    for a,b in C(primes,2):
        assert not(a<=b or b<=a),'subsumption'
        conflict={t for t in a if -t in b}
        if len(conflict)==1:
            t=next(iter(conflict));res=(a|b)-{t,-t}
            assert any(p<=res for p in primes),'unsaturated'
    def orbit(a):
        return {frozenset((1 if s>0 else -1)*(ix[tuple(sorted(p[x] for x in T[abs(s)-1]))]+1) for s in a) for p in permutations(P)}
    rows=[lits(*r['cube']) for r in data['prime_orbits']]
    assert set().union(*(orbit(a) for a in rows))==primes
    assert sum(len(orbit(a)) for a in rows)==len(primes)
    # independent verification of the two expected expanded fibre intervals
    if q==4:
        for name in ('rect_A','rect_B'):
            for a in templates[name]:
                def type_of(i):return T[abs(i)-1]
                # compute all one-bit conflicts with a constant cone; flip free the bit
                expected=set(a)
                for const in templates['constant']:
                    conflict={i for i in a if -i in const}
                    if len(conflict)==1 and (const-{-next(iter(conflict))})<=a:
                        expected-=conflict
                assert frozenset(expected) in primes,(name,expected)
    # Independent cardinality check of the underlying union: Burnside + inclusion-exclusion
    # for the large constant cones, direct finite union for the other small cones.
    const=[frozenset(i-1 for i in a if i>0) for a in templates['constant']]
    pmaps=[tuple(ix[tuple(sorted(p[x] for x in t))] for t in T) for p in permutations(P)]
    const_fixed=0
    for p in pmaps:
        unseen=set(U); cycles=[]
        while unseen:
            j=min(unseen); cyc=set()
            while j not in cyc:cyc.add(j);j=p[j]
            unseen-=cyc; cycles.append(cyc)
        for k in range(1,len(const)+1):
            for sub in C(const,k):
                required=set().union(*sub)
                const_fixed+=(-1)**(k+1)*(1<<sum(not(c&required) for c in cycles))
    assert const_fixed%len(pmaps)==0
    const_orbits=const_fixed//len(pmaps)
    other=set()
    for a in base-templates['constant']:
        req={i-1 for i in a if i>0}; forb={-i-1 for i in a if i<0}; free=sorted(U-req-forb)
        for bits in range(1<<len(free)):
            mask=frozenset(req|{i for j,i in enumerate(free) if bits>>j&1})
            if not any(c<=mask for c in const):other.add(mask)
    count=0
    while other:
        a=other.pop(); O={frozenset(p[i] for i in a) for p in pmaps}
        assert O-{a}<=other
        other-=O;count+=1
    assert (const_orbits,count)==({3:(268,4),4:(5593616,479)}[q])
    print(f'Known union q={q}: {const_orbits} constant orbits + {count} others = {const_orbits+count}',flush=True)
    print(f'PASS q={q}: {len(base)} initial labelled cubes, {len(records)} derivation records, {len(primes)} labelled prime cubes, {len(rows)} orbits',flush=True)

for q in (3,4):audit(q)
