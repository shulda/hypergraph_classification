"""Bounded SAT search on a reproducible sample of the AP6 residual pilot."""
import sys,json,time,random
from pathlib import Path
sys.path.insert(0,'.')
import sat4,sat4par,sparse4
from learn4 import P,T,PERMS,image,finite,sparse,canon
from collections import Counter
start=time.monotonic();xs=sorted({int(x) for f in Path('coverage/adaptive-pilot').glob('*.open.txt') for x in f.read_text().split()});random.Random(20261210).shuffle(xs);xs=xs[:120]
Path('coverage/target_sample.txt').write_text('\n'.join(map(str,xs))+'\n');counts=Counter();K=set();out='coverage/target_witnesses.jsonl'
with open(out,'w') as f:
 for m in xs:
  if time.monotonic()-start>10:break
  if any(m&F==F and not m&H for F,H in K):counts['covered']+=1;continue
  w=None
  for n in (5,6):
   status,w=sat4.run(m,n,None,250)
   if w:w['kind']='SAT';break
  if w is None:
   try:w=sparse4.find(m,3,'forest',.12)
   except TimeoutError:w=None
  if w is None:
   ts=[t for i,t in enumerate(T) if m>>i&1]
   pi=next((k for k in range(1,8) if all(sum((k>>d)&1 for d in t)%2==0 for t in ts)),None)
   if pi is not None:
    for k in (3,4):
     _,w=sat4par.run(m,8,k,250,pi)
     if w:w['kind']='PARITY_SAT';break
  if w:
   F,H=canon(*(finite(m,w['n'],w['a'],w['b'],w['t']) if 'n' in w else sparse(w)))
   K|={(image(F,p),image(H,p)) for p in PERMS};f.write(json.dumps(dict(F=F,H=H,certificate=w))+'\n');f.flush();counts[w['kind']]+=1
  else:
   f.write(json.dumps(dict(mask=m,kind='OPEN'))+'\n');f.flush();counts['OPEN']+=1;print('OPEN',m,flush=True)
  if sum(counts.values())%20==0:print(dict(counts),'sec',round(time.monotonic()-start,3),flush=True)
print('END',dict(counts),'sec',round(time.monotonic()-start,3),flush=True)
