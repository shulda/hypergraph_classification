"""Independent per-batch certificate + residual coverage audit, no SAT solver."""
from pathlib import Path
from itertools import combinations_with_replacement as CR,product
import argparse,json,sys,subprocess
sys.path.insert(0,'.')
from audit_cubes import data,perms,image,bit,P
from run_shards import sha

def ramsey(r):
 m,t,U,V=r['mask'],r['t'],r['U'],r['V'];U=[a for a in P if U>>a&1];V=[a for a in P if V>>a&1];assert U and V and any(a!=b for a,b in product(U,V))
 F=bit((t,)*4)
 for W in (U,V):
  for w in CR(W,3):F|=bit((t,*w))
 M=[0]*4
 for d in P:
  for a,b in product(U,V):M[d]|=bit((a,b,d,d))
 assert F&m==F and all(s&~m for s in M)
 return F,M

def main():
 p=argparse.ArgumentParser();p.add_argument('--run',required=True,type=Path);p.add_argument('--corpus',default='coverage/cubes_final.tsv',type=Path);p.add_argument('--merged',required=True,type=Path);p.add_argument('--checker',default='coverage/audit_residual');p.add_argument('--timeout',type=float,default=60);a=p.parse_args();assert a.timeout>0
 root=a.run;meta=json.loads((root/'run.json').read_text());assert meta['corpus']==sha(a.corpus) and meta['order']==sha('coverage/order.txt')
 K={tuple(l.split()) for l in a.corpus.open()};jobs=[];neg=0
 for f in sorted(root.glob('*/done.json')):
  r=json.loads(f.read_text());assert r['input']==meta;i=r['prefix'];assert f.parent.name==f'{i:04d}';paths={}
  for n,s in r['files'].items():
   path=f.parent/n;assert sha(path)==s;paths[path.name]=path
  assert len(paths)==4
  for l in paths[f'{i}.neg.jsonl'].open():
   w=json.loads(l);m=w['mask'];F,M=ramsey(w) if w['kind']=='Ramsey' else data(w);H=w['H'];assert F==w['F'] and not F&H and not m&H and all(s&H for s in M)
   K|={('N',str(image(F,p)),str(image(H,p))) for p in perms};neg+=1
  jobs.append((i,paths[f'{i}.open.txt']))
 a.merged.parent.mkdir(parents=True,exist_ok=True)
 with a.merged.open('w') as f:
  for k,x,y in sorted(K,key=lambda r:((int(r[1])|int(r[2])).bit_count(),r)):f.write(f'{k}\t{x}\t{y}\n')
 print('verified negative records',neg,'merged cubes',len(K),flush=True)
 for i,path in jobs:subprocess.run([a.checker,str(a.merged),str(i),str(path)],check=True,timeout=a.timeout)
 print('PASS: independently verified coverage of',len(jobs),'completed shards',flush=True)
if __name__=='__main__':main()
