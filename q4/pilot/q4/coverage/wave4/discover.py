"""Bounded parallel SAT witness discovery from a frozen mask pool."""
import sys,os,time,json,random,subprocess,struct,argparse
from itertools import combinations_with_replacement as CR
from pathlib import Path
from array import array
from collections import defaultdict,Counter
P=range(4); T=list(CR(P,4)); MONO=sum(1<<T.index((d,)*4) for d in P)
EVEN=[(s,sum(1<<i for i,t in enumerate(T) if sum(s>>a&1 for a in t)%2==0)) for s in range(1,8)]

def parity(m):return [s for s,p in EVEN if m&p==m]

def worker(sample,out,ms,seconds):
    from sat4par import run
    start=time.monotonic();stats=Counter();done=0
    with open(out,'w') as f,open(out+'.log','w') as log:
        for m in sample:
            if time.monotonic()-start>=seconds:break
            pi=parity(m);found=False
            trials=[(5,None,None),(6,None,None)] if not pi else [(5,2,pi[0]),(6,3,pi[0]),(8,4,pi[0])]
            for n,k,p in trials:
                if time.monotonic()-start>=seconds:break
                ret,w=run(m,n,k,ms)
                log.write(f'{m}\t{n}\t{k}\t{p}\t{ret}\n');log.flush()
                if w:
                    f.write(json.dumps(w,separators=(',',':'))+'\n');f.flush();stats[n]+=1;found=True;break
            done+=1
            if not found:stats['unresolved']+=1
        print('worker',out,'processed',done,'stats',dict(stats),'sec',round(time.monotonic()-start,3),flush=True)

def main():
    ap=argparse.ArgumentParser();ap.add_argument('pool');ap.add_argument('out');ap.add_argument('--count',type=int,default=160);ap.add_argument('--seed',type=int,default=20261211);ap.add_argument('--ms',type=int,default=250);ap.add_argument('--seconds',type=float,default=10);ap.add_argument('--workers',type=int,default=4);ap.add_argument('--stratified',action='store_true');a=ap.parse_args()
    xs=array('Q');xs.frombytes(Path(a.pool).read_bytes());xs=[m for m in xs if m&MONO]
    rng=random.Random(a.seed)
    if a.stratified:
        groups=defaultdict(list)
        for m in xs:groups[m.bit_count()].append(m)
        sample=[]
        for k in sorted(groups):sample.extend(rng.sample(groups[k],min(len(groups[k]),max(1,a.count//len(groups)))))
        if len(sample)<a.count:sample+=rng.sample(list(set(xs)-set(sample)),a.count-len(sample))
        rng.shuffle(sample)
    else:sample=rng.sample(xs,min(a.count,len(xs)))
    Path(a.out).mkdir(exist_ok=True,parents=True);Path(a.out,'sample.txt').write_text(''.join(f'{m}\n' for m in sample))
    print('sample',len(sample),'unbounded pool',len(xs),'seed',a.seed,flush=True)
    from multiprocessing import Process
    ps=[Process(target=worker,args=(sample[i::a.workers],str(Path(a.out,f'w{i}.jsonl')),a.ms,a.seconds)) for i in range(a.workers)]
    for p in ps:p.start()
    for p in ps:p.join()
    assert all(p.exitcode==0 for p in ps)
if __name__=='__main__':main()
