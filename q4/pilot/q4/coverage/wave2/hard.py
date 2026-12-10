"""Bounded retry of masks not resolved by the active SAT pilot."""
import sys,time,json
from pathlib import Path
sys.path[:0]=['.','coverage']
import sat4
from learn4 import finite
D=Path('coverage/wave2');start=time.monotonic()
with (D/'hard.jsonl').open('w') as f:
 for r in map(json.loads,(D/'hard_input.jsonl').open()):
  if time.monotonic()-start>=10:break
  m=r['mask'];w=None
  for n in (6,7):
   if time.monotonic()-start>=10:break
   status,w=sat4.run(m,n,None,500);print(m,n,status,round(time.monotonic()-start,3),flush=True)
   if w:break
  if w:
   F,H=finite(m,w['n'],w['a'],w['b'],w['t']);w.update(F=F,H=H,kind='HARD_SAT');f.write(json.dumps(w)+'\n');f.flush()
