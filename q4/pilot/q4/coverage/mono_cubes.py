"""Compile the complete monochromatic sparse-obstruction filter, q=4.
Any failure has a witness with <=4 special ordered edge labels by finite Helly
on the loop colours. Enumerate t=0, default pair p up to S3 x side swap,
and specials modulo its stabilizer. All emitted cubes have explicit certificates.
"""
from itertools import combinations as C, combinations_with_replacement as CR, permutations,product
import sys,json,time
sys.path.insert(0,'.')
from learn4 import P,T,bit,PERMS,image
L=list(product(P,repeat=2));FULL=(1<<35)-1

def ibits(x):
 while x:
  b=x&-x;yield b;x-=b
# t fixed at 0; action of S3 on other colours, plus global exchange of factors.
acts=[]
for p in permutations(P):
 if p[0]!=0:continue
 for sw in (False,True):acts.append([L.index((p[b],p[a]) if sw else (p[a],p[b])) for a,b in L])

def transversals(M):
 if 0 in M:return []
 out=[]
 for h in sorted({a|b|c|d for a,b,c,d in product(*(tuple(ibits(m)) for m in M))},key=lambda x:(x.bit_count(),x)):
  if not any(x&h==x for x in out):out.append(h)
 return out

def derive(p,U):
 W=[L[p]]+[L[i] for i in U]
 F=bit((0,0,0,0))
 for j in (0,1):
  for a,b in CR(sorted({r[j] for r in W}),2):F|=bit((0,W[0][j],a,b))
 M=[0]*4
 for d in P:
  for r in W:M[d]|=bit((*r,d,d))
 return F,[m&~F for m in M]

if __name__=='__main__':
 start=time.monotonic();tested=0;good=0;hc=0;orbits=0;count=0
 with open('coverage/mono_cubes.jsonl','w') as f:
  for p in range(16):
   if any(a[p]<p for a in acts):continue
   stab=[a for a in acts if a[p]==p]
   for k in range(5):
    for U in C([i for i in range(16) if i!=p],k):
     if any(tuple(sorted(a[i] for i in U))<U for a in stab):continue
     if all(L[i][0]==L[i][1] for i in (p,*U)):continue
     tested+=1;F,M=derive(p,U)
     H=transversals(M)
     if H:
      f.write(json.dumps(dict(t=0,p=L[p],U=[L[i] for i in U],F=F,H=H))+'\n');good+=1;hc+=len(H)
   f.flush();print('default',L[p],'patterns',tested,'nontrivial',good,'cubes',hc,'time',round(time.monotonic()-start,3),flush=True)
 print('COMPLETE',tested,good,hc,'time',round(time.monotonic()-start,3),flush=True)
