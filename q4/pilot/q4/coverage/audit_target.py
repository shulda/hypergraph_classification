"""Independent target-witness audit and coverage of the entire target sample."""
import sys,json,time
sys.path.insert(0,'.')
from audit_cubes import audit,perms,image
from collections import Counter
start=time.monotonic();K=set();c=Counter();seen=set()
for r in map(json.loads,open('coverage/target_witnesses.jsonl')):
 assert 'F' in r;audit(r);w=r['certificate'];m=w['mask'];assert m not in seen;seen.add(m);c[w['kind'],w.get('n')]+=1
 K|={(image(r['F'],p),image(r['H'],p)) for p in perms}
samples=list(map(int,open('coverage/target_sample.txt')));assert len(set(samples))==120
assert all(any(m&f==f and not m&h for f,h in K) for m in samples)
print('PASS',dict(c),'verified explicit witnesses',len(seen),'all 120 targets covered','labelled cubes',len(K),'sec',round(time.monotonic()-start,3))
with open('coverage/target_cubes.tsv','w') as f:
 for a,b in sorted(K):f.write(f'N\t{a}\t{b}\n')
