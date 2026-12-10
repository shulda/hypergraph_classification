"""Independent Burnside count of pair-labelled patterns modulo S_n x S_4, excluding all-diagonal patterns."""
from itertools import combinations as C, combinations_with_replacement as CR, permutations
from math import prod, factorial
P=list(CR(range(4),2));diag=[(i,i) for i in range(4)]
for n in (2,3,4):
 E=list(C(range(n),2));ei={e:i for i,e in enumerate(E)};total=0
 for vp in permutations(range(n)):
  f=[ei[tuple(sorted(vp[i] for i in e))] for e in E];seen=set();lengths=[]
  for i in range(len(f)):
   if i in seen:continue
   k=0
   while i not in seen:seen.add(i);i=f[i];k+=1
   lengths.append(k)
  for p in permutations(range(4)):
   def fixed(l,labels):
    g=list(range(4))
    for _ in range(l):g=[p[x] for x in g]
    return sum(tuple(sorted(g[c] for c in r))==r for r in labels)
   total+=prod(fixed(l,P) for l in lengths)-prod(fixed(l,diag) for l in lengths)
 den=factorial(n)*24;assert total%den==0;cnt=total//den
 assert cnt=={2:1,3:17,4:2108}[n]
 print(n,cnt)
