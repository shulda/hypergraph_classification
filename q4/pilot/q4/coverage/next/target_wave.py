"""Bounded targeted SAT on unbounded AP6 survivor pool. Explicit certificates only."""
import sys,time,json
from pathlib import Path
from collections import Counter
sys.path.insert(0,'.')
import sat4
from learn4 import PERMS,image,finite
start=time.monotonic();xs=list(map(int,open('coverage/next/target_sample.txt')));K=set();c=Counter();path=Path('coverage/next/target_wave.jsonl')
with path.open('w') as f:
 for m in xs:
  if time.monotonic()-start>10:break
  if any(m&F==F and not m&H for F,H in K):c['covered']+=1;continue
  w=None
  for n in (5,6):
   status,w=sat4.run(m,n,None,250)
   if w:break
  if w:
   F,H=finite(m,w['n'],w['a'],w['b'],w['t']);w.update(kind='SAT',F=F,H=H);K.update((image(F,p),image(H,p)) for p in PERMS);f.write(json.dumps(w)+'\n');f.flush();c[f'base{n}']+=1
  else:
   f.write(json.dumps(dict(mask=m,kind='OPEN',status=status))+'\n');f.flush();c['OPEN']+=1;print('OPEN',m,status,flush=True)
  if sum(c.values())%50==0:print(dict(c),'sec',round(time.monotonic()-start,3),flush=True)
print('END',dict(c),'tested or covered',sum(c.values()),'sec',round(time.monotonic()-start,3),flush=True)
