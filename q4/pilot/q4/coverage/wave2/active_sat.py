"""Bounded SAT search with exact reuse on a fixed, disjoint pool.
Every learned cube comes with a full explicit finite AP witness.
"""
import argparse,json,sys,time,itertools,random
from pathlib import Path
sys.path[:0]=['.','coverage']
import sat4
from audit_cubes import data,perms,image
from learn4 import hit
from reuse import Pool,bits,antichain

def run(a):
 start=time.monotonic();xs=list(map(int,Path(a.pool).read_text().split())); assert len(xs)==len(set(xs));pool=Pool(xs);rng=random.Random(a.seed);idx=list(range(len(xs)));rng.shuffle(idx);counts={'calls':0,'sat_calls':0,'base5':0,'base6':0,'open':0,'cubes':0,'covered':0};pending=[];cps=list(itertools.permutations(range(4)))
 with Path(a.out).open('w') as f,Path(a.log).open('w') as log:
  for i in idx:
   if time.monotonic()-start>a.seconds or counts['sat_calls']>=a.calls:break
   if not pool.alive>>i&1:continue
   m=xs[i];counts['calls']+=1;w=None;statuses=[]
   for n in (5,6):
    if time.monotonic()-start>a.seconds or counts['sat_calls']>=a.calls:break
    status,w=sat4.run(m,n,None,a.ms);counts['sat_calls']+=1;statuses.append(status)
    if w:break
   if not w:
    pending.append(m);counts['open']+=1;log.write(json.dumps(dict(mask=m,status=statuses))+'\n');log.flush();continue
   counts[f'base{n}']+=1
   F,M=data(w);terms=antichain(F,M)
   # Always record the direct witness first, then its other exact failures.
   def emit(m,f0,tt,cp):
    _,h=hit(m,f0,tt);r=dict(mask=m,n=n,a=[cp[c] for c in w['a']],b=[cp[c] for c in w['b']],t=[cp[c] for c in w['t']],kind='SAT_REUSE',F=f0,H=h)
    assert f0&m==f0 and not m&h and all(t&h for t in tt)
    gain=sum(pool.remove(image(f0,q),image(h,q)) for q in perms);assert gain>0
    counts['cubes']+=1;counts['covered']+=gain;f.write(json.dumps(r,separators=(',',':'))+'\n');f.flush()
   emit(m,F,terms,cps[0]);log.write(json.dumps(dict(mask=m,status=statuses,n=n))+'\n');log.flush()
   # Bound work per SAT call as well as total work. No completeness claimed.
   lim=counts['cubes']+a.reuse_cap;done=set()
   for p,cp in zip(perms,cps):
    if counts['cubes']>=lim or time.monotonic()-start>a.seconds:break
    ff=image(F,p);tt=tuple(sorted((image(t,p) for t in terms),key=lambda s:(s.bit_count(),s)))
    if (ff,tt) in done:continue
    done.add((ff,tt));bad=pool.exact(ff,tt)
    while bad and counts['cubes']<lim and time.monotonic()-start<a.seconds:
     j=(bad&-bad).bit_length()-1;emit(xs[j],ff,tt,cp);bad&=pool.alive
   if counts['calls']%25==0:print(counts,'elapsed',round(time.monotonic()-start,3),flush=True)
 Path(a.remaining).write_text(''.join(f'{m}\n' for m in pool.remaining()))
 print('END',counts,'remaining',len(xs)-counts['covered'],'elapsed',round(time.monotonic()-start,3),flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('pool');p.add_argument('out');p.add_argument('log');p.add_argument('remaining');p.add_argument('--seed',type=int,required=True);p.add_argument('--seconds',type=float,default=12);p.add_argument('--calls',type=int,default=300);p.add_argument('--ms',type=int,default=200);p.add_argument('--reuse-cap',type=int,default=12);run(p.parse_args())
