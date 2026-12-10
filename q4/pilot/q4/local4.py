"""Local rectangle SAP certificate, independent of base size."""
from itertools import combinations as C,combinations_with_replacement as CR,product
from learn4 import P,T,bit
L=list(product(P,repeat=2))
def cert(m):
    ok=lambda *t:bool(m&bit(t))
    loops=[sum(1<<d for d in P if ok(*p,d,d)) for p in L]
    B={(a,b):sum(1<<t for t in P if any(ok(a,b,t,s) for s in P)) for a,b in L}
    adj=[[bool(B[p[0],r[0]]&B[p[1],r[1]]) for r in L] for p in L]
    for k in range(1,5):
        for D in C(P,k):
            v=sum(1<<d for d in D);S=[b&v for b in loops]
            if not all(S):continue
            if any(not ok(*p,d,e) for p,s in zip(L,S) for d,e in C([x for x in D if s>>x&1],2)):continue
            # Any empty intersection of a family of subsets of D has a subfamily of <=k sets.
            # Enumerate cliques of distinct incident types of size 2..k.
            fail=False
            def rec(ids,start,vv):
                if not vv:return True
                if len(ids)==k:return False
                for i in range(start,len(L)):
                    if all(adj[i][j] for j in ids) and rec(ids+[i],i+1,vv&S[i]):return True
                return False
            if rec([],0,v):continue
            return dict(mask=m,D=D,sets=S)
    return None
if __name__=='__main__':
    import json
    m=1098456831;r=cert(m);assert r and r['D']==(0,1);print(r)
    with open('local_positive.jsonl','w') as f:f.write(json.dumps(r)+'\n')
