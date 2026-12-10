"""Expand colour images and remove subsumed cubes, retaining proof provenance by source orbit.
Input compiler output gives all minimal hitting sets; audit must check before using counts.
"""
import sys,json,time
sys.path.insert(0,'.')
from learn4 import PERMS,image
from functools import lru_cache
from collections import defaultdict
start=time.monotonic()
@lru_cache(None)
def imgs(m):return tuple(image(m,p) for p in PERMS)
G=defaultdict(set)
for r in map(json.loads,open('coverage/mono_cubes.jsonl')):
 fs=imgs(r['F'])
 for h in r['H']:
  for f,h in zip(fs,imgs(h)):G[h].add(f)
print('distinct expanded cubes',sum(map(len,G.values())),'H keys',len(G),'cached masks',imgs.cache_info(),'elapsed',round(time.monotonic()-start,3),flush=True)
K={};n=0
for h,fs in sorted(G.items(),key=lambda x:(x[0].bit_count(),x[0])):
 subs=[];s=h
 while True:
  if s!=h:subs.extend(K.get(s,()))
  if not s:break
  s=(s-1)&h
 out=[]
 for f in sorted(fs,key=lambda x:(x.bit_count(),x)):
  if any(k&f==k for k in subs) or any(k&f==k for k in out):continue
  out.append(f)
 if out:K[h]=out;n+=len(out)
print('subsumption cubes',n,'H keys',len(K),'elapsed',round(time.monotonic()-start,3),flush=True)
with open('coverage/mono_reduced.tsv','w') as f:
 for h,fs in K.items():
  for a in fs:f.write(f'N\t{a}\t{h}\n')
