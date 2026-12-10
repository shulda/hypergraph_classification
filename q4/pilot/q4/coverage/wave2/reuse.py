"""Evaluate exact witness conditions on a fixed pool of masks using bitset columns.
Only explicit non-AP witnesses are output; time/cube caps leave OPEN masks.
All coordinates are lexicographic tetrahedron types; pool consists of canonical masks.
"""
import argparse,json,sys,time,itertools,random
from functools import lru_cache
from pathlib import Path
sys.path[:0]=['.','coverage']
from audit_cubes import data,perms,image
from learn4 import hit

def bits(m):
 while m:
  b=m&-m;yield b.bit_length()-1;m^=b

class Pool:
 def __init__(self,xs):
  self.xs=xs; self.alive=(1<<len(xs))-1
  cols=[bytearray((len(xs)+7)//8) for _ in range(35)]
  for i,m in enumerate(xs):
   for b in bits(m):cols[b][i>>3]|=1<<(i&7)
  self.cols=list(map(lambda x:int.from_bytes(x,'little'),cols))
  self.all=self.alive
 @lru_cache(maxsize=4096)
 def containing(self,m):
  z=self.all
  for i in bits(m):z&=self.cols[i]
  return z
 def avoid(self,m):
  z=self.all
  for i in bits(m):z&=~self.cols[i]
  return z
 def exact(self,F,terms):
  z=self.alive&self.containing(F)
  if not z:return 0
  for t in terms:
   z&=~self.containing(t)
   if not z:break
  return z
 def remove(self,F,H):
  z=self.alive & self.containing(F)&self.avoid(H)
  self.alive^=z
  return z.bit_count()
 def remaining(self):return [self.xs[i] for i in bits(self.alive)]

def antichain(F,M):
 out=[]
 for s in sorted({s&~F for s in M},key=lambda s:(s.bit_count(),s)):
  if not any(t&s==t for t in out):out.append(s)
 return out

def records(paths):
 for path in paths:
  for l in Path(path).open():
   r=json.loads(l);r=r.get('certificate',r)
   if r.get('n',0)>=5 and 'a' in r:yield r

def run(args):
 start=time.monotonic();xs=list(map(int,Path(args.pool).read_text().split())); assert len(xs)==len(set(xs)); pool=Pool(xs)
 # Each source checked once; keep the exact condition, modulo all 24 relabellings.
 # Sort by number of required factor types (cheaper tests and more reusable).
 src=[]
 for r in records(args.sources):
  F,M=data(r);terms=antichain(F,M);src.append((F.bit_count(),F,terms,r))
 src.sort(key=lambda t:(t[0],t[1],t[2])); print('sources',len(src),'pool',len(xs),flush=True)
 colperms=list(itertools.permutations(range(4))); done=set(); count=0; covered=0; visited=0; total_regions=0
 with Path(args.out).open('w') as w:
  for _,F,terms,r in src:
   for p,cp in zip(perms,colperms):
    if time.monotonic()-start>=args.seconds or count>=args.cap:break
    f=image(F,p);tt=tuple(sorted((image(t,p) for t in terms),key=lambda s:(s.bit_count(),s)))
    key=f,tt
    if key in done:continue
    done.add(key);visited+=1
    bad=pool.exact(f,tt)
    if not bad:continue
    total_regions+=1
    # Cover all exact failures in this region, one certified hitting set at a time.
    while bad and count<args.cap and time.monotonic()-start<args.seconds:
     i=(bad&-bad).bit_length()-1;m=xs[i]
     _,h=hit(m,f,tt)
     a,b,t=([cp[c] for c in r[k]] for k in ('a','b','t'))
     row=dict(mask=m,n=r['n'],a=a,b=b,t=t,kind='REUSE',F=f,H=h)
     assert f&m==f and not h&m and all(s&h for s in tt)
     # Mark all colour images, as in previous cube learning. Pool is canonical.
     gain=sum(pool.remove(image(f,q),image(h,q)) for q in perms);assert gain>0
     count+=1;covered+=gain;w.write(json.dumps(row,separators=(',',':'))+'\n');w.flush()
     bad&=pool.alive
   if time.monotonic()-start>=args.seconds or count>=args.cap:break
 Path(args.remaining).write_text(''.join(f'{m}\n' for m in pool.remaining()))
 print('END source_conditions',visited,'nonempty_regions',total_regions,'new_cubes',count,'pool_removed',covered,'remaining',len(xs)-covered,'elapsed',round(time.monotonic()-start,3),'cap',args.cap,flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('pool');p.add_argument('out');p.add_argument('remaining');p.add_argument('sources',nargs='+');p.add_argument('--seconds',type=float,default=10);p.add_argument('--cap',type=int,default=1500);run(p.parse_args())
