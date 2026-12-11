"""Bounded unrestricted discovery on preselected residual targets."""
import sys,json,time,random
from multiprocessing import Process
from pathlib import Path
from collections import Counter
from sat_search import run

def worker(xs,d,i,ms,seconds):
 start=time.monotonic();cnt=Counter()
 with (d/f'w{i}.jsonl').open('w') as f,(d/f'w{i}.log').open('w') as log:
  for m in xs:
   if time.monotonic()-start>=seconds:break
   ok=False
   for n in (5,6,7):
    if time.monotonic()-start>=seconds:break
    res,w=run(m,n,None,ms,None);log.write(f'{m}\t{n}\t{res}\n');log.flush()
    if w:
     f.write(json.dumps(w,separators=(',',':'))+'\n');f.flush();cnt[n]+=1;ok=True;break
   if not ok:cnt['unresolved']+=1
   cnt['processed']+=1
 print('worker',i,dict(cnt),'elapsed',time.monotonic()-start,flush=True)
if __name__=='__main__':
 xs=json.loads(Path(sys.argv[1]).read_text());d=Path(sys.argv[2]);d.mkdir(exist_ok=True);ms=int(sys.argv[3]);seconds=float(sys.argv[4]);ps=[Process(target=worker,args=(xs[i::4],d,i,ms,seconds)) for i in range(4)]
 for p in ps:p.start()
 for p in ps:p.join()
 assert all(p.exitcode==0 for p in ps)
