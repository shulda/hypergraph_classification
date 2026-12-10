from itertools import combinations as C, combinations_with_replacement as CR, product, permutations
from collections import Counter
from pathlib import Path
import json, time, sys
P=tuple(range(4));T=list(CR(P,4));ix={t:i for i,t in enumerate(T)};L=list(CR(P,2));li={p:i for i,p in enumerate(L)};FULL=(1<<35)-1
def bit(t):return 1<<ix[tuple(sorted(t))]
# F: tetrahedra required by the specified rectangle, B: supports for joint incident types.
req=[[0]+[sum({bit((*p,d,e)) for d,e in CR([c for c in (0,1) if s>>c&1],2)}) for s in (1,2,3)] for p in L]
B={(a,b,t):sum({bit((a,b,t,u)) for u in P}) for a,b,t in product(P,repeat=3)}
conf={}
for i,j in C(range(10),2):
 a,b=L[i];c,d=L[j]
 conf[i,j]=conf[j,i]=tuple(set((B[a,c,t],B[b,d,t]) for t in P)|set((B[a,d,t],B[b,c,t]) for t in P))
# A conflict iff some one of these pairs of support masks has both intersections nonempty.
const=[sum({bit((a,b,c,c)) for a,b in L}) for c in P]
def isconst(m):return any(m&k==k for k in const)
perms=[[ix[tuple(sorted(p[c] for c in t))] for t in T] for p in permutations(P)]
def image(m,p):
 z=0
 while m:b=m&-m;z|=1<<p[b.bit_length()-1];m-=b
 return z
def canon(m):return min(image(m,p) for p in perms)
def safe(m,cs):return not any(m&a and m&b for a,b in cs)

def find_strategies():
 results=[];hist=Counter();before=0
 for ss in product((1,2,3),repeat=len(L)):
  if 1 not in ss or 2 not in ss:continue
  F=0
  for i,s in enumerate(ss):F|=req[i][s]
  if isconst(F):continue # all supersets constant
  cs=tuple(set(w for i,s in enumerate(ss) if s==1 for j,t in enumerate(ss) if t==2 for w in conf[i,j]))
  if not safe(F,cs):continue
  # Delete individual optional bits whose addition is already impossible.
  free=0
  for k in range(35):
   b=1<<k
   if not F&b and safe(F|b,cs) and not isconst(F|b):free|=b
  results.append((ss,F,free,cs));hist[free.bit_count()]+=1;before+=1<<free.bit_count()
 print('strategies',len(results),'free bits',dict(sorted(hist.items())),'raw submasks upper bound',before,flush=True)
 return results
if __name__=='__main__':
 start=time.monotonic();rs=find_strategies()
 with open('strategies.jsonl','w') as f:
  for ss,F,free,cs in rs:f.write(json.dumps(dict(sets=ss,F=F,free=free))+'\n')
 print('elapsed',time.monotonic()-start,flush=True)
 if '--enumerate' in sys.argv:
  masks={};tested=0
  for ss,F,free,cs in rs:
   v=free
   while True:
    m=F|v;tested+=1
    if safe(m,cs) and not isconst(m):masks.setdefault(m,ss)
    if not v:break
    v=(v-1)&free
  reps={}
  for m in sorted(masks):
   c=canon(m)
   reps.setdefault(c,m)
  with open('positive.jsonl','w') as f:
   for c,m in sorted(reps.items()):f.write(json.dumps(dict(mask=c,representative=m,sets=masks[m]))+'\n')
  print('tested',tested,'labelled fixed palette',len(masks),'orbits',len(reps),'elapsed',time.monotonic()-start,flush=True)
