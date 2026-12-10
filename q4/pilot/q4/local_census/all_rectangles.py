"""Symbolic search for local rectangle SAP outside constant and 2-palette families.
UNSAT is a solver result only; SAT models are verified directly.
"""
import sys
sys.path.insert(0,'..')
import anchor4 as z3
from census import *
import re,argparse
OR,AND,NOT=z3.OR,z3.AND,z3.NOT
L2=list(product(P,repeat=2))
X=lambda i:f'X{i}'
def bits(m):
 while m:b=m&-m;yield b.bit_length()-1;m-=b
def cert(m,Ds):
 # Independent direct checks of rectangle and clique conditions.
 Tm={t for i,t in enumerate(T) if m>>i&1}
 for (a,b),D in zip(L2,Ds):
  assert D and all(tuple(sorted((a,b,u,v))) in Tm for u,v in product(D,repeat=2))
 B={(a,b):{c for c in P if any(tuple(sorted((a,b,c,d))) in Tm for d in P)} for a,b in L2}
 for k in range(2,5):
  for Q in C(range(16),k):
   if all(B[L2[i][0],L2[j][0]]&B[L2[i][1],L2[j][1]] for i,j in C(Q,2)):
    assert set.intersection(*(set(Ds[i]) for i in Q)),(m,Ds,Q)
 return True

def run(ms):
 st=[f'(set-option :timeout {ms})','(set-logic QF_FD)']
 names=[X(i) for i in range(35)]+[f'D{p}_{d}' for p in range(16) for d in P]
 st += ['(declare-const '+n+' Bool)' for n in names]
 def add(s):st.append('(assert '+s+')')
 for p,(a,b) in enumerate(L2):
  add(OR(f'D{p}_{d}' for d in P))
  for d,e in CR(P,2):add(OR([NOT(f'D{p}_{d}'),NOT(f'D{p}_{e}'),X(ix[tuple(sorted((a,b,d,e)))])]))
 B={}
 for a,b in CR(P,2):
  for t in P:
   name=f'B{a}{b}{t}';st.append('(declare-const '+name+' Bool)');add('(= '+name+' '+OR(X(i) for i in bits(sum({bit((a,b,t,s)) for s in P})))+')');B[a,b,t]=B[b,a,t]=name
 adj={}
 for i,j in C(range(16),2):
  a,b=L2[i];c,d=L2[j];name=f'C{i}_{j}';st.append('(declare-const '+name+' Bool)');add('(= '+name+' '+OR(AND([B[a,c,t],B[b,d,t]]) for t in P)+')');adj[i,j]=name
 for k in range(2,5):
  for Q in C(range(16),k):
   add(OR([NOT(adj[i,j]) for i,j in C(Q,2)]+[AND(f'D{i}_{d}' for i in Q) for d in P]))
 for f in const:add(OR(NOT(X(i)) for i in bits(f)))
 cubes=set()
 for r in map(json.loads,open('strategies.jsonl')):
  F=r['F'];H=FULL^(F|r['free'])
  for p in perms:cubes.add((image(F,p),image(H,p)))
 for F,H in sorted(cubes):add(OR([NOT(X(i)) for i in bits(F)]+[X(i) for i in bits(H)]))
 # quotient colour symmetry on masks; D variables may be chosen freely for that representative.
 def bv(seq):return '(concat '+' '.join(f'(ite X{i} #b1 #b0)' for i in seq)+')'
 base=bv(list(reversed(range(35))))
 for p in perms[1:]:add('(bvule '+base+' '+bv([p[i] for i in reversed(range(35))])+')')
 cfg=z3.mkcfg();ctx=z3.mkctx(cfg);z3.delcfg(cfg)
 try:
  print('exclude',len(cubes),'family cubes; formula chars',len('\n'.join(st)),flush=True)
  start=time.monotonic();out=z3.ev(ctx,('\n'.join(st)+'\n(check-sat)').encode()).decode().strip();print(out,round(time.monotonic()-start,3),flush=True)
  if out=='sat':
   vals=z3.ev(ctx,('(get-value ('+' '.join(names)+'))').encode()).decode();yes=set(re.findall(r'\((\w+) true\)',vals));m=sum(1<<i for i in range(35) if X(i) in yes);Ds=[tuple(d for d in P if f'D{p}_{d}' in yes) for p in range(16)];cert(m,Ds);r=dict(mask=m,sets=Ds);print('VERIFIED',r,flush=True)
   with open('new_rectangles.jsonl','a') as f:f.write(json.dumps(r)+'\n')
 finally:z3.delctx(ctx)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--ms',type=int,default=5000);a=p.parse_args();run(a.ms)
