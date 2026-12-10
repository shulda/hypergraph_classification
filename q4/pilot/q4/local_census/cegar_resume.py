"""Resume the q4 prototype with all historical cube seeds and exact witness conditions.
Run from q4/pilot/q4 (or original q4 directory). Explicit external timeout required.
Each negative record is flushed before adding its clauses. No UNSAT is promoted to a theorem.
"""
import sys
sys.path[:0]=['.', 'local_census']
import ceg4 as old
import anchor4 as z3
import sat4par, local4
from learn4 import *
from dnf_pilot import condition,orbit as cond_orbit
from collections import Counter
from pathlib import Path
import time, re, argparse

def main(args):
 start=time.monotonic();st,cubes,naux=old.init_formula(args.maxlen);st=st.replace(':timeout 1000',':timeout 2500',1);initial=len(cubes)
 clauses=[];exacts=set();terms={};counts=Counter();seen=set();passive=[]
 def add(s):clauses.append('(assert '+s+')')
 def add_cube(F,H):
  new=old.orbit(F,H)-cubes
  for f,h in sorted(new):add(old.disj(f,h))
  cubes.update(new)
 def term(m):
  if m.bit_count()==1:return old.X(m)
  if not m:return 'true'
  if m not in terms:
   name=f'Z{m}';terms[m]=name;clauses.append('(declare-const '+name+' Bool)');add('(= '+name+' '+old.AND(old.X(b) for b in old.bits(m))+')')
  return terms[m]
 def add_exact(F,M):
  new=cond_orbit(F,M)-exacts
  for f,ms in sorted(new):add(old.OR([old.NOT(old.X(b)) for b in old.bits(f)]+[term(m) for m in ms]))
  exacts.update(new)
 # Positive-family cubes are not negative witness cubes: they block already settled masks only.
 posc=set()
 for r in map(json.loads,open('local_census/strategies.jsonl')):
  F=r['F'];H=((1<<35)-1)^(F|r['free']);posc|=old.orbit(F,H)
 for F,H in sorted(posc):add(old.disj(F,H))
 for filename in ['learned.jsonl','cegar_500.jsonl','cegar_453.jsonl','cegar_808.jsonl']:
  for line in open(filename):
   r=json.loads(line)
   if 'F' not in r:continue
   if filename=='learned.jsonl' and (r['F']|r['H']).bit_count()>args.maxlen:
    passive.append(r);continue
   add_cube(r['F'],r['H'])
   if filename.startswith('cegar'):seen.add(r['certificate']['mask'])
 for r in map(json.loads,open('newpar.jsonl')):
  F,H=canon(*finite(r['mask'],r['n'],r['a'],r['b'],r['t']));add_cube(F,H);seen.add(r['mask'])
 if args.exact:
  # only short seed conditions; full corpus still loaded as cubes
  for j,line in enumerate(open('learned.jsonl')):
   if j>=args.exact:break
   r=json.loads(line);add_exact(*condition(r['certificate']))
 outpath=Path(args.out)
 if outpath.exists():
  for line in outpath.read_text().splitlines():
   r=json.loads(line)
   if 'F' not in r:continue
   add_cube(r['F'],r['H']);seen.add(r['certificate']['mask'])
   if 'exact' in r:add_exact(r['exact'][0],tuple(r['exact'][1]))
 cfg=z3.mkcfg();ctx=z3.mkctx(cfg);z3.delcfg(cfg)
 ev=lambda x:z3.ev(ctx,x.encode()).decode().strip()
 try:
  print('initial cubes',initial,'all cubes',len(cubes),'exact conditions',len(exacts),'positive cubes',len(posc),'formula chars',len(st)+sum(map(len,clauses)),flush=True)
  assert not ev(st+'\n'+'\n'.join(clauses));clauses.clear()
  print('initialization',round(time.monotonic()-start,3),flush=True)
  with outpath.open('a') as f:
   for i in range(args.iterations):
    if time.monotonic()-start>args.seconds:break
    out=ev('(check-sat)')
    if out!='sat':print('solver',out,flush=True);break
    m=old.model(ev('(get-value ('+' '.join(f'X{i}' for i in range(35))+'))'))
    assert m not in seen;assert m==min(image(m,p) for p in PERMS)
    pos=local4.cert(m)
    if pos:
     print('LOCAL_SAP',pos,flush=True);f.write(json.dumps(dict(kind='LOCAL_SAP',certificate=pos))+'\n');f.flush();break
    r=old.witness(m)
    if not r:
     ts=[t for i,t in enumerate(T) if m>>i&1]
     pi=next((k for k in range(1,8) if all(sum((k>>d)&1 for d in t)%2==0 for t in ts)),None)
     if pi is not None:
      for n in (6,7,8):
       if r or time.monotonic()-start>args.seconds:break
       for k in range(1,n//2+1):
        _,r=sat4par.run(m,n,k,300,pi)
        if r:r['kind']='PARITY_SAT';break
     if not r:
      images=[image(m,p) for p in PERMS]
      match=next((x for x in passive if any(x['F']&u==x['F'] and not x['H']&u for u in images)),None)
      if match is not None:
       add_cube(match['F'],match['H']);assert clauses and not ev('\n'.join(clauses));clauses.clear()
       print('activated passive cube',m,flush=True);continue
      print('OPEN',m,flush=True);f.write(json.dumps(dict(mask=m,kind='OPEN'))+'\n');f.flush();break
    F,H=canon(*(finite(m,r['n'],r['a'],r['b'],r['t']) if 'n' in r else sparse(r)))
    record=dict(F=F,H=H,certificate=r)
    if args.exact and r.get('n',0)<=5:
     f0,ms=condition(r);record['exact']=[f0,ms]
    f.write(json.dumps(record)+'\n');f.flush();seen.add(m)
    add_cube(F,H)
    if 'exact' in record:add_exact(record['exact'][0],record['exact'][1])
    assert clauses and not ev('\n'.join(clauses));clauses.clear()
    counts[r['kind']]+=1
    if i%50==0:print('step',i+1,dict(counts),'exact images',len(exacts),'time',round(time.monotonic()-start,2),flush=True)
  print('end',dict(counts),'time',round(time.monotonic()-start,2),'cubes',len(cubes),'exact images',len(exacts),flush=True)
 finally:z3.delctx(ctx)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--seconds',type=float,default=20);p.add_argument('--iterations',type=int,default=500);p.add_argument('--maxlen',type=int,default=12);p.add_argument('--exact',type=int,default=200);p.add_argument('--out',default='local_census/resume.jsonl');main(p.parse_args())
