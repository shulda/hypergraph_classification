"""Bounded/resumable deterministic AP4--AP6 filter, frozen input cube corpus.
Run from q4 directory. Every shard is a separate child process with a timeout.
A completion manifest is atomically installed only on a successful exhaustive scan.
No claim of SAP for any surviving mask. Audit each negative cube before merging.
"""
import argparse,concurrent.futures as cf,csv,hashlib,io,json,os,subprocess,time
from pathlib import Path

def sha(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b)
 return h.hexdigest()
def atomic(path,s):
 tmp=path.with_suffix(path.suffix+'.tmp');tmp.write_text(s);os.replace(tmp,path)

def main():
 p=argparse.ArgumentParser();p.add_argument('--out',required=True,type=Path);p.add_argument('--corpus',default='coverage/cubes_final.tsv',type=Path);p.add_argument('--binary',default='coverage/filter_adaptive',type=Path);p.add_argument('--start',type=int,default=0);p.add_argument('--stop',type=int,default=4096);p.add_argument('--max-shards',type=int,default=16);p.add_argument('--workers',type=int,default=2);p.add_argument('--timeout',type=float,default=60);a=p.parse_args()
 assert 0<=a.start<=a.stop<=4096 and 1<=a.max_shards<=4096 and 1<=a.workers<=32 and a.timeout>0
 root=a.out.resolve();root.mkdir(parents=True,exist_ok=True);corpus=a.corpus.resolve();binary=a.binary.resolve();meta=dict(corpus=sha(corpus),binary=sha(binary),order=sha('coverage/order.txt'),scope='q4-AP4-AP5-Ramsey-AP6-adaptive-v1')
 mp=root/'run.json'
 if mp.exists():assert json.loads(mp.read_text())==meta,'Input changed; choose a different output directory.'
 else:atomic(mp,json.dumps(meta,sort_keys=True,indent=2)+'\n')
 def done(i):
  path=root/f'{i:04d}'/'done.json'
  if not path.exists():return False
  v=json.loads(path.read_text());assert v['input']==meta and v['prefix']==i
  for n,s in v['files'].items():assert sha(path.parent/n)==s
  return True
 jobs=[i for i in range(a.start,a.stop) if not done(i)][:a.max_shards]
 def run(i):
  dest=root/f'{i:04d}';dest.mkdir(exist_ok=True)
  # A separate attempt directory preserves any timed-out records for later audit.
  attempt=dest/f'attempt-{time.time_ns()}';attempt.mkdir()
  env=dict(os.environ,CUBE_FILE=str(corpus),ADAPTIVE='1');start=time.monotonic()
  with (attempt/'stdout.tsv').open('w') as so,(attempt/'stderr.txt').open('w') as se:
   try:r=subprocess.run([str(binary),str(attempt),'0',str(i)],stdout=so,stderr=se,env=env,timeout=a.timeout,check=False)
   except subprocess.TimeoutExpired:return i,'TIMEOUT',round(time.monotonic()-start,3)
  if r.returncode:return i,f'FAILED_{r.returncode}',round(time.monotonic()-start,3)
  rows=list(csv.DictReader((attempt/'stdout.tsv').open(),delimiter='\t'));assert len(rows)==1 and int(rows[0]['prefix'])==i and rows[0]['complete']=='1';v=rows[0]
  neg=attempt/f'{i}.neg.jsonl';op=attempt/f'{i}.open.txt';nneg=sum(1 for _ in neg.open());nopen=sum(1 for _ in op.open());assert nopen==int(v['survive']) and nneg==sum(int(v[k]) for k in ('AP4','AP5','Ramsey','AP6')) and int(v['canonical_tested'])==nneg+nopen
  files={str(f.relative_to(dest)):sha(f) for f in (neg,op,attempt/'stdout.tsv',attempt/'stderr.txt')}
  atomic(dest/'done.json',json.dumps(dict(prefix=i,input=meta,files=files,summary=v),sort_keys=True,indent=2)+'\n')
  return i,'COMPLETE',round(time.monotonic()-start,3)
 print('scheduled',len(jobs),'workers',a.workers,'timeout per shard',a.timeout,flush=True)
 with cf.ThreadPoolExecutor(max_workers=a.workers) as e:
  for f in cf.as_completed([e.submit(run,i) for i in jobs]):print(*f.result(),flush=True)
 print('finished',sum(done(i) for i in range(a.start,a.stop)),'of',a.stop-a.start,flush=True)
if __name__=='__main__':main()
