"""Verify target SAT certificates, learned cube coverage, and merge."""
import json,sys,time
from pathlib import Path
from collections import Counter
sys.path[:0]=['.','coverage']
from audit_cubes import data,perms,image
from run_shards import sha
root=Path('coverage/next');start=time.monotonic();K={tuple(l.split()) for l in (root/'cubes_wave.tsv').open()};new=set();seen=set();c=Counter();sample=list(map(int,(root/'target_sample.txt').read_text().split()));assert len(sample)==240 and len(set(sample))==240
for line in (root/'target_wave.jsonl').open():
 r=json.loads(line);assert r['kind']=='SAT';m=r['mask'];assert m in sample and m not in seen;seen.add(m);F,M=data(r);H=r['H'];assert F==r['F'] and not F&H and not m&H and all(s&H for s in M);c[r['n']]+=1;new.update((image(F,p),image(H,p)) for p in perms)
covered=[m for m in sample if any(m&f==f and not m&h for f,h in new)];assert set(covered)>=seen
assert c=={5:218,6:6} and set(sample[:230])<=set(covered)
K.update(('N',str(f),str(h)) for f,h in new)
with (root/'cubes_wave_sat.tsv').open('w') as f:
 for k,x,y in sorted(K,key=lambda r:((int(r[1])|int(r[2])).bit_count(),r)):f.write(f'{k}\t{x}\t{y}\n')
print('PASS',dict(c),'verified SAT certificates',len(seen),'covered sample',len(covered),'total corpus',len(K),'elapsed',round(time.monotonic()-start,3));print('corpus hash',sha(root/'cubes_wave_sat.tsv'))
