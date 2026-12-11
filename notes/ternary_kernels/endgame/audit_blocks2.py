"""Independent exact audit of all eliminations by the two-part link template."""
from itertools import combinations as C, combinations_with_replacement as CR, product
from pathlib import Path
import sys,numpy as np,hashlib
P=tuple(range(4));T=tuple(CR(P,4));ix={t:i for i,t in enumerate(T)}
mono=sum(1<<ix[(a,)*4] for a in P)
def audit(row):
 m,t,x,y=row;allowed={v for i,v in enumerate(T) if m>>i&1}
 ok=lambda z:tuple(sorted(z)) in allowed
 def pal(x,i,j):return [a for a in P if (x>>(4*(2*i if i==j else 1)+a))&1]
 assert ok([t]*4)
 # Two independent two-part cuts. All 4 joint groups are nonempty.
 groups=list(product(range(2),repeat=2))
 def W(i,j):return list(product(pal(x,groups[i][0],groups[j][0]),pal(y,groups[i][1],groups[j][1])))
 w={(i,j):W(i,j) for i in range(4) for j in range(i,4)}
 assert all(w.values()) and any(a!=b for L in w.values() for a,b in L)
 for i,j,k in CR(range(4),3):
  for side in range(2):
   assert all(ok([t,a[side],b[side],c[side]]) for a,b,c in product(w[i,j],w[i,k],w[j,k]))
 # Full P, including repeated group labels (loops).
 assert not any(all(all(ok([a,b,z[i],z[j]]) for a,b in L) for (i,j),L in w.items()) for z in product(P,repeat=4))
if __name__=='__main__':
 pool=np.fromfile(sys.argv[1],dtype='<u8'); seen=set();rows=[]
 for l in open(sys.argv[2]):
  r=tuple(map(int,l.split()));m=r[0];assert m not in seen;seen.add(m);audit(r);rows.append(r)
 assert seen<=set(map(int,pool));rem=np.array([m for m in pool if int(m) not in seen],dtype='<u8');rem.tofile(sys.argv[3]);print('PASS',len(seen),'block witnesses; remaining',len(rem),'unbounded',int(np.count_nonzero(rem&mono)),'sha256',hashlib.sha256(rem.tobytes()).hexdigest())
