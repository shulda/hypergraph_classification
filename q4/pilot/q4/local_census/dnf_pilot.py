"""Compile an actual AP obstruction to its exact positive requirement, rather than one hitting cube."""
import sys
sys.path.insert(0,'..')
from audit_cubes import data
from learn4 import PERMS,image
from collections import Counter
import json,time

def condition(c):
 F,sets=data(c)
 # Under the antecedent F, all types in F are already allowed.
 M=[]
 for m in sorted(set(s&~F for s in sets),key=lambda x:(x.bit_count(),x)):
  if not any(n&m==n for n in M):M.append(m)
 assert 0 not in M # fails at the original mask
 return F,tuple(sorted(M))

def orbit(F,M):return {(image(F,p),tuple(sorted(image(m,p) for m in M))) for p in PERMS}
if __name__=='__main__':
 start=time.monotonic();h=Counter();width=Counter();orbits=set();total=0
 for line in open('../learned.jsonl'):
  r=json.loads(line);F,M=condition(r['certificate']);h[len(M)]+=1;width.update(m.bit_count() for m in M);orbits|=orbit(F,M);total+=1
  if total>=200:break
 print('witnesses',total,'minimal alternatives histogram',dict(sorted(h.items())),'term widths',dict(sorted(width.items())),'condition images',len(orbits),'elapsed',round(time.monotonic()-start,3),flush=True)
