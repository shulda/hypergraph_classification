"""Independent audit of new cubes and full witness conditions. Run from q4 directory."""
import sys
sys.path.insert(0,'.')
from audit_cubes import audit,data,perms,image
from collections import Counter
from itertools import combinations as C
import json
from pathlib import Path
counts=Counter();seen=set();previous=set()
for p in ('cegar_500.jsonl','cegar_453.jsonl','cegar_808.jsonl'):
 for line in open(p):
  r=json.loads(line)
  if 'F' in r:previous.add(r['certificate']['mask'])
for line in open('newpar.jsonl'):previous.add(json.loads(line)['mask'])
for line in open('local_census/resume.jsonl'):
 r=json.loads(line)
 assert 'F' in r
 audit(r);c=r['certificate'];m=c['mask'];assert m not in seen|previous;seen.add(m);assert m==min(image(m,p) for p in perms)
 if 'exact' in r:
  F,MS=r['exact'];F0,sets=data(c);assert F==F0
  reduced=set(s&~F for s in sets);V=set(MS)
  assert len(V)==len(MS) and V<=reduced and 0 not in V
  assert all(any(v&u==v for v in V) for u in reduced)
  assert all(u&v not in (u,v) for u,v in C(V,2))
  counts['exact']+=1
 counts[c['kind']]+=1
assert len(seen)==119
print('PASS: 119 new canonical non-AP masks; independent cube and full-condition audit:',dict(sorted(counts.items())))
