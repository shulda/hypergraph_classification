"""Independent certificate checker, does not trust the sparse-cube compiler."""
from itertools import combinations as C, combinations_with_replacement as CR, product, permutations
from collections import defaultdict
from functools import lru_cache
import json,sys
P=tuple(range(4));T=list(CR(P,4));ix={t:i for i,t in enumerate(T)}
def bit(t):return 1<<ix[tuple(sorted(t))]
perms=[tuple(ix[tuple(sorted(p[c] for c in t))] for t in T) for p in permutations(P)]
@lru_cache(None)
def images(m):
 return tuple(sum(1<<p[i] for i in range(35) if m>>i&1) for p in perms)
expanded=defaultdict(set);n=0;hs=0
for line in open('coverage/mono_cubes.jsonl'):
 r=json.loads(line);p=tuple(r['p']);W=[p]+list(map(tuple,r['U']));t=r['t'];assert len(set(W))==len(W) and len(W)<=5 and any(a!=b for a,b in W)
 F=bit((t,)*4)
 # Deliberately use all triangle patterns, not the projection shortcut.
 for w in CR(W,3):
  if p not in w:continue
  for j in (0,1):F|=bit((t,*(a[j] for a in w)))
 M=[0]*4
 for d in P:
  for w in W:M[d]|=bit((*w,d,d))
 assert F==r['F']
 for h in r['H']:
  assert not F&h and all(h&m for m in M)
  assert h.bit_count()<=4
  assert all(not all((h^(1<<i))&m for m in M) for i in range(35) if h>>i&1)
  for f,k in zip(images(F),images(h)):expanded[k].add(f)
  hs+=1
 n+=1
K=defaultdict(set)
for line in open('coverage/mono_reduced.tsv'):
 k,f,h=line.split();f=int(f);h=int(h);assert k=='N' and f in expanded[h];K[h].add(f)
# Check every original cube is contained in a retained valid cube.
for h,fs in expanded.items():
 subs=[];s=h
 while True:
  subs.extend(K.get(s,()))
  if s==0:break
  s=(s-1)&h
 for f in fs:assert any(g&f==g for g in subs)
print('PASS',n,'sparse patterns',hs,'hitting sets',sum(map(len,expanded.values())),'distinct labelled cubes',sum(map(len,K.values())),'retained',flush=True)
