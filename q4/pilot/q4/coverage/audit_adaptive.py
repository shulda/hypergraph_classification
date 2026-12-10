"""Audit actual witnesses, learned subcubes, and the two pilot survivor files."""
import sys,json,time
from itertools import combinations as C,combinations_with_replacement as CR,product
from pathlib import Path
sys.path.insert(0,'.')
from audit_cubes import data,perms,image,bit,P,T
from collections import Counter
start=time.monotonic();learned=[];all_baseline=set();cnt=Counter()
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
for p in (0,1799,3855):
 a=set(map(int,Path(f'coverage/baseline-pilot/{p}.open.txt').read_text().split()));b=set(map(int,Path(f'coverage/adaptive-pilot/{p}.open.txt').read_text().split()));assert a==b
 for kind in ('baseline','adaptive'):
  seen=set()
  for l in open(f'coverage/{kind}-pilot/{p}.neg.jsonl'):
   r=json.loads(l);m=r['mask'];assert m not in seen and m not in a;seen.add(m);cnt[kind]+=1
   F,M=ramsey(r) if r['kind']=='Ramsey' else data(r)
   if kind=='adaptive':
    assert F==r['F'] and not F&r['H'] and not m&r['H'] and all(s&r['H'] for s in M)
    learned.extend((image(F,p),image(r['H'],p)) for p in perms)
  if kind=='baseline':all_baseline|=seen
 assert all(m==min(image(m,p) for p in perms) for m in a)
K=list(set(learned));K.sort(key=lambda c:(c[0]|c[1]).bit_count())
# Check that every baseline negative, whether tested or skipped adaptively, has a learned certificate.
for m in all_baseline:assert any(m&f==f and not m&h for f,h in K),m
print('PASS',dict(cnt),'distinct learned labelled cubes',len(K),'all baseline negatives covered; survivor lists equal','sec',round(time.monotonic()-start,3))
with open('coverage/adaptive_cubes.tsv','w') as f:
 for a,b in sorted(K):f.write(f'N\t{a}\t{b}\n')
