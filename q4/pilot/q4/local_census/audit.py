"""Independent exact census and verification of q4 two-colour local rectangles."""
from itertools import combinations as C, combinations_with_replacement as CR, permutations,product
import json
from collections import Counter
P=tuple(range(4));T=list(CR(P,4));L=list(CR(P,2));idx={t:i for i,t in enumerate(T)}
def tm(m):return {t for i,t in enumerate(T) if m>>i&1}
def mask(ts):return sum(1<<idx[t] for t in ts)
def isconst(ts):return any(all(tuple(sorted((a,b,c,c))) in ts for a,b in L) for c in P)
def check(ts,ds):
 for (a,b),D in zip(L,ds):
  if any(tuple(sorted((a,b,u,v))) not in ts for u,v in CR(D,2)):return False
 B={(a,b):{c for c in P if any(tuple(sorted((a,b,c,d))) in ts for d in P)} for a,b in product(P,repeat=2)}
 return all(not ((B[a,c]&B[b,d]) or (B[a,d]&B[b,c])) for (a,b),S in zip(L,ds) if S==(0,) for (c,d),U in zip(L,ds) if U==(1,))
S={(tuple(r['sets']),r['F'],r['free']) for r in map(json.loads,open('strategies.jsonl'))}
actual=set(); allm={}
choices=((0,),(1,),(0,1))
for ds in product(choices,repeat=10):
 if (0,) not in ds or (1,) not in ds:continue
 F={tuple(sorted((*p,*d))) for p,D in zip(L,ds) for d in CR(D,2)}
 if isconst(F) or not check(F,ds):continue
 U=[t for t in T if t not in F and not isconst(F|{t}) and check(F|{t},ds)]
 ss=tuple(choices.index(s)+1 for s in ds);actual.add((ss,mask(F),mask(U)))
 for k in range(len(U)+1):
  for V in C(U,k):
   t=F|set(V)
   if check(t,ds) and not isconst(t):allm.setdefault(mask(t),set()).add(ss)
assert S==actual and len(S)==6 and len(allm)==544
# Independent orbit removal and count the number of palettes admitting each labelled orbit.
def orbit(m):return {mask({tuple(sorted(p[c] for c in t)) for t in tm(m)}) for p in permutations(P)}
remaining=set(allm);orbits={}
while remaining:
 m=min(remaining);O=orbit(m);orbits[min(O)]=len(O);remaining-=O
assert len(orbits)==138
rows=list(map(json.loads,open('positive.jsonl')))
assert {r['mask'] for r in rows}==set(orbits) and len(rows)==len(orbits)
for r in rows:
 assert tuple(r['sets']) in allm[r['representative']] and r['mask']==min(orbit(r['representative']))
 assert not any(all(sum((pi>>c)&1 for c in t)%2==0 for t in tm(r['mask'])) for pi in range(1,8))
# First strategy orbit (16 required, four optional); second (18 required, seven optional).
small={min(orbit(m)) for m,ss in allm.items() if any(sum(s!=3 for s in x)==3 for x in ss)}
large={min(orbit(m)) for m,ss in allm.items() if any(sum(s!=3 for s in x)==2 for x in ss)}
assert len(small)==10 and len(large)==128 and not small&large and small|large==set(orbits)
print('PASS: all 6 strategies, 544 labelled masks, 138 nonconstant nonparity orbits (10 + 128).')
print('Orbit sizes:',dict(sorted(Counter(orbits.values()).items())))
