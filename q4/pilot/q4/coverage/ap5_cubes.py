"""Exact AP5 obstruction cube compiler: all minimal transversals of completion antichains.
Only emit audited negative certificates; if a search limit is reached, mark incomplete.
"""
from itertools import combinations as C, combinations_with_replacement as CR, permutations,product
import argparse,json,time,sys
sys.path.insert(0,'.')
from learn4 import P,T,bit,PERMS,image,canon
FULL=(1<<35)-1
L=list(product(P,repeat=2))

def minimal(xs,limit):
 out=[]
 for x in sorted(set(xs),key=lambda x:(x.bit_count(),x)):
  if not any(y&x==y for y in out):
   out.append(x)
   if len(out)>limit:raise OverflowError('antichain cap')
 return out

def diagrams():
 for pp in CR(L,3):
  if all(a==b for a,b in pp):continue
  for t in P:
   x=(t,pp)
   # Vertex permutations of a 3-set act as all permutations of its 3 edges.
   if any((p[t],tuple(sorted((p[a],p[b]) if not sw else (p[b],p[a]) for a,b in pp)))<x for p in permutations(P) for sw in (0,1)):continue
   yield t,pp

def sets(t,pp,limit):
 a,b=tuple(x[0] for x in pp),tuple(x[1] for x in pp)
 F=bit((t,*a))|bit((t,*b))
 M=minimal(((bit((*pp[0],x,y))|bit((*pp[1],x,z))|bit((*pp[2],y,z)))&~F for x,y,z in product(P,repeat=3)),limit)
 return F,M,a,b

def transversals(M,limit):
 if 0 in M:return []
 H=[0]
 for m in M:
  cand=[]
  for h in H:
   if h&m:cand.append(h);continue
   u=m
   while u:
    b=u&-u;u-=b;cand.append(h|b)
  H=minimal(cand,limit)
 return H

if __name__=='__main__':
 pa=argparse.ArgumentParser();pa.add_argument('--cap',type=int,default=20000);pa.add_argument('--seconds',type=float,default=8);a=pa.parse_args();start=time.monotonic();cnt=0;bad=0;hmax=0;total=0;done=0;D=list(diagrams());print('diagram orbits',len(D),flush=True)
 with open('coverage/ap5_cubes.jsonl','w') as f:
  for i,(t,pp) in enumerate(D):
   if time.monotonic()-start>a.seconds:break
   F,M,aa,bb=sets(t,pp,a.cap)
   try:H=transversals(M,a.cap)
   except OverflowError:bad+=1;print('CAP',i,t,pp,flush=True);continue
   done+=1;hmax=max(hmax,len(H));total+=len(H)
   if H:f.write(json.dumps(dict(t=t,a=aa,b=bb,F=F,H=H,M=M))+'\n');f.flush();cnt+=1
   if i%20==0:print('step',i,'H total',total,'max',hmax,'elapsed',round(time.monotonic()-start,3),flush=True)
 print('complete',done==len(D),'completed diagrams',done,'nontrivial',cnt,'capped',bad,'transversals',total,'max',hmax,'elapsed',round(time.monotonic()-start,3),flush=True)
