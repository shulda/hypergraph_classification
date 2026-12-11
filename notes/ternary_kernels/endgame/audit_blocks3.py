"""Independent local legality and full-colour CSP verification (three times two groups)."""
from itertools import combinations as C, combinations_with_replacement as CR, product
import sys,numpy as np,hashlib
P=tuple(range(4));T=tuple(CR(P,4));ix={t:i for i,t in enumerate(T)}
mono=sum(1<<ix[(a,)*4] for a in P)
def audit(row):
 m,t,*rest=row;x,y=rest[:6],rest[6];allowed={v for i,v in enumerate(T) if m>>i&1}
 ok=lambda z:tuple(sorted(z)) in allowed
 def p3(i,j):return [a for a in P if x[i if i==j else i+j+2]>>a&1]
 def p2(i,j):return [a for a in P if y>>(4*(2*i if i==j else 1)+a)&1]
 assert ok([t]*4)
 # Check link legality independently of the maximal palette search.
 for h,fn in [(3,p3),(2,p2)]:
  for i,j,k in CR(range(h),3):
   assert all(ok([t,a,b,c]) for a,b,c in product(fn(i,j),fn(i,k),fn(j,k)))
 groups=list(product(range(3),range(2)))
 w={(i,j):list(product(p3(groups[i][0],groups[j][0]),p2(groups[i][1],groups[j][1]))) for i in range(6) for j in range(i,6)}
 assert all(w.values()) and any(a!=b for L in w.values() for a,b in L)
 # Direct enumeration with prefix pruning; use full palette, no parity assumptions.
 rel={ij:{(u,v) for u,v in product(P,repeat=2) if all(ok([a,b,u,v]) for a,b in L)} for ij,L in w.items()}
 z=[]
 def rec():
  k=len(z)
  if k==6:return True
  for d in P:
   if (d,d) in rel[k,k] and all((v,d) in rel[i,k] for i,v in enumerate(z)):
    z.append(d)
    if rec():return True
    z.pop()
  return False
 assert not rec(), row
if __name__=='__main__':
 pool=np.fromfile(sys.argv[1],dtype='<u8');seen=set()
 for l in open(sys.argv[2]):
  r=tuple(map(int,l.split()));m=r[0];assert m not in seen;seen.add(m);audit(r)
 assert seen<=set(map(int,pool));rem=np.array([m for m in pool if int(m) not in seen],dtype='<u8');rem.tofile(sys.argv[3]);print('PASS',len(seen),'block witnesses; remaining',len(rem),'unbounded',int(np.count_nonzero(rem&mono)),'sha256',hashlib.sha256(rem.tobytes()).hexdigest())
