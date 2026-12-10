import sat4par, json,time
start=time.monotonic();m=181750481;pi=5
with open('newpar.jsonl','w') as f:
 for n in range(5,11):
  for k in range(n//2+1):
   if time.monotonic()-start>14:raise SystemExit
   res,r=sat4par.run(m,n,k,600,pi);print(n,k,res,round(time.monotonic()-start,3),flush=True)
   if r:f.write(json.dumps(r)+'\n');f.flush();raise SystemExit
