"""Retry singleton-parity masks on balanced cuts, with explicit certificate only."""
import sys,time,json
from pathlib import Path
from itertools import combinations_with_replacement as CR
sys.path[:0]=['.','coverage']
import sat4par
from learn4 import finite
from audit_cubes import data
m=int(sys.argv[1]);D=Path('coverage/wave2');T=list(CR(range(4),4));A=[t for i,t in enumerate(T) if m>>i&1];s=next(s for s in range(4) if all(t.count(s)%2==0 for t in A));start=time.monotonic()
with (D/f'par_{m}.jsonl').open('w') as f:
 for n in range(8,11):
  for k in range(3,n//2+1):
   if time.monotonic()-start>=8:raise SystemExit
   status,w=sat4par.run(m,n,k,600,1<<s);print(m,n,k,status,round(time.monotonic()-start,3),flush=True)
   if w:
    F,H=finite(m,w['n'],w['a'],w['b'],w['t']);w.update(F=F,H=H,kind='PAR_SAT');f.write(json.dumps(w)+'\n');f.flush();raise SystemExit
