"""Independent audit and merge of completed witness rows (including capped shards).
Input from the previously audited corpus. No solver UNSAT credited."""
import argparse,csv,json,sys,time
from collections import Counter
from pathlib import Path
sys.path.insert(0,'.')
from audit_cubes import data,perms,image
from audit_batch import ramsey
from run_shards import sha
p=argparse.ArgumentParser();p.add_argument('--wave',type=Path,required=True);p.add_argument('--corpus',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--witnesses',type=Path,required=True);a=p.parse_args()
start=time.monotonic();K={tuple(l.split()) for l in a.corpus.open()};prior=len(K);ns=Counter();seen=set();rows=[]
for f in sorted(a.wave.glob('*.neg.jsonl')):
 for line in f.open():
  # The wave exited normally (cap or complete); every row must parse.
  r=json.loads(line);m=r['mask'];F,M=ramsey(r) if r['kind']=='Ramsey' else data(r);H=r['H'];assert F==r['F'] and not F&H and not m&H and all(s&H for s in M)
  assert min(image(m,p) for p in perms)==m and m not in seen;seen.add(m);ns[r['kind']]+=1;rows.append(r)
  K.update(('N',str(image(F,p)),str(image(H,p))) for p in perms)
  if len(rows)%5000==0:print('verified',len(rows),'elapsed',round(time.monotonic()-start,3),flush=True)
a.out.parent.mkdir(parents=True,exist_ok=True)
with a.out.open('w') as f:
 for k,x,y in sorted(K,key=lambda r:((int(r[1])|int(r[2])).bit_count(),r)):f.write(f'{k}\t{x}\t{y}\n')
with a.witnesses.open('w') as f:
 for r in rows:f.write(json.dumps(r,separators=(',',':'))+'\n')
print('PASS',dict(ns),'total',len(rows),'old cubes',prior,'new cubes',len(K),'new distinct images',len(K)-prior,'elapsed',round(time.monotonic()-start,3));print('corpus hash',sha(a.out),'witness hash',sha(a.witnesses))
