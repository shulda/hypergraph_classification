"""Project S4-invariant cube corpus to fixed masks, for Burnside count."""
from itertools import combinations_with_replacement as CR
from pathlib import Path
import sys,os
T=list(CR(range(4),4));ix={t:i for i,t in enumerate(T)}
P=[((1,0,2,3),6),((1,0,3,2),3),((1,2,0,3),8),((1,2,3,0),6)]
rows=[(k,int(f),int(h)) for k,f,h in (l.split() for l in open(os.getenv('CUBE_FILE','coverage/cubes.tsv')))]
for p,mul in P:
 pm=[ix[tuple(sorted(p[c] for c in t))] for t in T];O=[];seen=set()
 for i in range(len(T)):
  if i in seen:continue
  j=i;o=0
  while j not in seen:seen.add(j);o|=1<<j;j=pm[j]
  O.append(o)
 forced_zero=0
 if os.getenv('BOUNDED_ONLY'):
  mono=sum(1<<ix[(a,)*4] for a in range(4))
  for o in O:
   if o&mono:forced_zero|=o
  O=[o for o in O if not o&mono]
 name=''.join(map(str,p));out=set()
 for k,f,h in rows:
  if f&forced_zero or any(f&o and h&o for o in O):continue
  f1=sum(1<<j for j,o in enumerate(O) if f&o);h1=sum(1<<j for j,o in enumerate(O) if h&o)
  out.add((k,f1,h1))
 with open(f'{os.getenv("FIXED_PREFIX","coverage/fixed")}-{name}.tsv','w') as f:
  f.write(f'{len(O)}\t{mul}\n')
  for k,a,b in sorted(out):f.write(f'{k}\t{a}\t{b}\n')
 print(name,'dimension',len(O),'projected cubes',len(out),flush=True)
