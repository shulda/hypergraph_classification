"""Independent audit and merge of explicit witnesses learned in wave2.
Every row is checked against full factor and completion enumeration, not SAT output.
"""
import argparse,json,sys,time
from pathlib import Path
from collections import Counter
sys.path[:0]=['.','coverage']
from audit_cubes import data,perms,image
from run_shards import sha
p=argparse.ArgumentParser();p.add_argument('corpus');p.add_argument('out');p.add_argument('sources',nargs='+');a=p.parse_args();start=time.monotonic()
K={tuple(l.split()) for l in open(a.corpus)};old=len(K);C=Counter();seen=set();targets=set()
for file in a.sources:
 for l in open(file):
  r=json.loads(l);m=r['mask'];F,M=data(r);H=r['H']
  assert F==r['F'] and not F&H and not m&H and all(s&H for s in M)
  assert m==min(image(m,p) for p in perms)
  C[(r['kind'],r['n'])]+=1;targets.add(m)
  K.update(('N',str(image(F,p)),str(image(H,p))) for p in perms)
print('PASS',dict(C),'rows',sum(C.values()),'distinct masks',len(targets),'old cubes',old,'new total',len(K),'delta',len(K)-old,'seconds',round(time.monotonic()-start,3),flush=True)
with open(a.out,'w') as f:
 for k,x,y in sorted(K,key=lambda r:((int(r[1])|int(r[2])).bit_count(),r)):f.write(f'{k}\t{x}\t{y}\n')
print('sha256',sha(Path(a.out)))
