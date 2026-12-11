import sys,json,time,random,argparse
from pathlib import Path
from collections import Counter
from multiprocessing import Process
from sat_search import run

def worker(xs,d,i,ms,seconds,ns):
 start=time.monotonic();cnt=Counter()
 with (d/f'w{i}.jsonl').open('w') as f,(d/f'w{i}.log').open('w') as log:
  for m in xs:
   if time.monotonic()-start>=seconds:break
   ok=False
   for n in ns:
    if time.monotonic()-start>=seconds:break
    s=time.monotonic();res,w=run(m,n,None,ms,None);log.write(f'{m}\t{n}\t{res}\t{time.monotonic()-s:.3f}\n');log.flush()
    if w:
     f.write(json.dumps(w,separators=(',',':'))+'\n');f.flush();cnt[n]+=1;ok=True;break
   if not ok:cnt['unresolved']+=1
   cnt['processed']+=1
 print('worker',i,dict(cnt),'elapsed',time.monotonic()-start,flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('targets');p.add_argument('out');p.add_argument('--ms',type=int,default=800);p.add_argument('--seconds',type=float,default=10);p.add_argument('--ns',type=int,nargs='+',default=[6,7,8]);a=p.parse_args();xs=json.loads(Path(a.targets).read_text());d=Path(a.out);d.mkdir(exist_ok=True);ps=[Process(target=worker,args=(xs[i::4],d,i,a.ms,a.seconds,a.ns)) for i in range(4)]
 for x in ps:x.start()
 for x in ps:x.join()
 assert all(x.exitcode==0 for x in ps)
