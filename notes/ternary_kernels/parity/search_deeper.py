#!/usr/bin/env python3
import argparse,json,time,random
from pathlib import Path
from itertools import combinations as C,combinations_with_replacement as CR,product,permutations
from multiprocessing import Pool
from sat_search import run
from classify_parity import P,T,bit,MONO

def worker(args):
    idx,rows,opts=args;start=time.monotonic();calls=0;solved=0;todo=[]
    with open(Path(opts.out)/f'worker{idx}.jsonl','w') as f,open(Path(opts.out)/f'worker{idx}.log','w') as log:
        for row in rows:
            if time.monotonic()-start>opts.seconds:todo.append(row);continue
            m=row['mask'];s=row['cuts'][0];found=False
            for n,k in [(9,4),(10,5),(11,5),(12,6)][:opts.depth]:
                if time.monotonic()-start>opts.seconds:break
                a=time.monotonic();res,w=run(m,n,k,opts.ms,pi=s);calls+=1
                log.write(f'{m}\t{s}\t{n}\t{k}\t{res}\t{time.monotonic()-a:.5f}\n');log.flush()
                if w:
                    w['cut']=s;f.write(json.dumps(w)+'\n');f.flush();found=True;solved+=1;break
            if not found:todo.append(row)
    Path(opts.out,f'worker{idx}.remaining.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in todo));return idx,len(rows),calls,solved,len(todo),time.monotonic()-start

def main():
    ap=argparse.ArgumentParser();ap.add_argument('rows');ap.add_argument('out');ap.add_argument('--ms',type=int,default=200);ap.add_argument('--seconds',type=float,default=10);ap.add_argument('--workers',type=int,default=4);ap.add_argument('--limit',type=int,default=0);ap.add_argument('--depth',type=int,default=4);args=ap.parse_args();rows=[json.loads(l) for l in open(args.rows)];random.Random(20261211).shuffle(rows)
    if args.limit:rows=rows[:args.limit]
    Path(args.out).mkdir(exist_ok=False)
    with Pool(args.workers) as pool:
        for r in pool.imap_unordered(worker,[(i,rows[i::args.workers],args) for i in range(args.workers)]):print(r,flush=True)
if __name__=='__main__':main()
