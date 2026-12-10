"""Independent exact-condition compiler audit using the earlier pure Python diagram verifier.
Each rule's projected completion antichain must be exact, and all S4 images must be present.
Usage from q4: python coverage/wave3/audit_rules.py DIR START STOP
"""
from pathlib import Path
import sys,json,time
sys.path.insert(0,'.')
from audit_cubes import data,perms,image
from collections import defaultdict
start=time.monotonic();D=Path(sys.argv[1]);lo,hi=map(int,sys.argv[2:]);xs=[json.loads(l)['witness'] for l in (D/'sources.jsonl').open()];groups=defaultdict(list);actual=set()
for l in (D/'rules.txt').open():
    s,p,f,k,*ts=map(int,l.split()); assert 0<=s<len(xs) and 0<=p<24 and len(ts)==k and k
    key=(f,tuple(ts));assert key not in actual;actual.add(key)
    if lo<=s<hi:groups[s].append((p,f,tuple(ts)))
checked=0;all_images=set()
for s in range(lo,hi):
    F,Ms=data(xs[s]);ms=sorted(set(x&~F for x in Ms),key=lambda x:(x.bit_count(),x));minimal=[]
    for x in ms:
        if all(x&y!=y for y in minimal):minimal.append(x)
    assert minimal and minimal[0]
    for p in range(24):
        fp=image(F,perms[p]);ts=tuple(sorted((image(x,perms[p]) for x in minimal),key=lambda x:(x.bit_count(),x)));assert (fp,ts) in actual,(s,p)
        all_images.add((fp,ts))
    for p,f,ts in groups[s]:
        assert f==image(F,perms[p]);assert ts==tuple(sorted((image(x,perms[p]) for x in minimal),key=lambda x:(x.bit_count(),x)))
        checked+=1
print('PASS sources',lo,hi,'cited rules',checked,'distinct required images',len(all_images),'sec',round(time.monotonic()-start,3),flush=True)
