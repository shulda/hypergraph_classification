"""Export all independently auditable cube records, including colour images and positive families."""
import sys,json,time,itertools,struct
sys.path.insert(0,'.')
from learn4 import P,T,bit,PERMS,image,canon,finite,CR,product
from collections import Counter
from functools import reduce
from operator import or_
FULL=(1<<35)-1
S=set(); files=['learned.jsonl','cegar_500.jsonl','cegar_453.jsonl','cegar_808.jsonl','local_census/resume.jsonl']
for f in files:
 for line in open(f):
  r=json.loads(line)
  if 'F' in r:S.add((r['F'],r['H']))
for r in map(json.loads,open('newpar.jsonl')):S.add(canon(*finite(r['mask'],r['n'],r['a'],r['b'],r['t'])))
# AP4: factors are different single-colour triples; hence no identification.
for a,b in itertools.combinations(P,2):S.add(canon(0,reduce(or_,(bit((a,b,u,v)) for u,v in CR(P,2)))))
N={(image(f,p),image(h,p)) for f,h in S for p in PERMS}
K=set()
for c in P:K.add((reduce(or_,(bit((a,b,c,c)) for a,b in CR(P,2))),0))
for D in (frozenset([0]),frozenset([0,1])):
 pi=lambda x:int(x in D)
 H=sum(bit(t) for t in T if sum(map(pi,t))%2)
 for d,e in product(D,set(P)-D):
  F=sum(bit(t) for t in T if sum(map(pi,t))%2==0 and sum(x in (d,e) for x in t)>=2)
  K.add((F,H))
F=sum(bit(t) for t in T if not(t[0]^t[1]^t[2]^t[3]));K.add((F,FULL^F))
for r in map(json.loads,open('local_census/strategies.jsonl')):
 # Optional bits may not be simultaneously compatible. Check full maximal mask.
 from local_census.census import conf,safe,isconst
 ss=r['sets'];F=r['F'];M=F|r['free'];cs=tuple(set(w for i,s in enumerate(ss) if s==1 for j,t in enumerate(ss) if t==2 for w in conf[i,j]))
 assert safe(M,cs) and not isconst(M)
 K.add((F,FULL^M))
K={(image(f,p),image(h,p)) for f,h in K for p in PERMS}
print('negative orbits',len({canon(f,h) for f,h in S}),'negative labelled cubes',len(N),'positive labelled cubes',len(K))
# choose bits for word addressing by weighted frequency of fixed coordinates (short cubes cost most)
weight=[sum(2**(35-(f|h).bit_count()) for f,h in N if (f|h)>>i&1) for i in range(35)]
order=sorted(range(35),key=lambda i:(weight[i],i))
# Put least frequently fixed bits first, most frequently fixed high (prefix).
print('order',order)
# Estimate bitset word updates across all shards, before checking whole-word coverage.
for idx in (6,):
 wmask=sum(1<<i for i in order[:idx]); print('upper word stores',sum(2**(29-((f|h)&~wmask).bit_count()) for f,h in N))
with open('coverage/cubes.tsv','w') as f:
 for kind,D in [('N',N),('P',K)]:
  for a,b in sorted(D,key=lambda x:((x[0]|x[1]).bit_count(),x)):f.write(f'{kind}\t{a}\t{b}\n')
open('coverage/order.txt','w').write(' '.join(map(str,order))+'\n')
