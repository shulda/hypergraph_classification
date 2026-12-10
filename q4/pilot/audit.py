"""Independent check of all recorded 6-vertex witnesses, using explicit tuples."""
from itertools import combinations, combinations_with_replacement, permutations, product
from collections import Counter
from functools import lru_cache
from pathlib import Path
import csv
HERE=Path(__file__).resolve().parent
@lru_cache(None)
def types(q): return list(combinations_with_replacement(range(q),4))
@lru_cache(None)
def allowed(q,m): return {t for i,t in enumerate(types(q)) if m>>i&1}
E=list(combinations(range(4),2)); B=list(combinations(range(4),3)); eindex={e:i for i,e in enumerate(E)}
tripairs=[[eindex[e] for e in combinations(t,2)] for t in B]
counts=Counter()
with (HERE/'six_witnesses.tsv').open() as f:
 for row in csv.DictReader(f,delimiter='\t'):
  q=int(row['q']); m=int(row['allowed_mask_decimal']); T=allowed(q,m)
  a=tuple(map(int,row['link_x_01_02_03_12_13_23'])); b=tuple(map(int,row['link_y_01_02_03_12_13_23'])); t=tuple(map(int,row['base_012_013_023_123']))
  assert tuple(sorted(t)) in T
  for L in (a,b):
   assert all(tuple(sorted([t[i]]+[L[j] for j in js])) in T for i,js in enumerate(tripairs))
  assert (a!=b)==(row['failure']=='AP')
  # Independent exhaustive enumeration of all q^4 candidate completions.
  for z in product(range(q),repeat=4):
   assert not all(tuple(sorted((a[k],b[k],z[i],z[j]))) in T for k,(i,j) in enumerate(E))
  counts[q,row['failure']]+=1
print('All recorded witnesses independently verified:',dict(sorted(counts.items())))
# Burnside counts of K4 edge-label patterns and tetrahedron-set orbits.
for q in range(2,6):
 n=q*(q+1)//2; s=0
 for p in permutations(range(4)):
  f=[eindex[tuple(sorted((p[i],p[j])))] for i,j in E]; seen=set(); k=0
  for i in range(len(f)):
   if i in seen:continue
   k+=1
   while i not in seen: seen.add(i);i=f[i]
  s+=n**k
 print('q=',q,'K4 edge-label orbits=',s//24)
