"""Collect existing finite AP witnesses from audited stages. Dedup identical diagrams up to colour and side swaps (not vertex relabelling)."""
from pathlib import Path
from itertools import permutations
import sys,json,time,collections
from glob import glob
from functools import lru_cache
start=time.monotonic()
paths=['coverage/next/target_wave.jsonl','coverage/target_witnesses.jsonl','local_census/resume.jsonl','newpar.jsonl','cegar_500.jsonl','cegar_453.jsonl','cegar_808.jsonl','coverage/wave2/reuse.jsonl','coverage/wave2/hard.jsonl']+sorted(glob('coverage/wave2/sat[0-3].jsonl'))+sorted(glob('coverage/wave2/par_*.jsonl'))
trans=[bytes.maketrans(bytes(range(4)),bytes(p)) for p in permutations(range(4))]
D={};seen=0
for path in paths:
    for i,line in enumerate(open(path),1):
        r=json.loads(line);r=r.get('certificate',r)
        n=r.get('n',0)
        if n<5:continue
        a,b,t=(bytes(r[k]) for k in ('a','b','t'))
        assert a!=b
        key=min((n,*sorted((a.translate(p),b.translate(p))),t.translate(p)) for p in trans)
        if key not in D:D[key]={'file':path,'line':i,'witness':r}
        seen+=1
# Deterministic order, actual witnesses (not changed)
out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=True)
with (out/'sources.jsonl').open('w') as f,(out/'sources.txt').open('w') as g:
    for i,(k,r) in enumerate(sorted(D.items())):
        w=r['witness'];n=w['n'];f.write(json.dumps(r,separators=(',',':'))+'\n');g.write(' '.join(map(str,[i,w['mask'],n,*w['a'],*w['b'],*w['t']]))+'\n')
print('source rows',seen,'distinct diagrams',len(D),'by n',dict(collections.Counter(k[0] for k in D)),'seconds',round(time.monotonic()-start,3))
