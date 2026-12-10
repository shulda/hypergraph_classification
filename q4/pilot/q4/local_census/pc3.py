"""Search for path-consistent three-colour fibre relations with 2-Helly row sets, outside known SAP families."""
import sys
sys.path.insert(0,'..')
import anchor4 as z3
from census import *
import re,argparse
OR,AND,NOT=z3.OR,z3.AND,z3.NOT
ordered=list(product(P,repeat=2)); Z=(0,1,2)
X=lambda t:'X'+str(ix[tuple(sorted(t))])
def s(p,u,v):return 'S'+str(li[tuple(sorted(p))])+'_'+str(min(u,v))+str(max(u,v))
def bits(m):
 while m:b=m&-m;yield b.bit_length()-1;m-=b
def run(ms):
 st=[f'(set-option :timeout {ms})','(set-logic QF_FD)']
 names=['X'+str(i) for i in range(35)]+[s(p,u,v) for p in L for u,v in CR(Z,2)]
 st+=['(declare-const '+name+' Bool)' for name in names]
 def add(x):st.append('(assert '+x+')')
 for p in L:
  add(OR(s(p,u,v) for u,v in CR(Z,2)))
  for u,v in CR(Z,2):add(OR([NOT(s(p,u,v)),X((*p,u,v))]))
 for i,j,k in CR(range(16),3):
  ps=[ordered[l] for l in (i,j,k)];a=[p[0] for p in ps];b=[p[1] for p in ps];name=f'C{i}_{j}_{k}'
  st.append('(declare-const '+name+' Bool)');add('(= '+name+' '+OR(AND([X((t,*a)),X((t,*b))]) for t in P)+')')
  for p,q,r in set(permutations(tuple(ps))):
   for u,v in product(Z,repeat=2):add(OR([NOT(name),NOT(s(r,u,v))]+[AND([s(p,u,w),s(q,w,v)]) for w in Z]))
 # For a three-element universe, pairwise intersecting nonempty subsets
 # fail Helly iff they include all three distinct two-element subsets.
 # Rows of the symmetric S_p are the only unary domains used by greedy extension.
 row_exists=[]
 for U in C(Z,2):
  U=set(U);name='row'+''.join(str(c) for c in sorted(U))
  st.append('(declare-const '+name+' Bool)')
  add('(= '+name+' '+OR(AND(s(p,u,v) if v in U else NOT(s(p,u,v)) for v in Z) for p in L for u in Z)+')')
  row_exists.append(name)
 add(NOT(AND(row_exists)))
 # exclude known families, not all parity quotients
 for f in const:add(OR(NOT('X'+str(i)) for i in bits(f)))
 for pi in range(1,8):
  odd=[X(t) for t in T if sum((pi>>c)&1 for c in t)%2]
  for d,e in product(P,repeat=2):
   if (pi>>d)&1 or not (pi>>e)&1:continue
   req=[NOT(X(t)) for t in T if sum((pi>>c)&1 for c in t)%2==0 and sum(c in (d,e) for c in t)>=2]
   add(OR(odd+req))
 add(OR(NOT(X(t)) if t[0]^t[1]^t[2]^t[3]==0 else X(t) for t in T))
 cubes=set()
 for r in map(json.loads,open('strategies.jsonl')):
  F=r['F'];H=FULL^(F|r['free'])
  for p in perms:cubes.add((image(F,p),image(H,p)))
 for F,H in sorted(cubes):add(OR([NOT('X'+str(i)) for i in bits(F)]+['X'+str(i) for i in bits(H)]))
 # With a fixed completion palette only its setwise stabilizer can be used to canonicalize masks.
 for pp,p in zip(permutations(P),perms):
  if set(pp[:3])!=set(Z):continue
  bv=lambda seq:'(concat '+' '.join(f'(ite X{i} #b1 #b0)' for i in seq)+')'
  add('(bvule '+bv(list(reversed(range(35))))+' '+bv([p[i] for i in reversed(range(35))])+')')
 cfg=z3.mkcfg();ctx=z3.mkctx(cfg);z3.delcfg(cfg)
 try:
  start=time.monotonic();out=z3.ev(ctx,('\n'.join(st)+'\n(check-sat)').encode()).decode().strip();print(out,round(time.monotonic()-start,3),flush=True)
  if out=='sat':
   vals=z3.ev(ctx,('(get-value ('+' '.join(names)+'))').encode()).decode();yes=set(re.findall(r'\((\w+) true\)',vals));m=sum(1<<i for i in range(35) if 'X'+str(i) in yes)
   rels={p:{(u,v) for u,v in product(Z,repeat=2) if s(p,u,v) in yes} for p in L};Tm={t for i,t in enumerate(T) if m>>i&1}
   for p,R in rels.items():assert R and all(tuple(sorted((*p,u,v))) in Tm for u,v in R)
   for p,q,r in product(ordered,repeat=3):
    if not any(tuple(sorted((t,p[0],q[0],r[0]))) in Tm and tuple(sorted((t,p[1],q[1],r[1]))) in Tm for t in P):continue
    for u,v in rels[tuple(sorted(r))]:assert any((u,w) in rels[tuple(sorted(p))] and (w,v) in rels[tuple(sorted(q))] for w in Z)
   rows={frozenset(v for v in Z if (u,v) in rels[p]) for p in L for u in Z};assert not all(frozenset(U) in rows for U in C(Z,2))
   out=dict(mask=m,canonical=canon(m),relations=[sorted(rels[p]) for p in L]);print('VERIFIED',out,flush=True)
   with open('pc3_cert.jsonl','a') as f:f.write(json.dumps(out)+'\n')
 finally:z3.delctx(ctx)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--ms',type=int,default=5000);run(p.parse_args().ms)
