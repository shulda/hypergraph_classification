#!/usr/bin/env python3
"""Exact screening by two proved parity-obstruction lemmas. See PARITY_BRIDGES.md."""
import argparse,json,struct
from itertools import combinations_with_replacement as CR,product
from collections import Counter
from pathlib import Path
P=tuple(range(4));T=list(CR(P,4));ix={t:i for i,t in enumerate(T)}
def bit(t):return 1<<ix[tuple(sorted(t))]
EVEN={h:sum(bit(t) for t in T if sum(h>>a&1 for a in t)%2==0) for h in range(1,8)}
MONO=sum(bit((a,)*4) for a in P)
def certificate(m,h):
    # Both orientations of the cut, not only the smaller fibre.
    for C0 in (tuple(a for a in P if h>>a&1),tuple(a for a in P if not(h>>a&1))):
        D=tuple(a for a in P if a not in C0);pairs=list(CR(D,2))
        for s in C0:
            if not m&bit((s,)*4) or any(not m&bit((s,s,a,b)) for a,b in pairs):continue
            universal=[(u,v) for u,v in pairs if all(m&bit((a,b,u,v)) for a,b in pairs)]
            if not universal:return dict(mask=m,cut=h,s=s,D=D,kind='pair')
            if any(u==v for u,v in universal):continue
            for u,v in product(D,repeat=2):
                if m&bit((v,)*4) and all(m&bit((u,u,v,a)) for a in D):
                    return dict(mask=m,cut=h,s=s,D=D,kind='bridge',u=u,v=v)
    return None

def main():
    p=argparse.ArgumentParser();p.add_argument('pool');p.add_argument('out');args=p.parse_args();out=Path(args.out);out.mkdir(parents=True,exist_ok=True)
    b=Path(args.pool).read_bytes();assert len(b)%8==0;P0=[x[0] for x in struct.iter_unpack('<Q',b)];cnt=Counter();par=[];left=[];removed=set();w=[];last=-1
    for m in P0:
        assert last<m<1<<35;last=m
        if not m&MONO:continue
        cnt['unbounded']+=1
        cuts=[h for h,E in EVEN.items() if not m&~E]
        if not cuts:continue
        par.append(m);cnt['parity']+=1
        cert=next((c for h in cuts if (c:=certificate(m,h)) is not None),None)
        if cert:removed.add(m);w.append(cert);cnt[cert['kind']]+=1
        else:left.append((m,cuts))
    with (out/'lemma_witnesses.jsonl').open('w') as f:
        for c in w:f.write(json.dumps(c,sort_keys=True)+'\n')
    with (out/'parity_remaining.jsonl').open('w') as f:
        for m,cuts in left:f.write(json.dumps(dict(mask=m,cuts=cuts))+'\n')
    (out/'after_lemmas.bin').write_bytes(b''.join(struct.pack('<Q',m) for m in P0 if m not in removed))
    print(dict(cnt),'remaining_parity',len(left),'total_remaining',len(P0)-len(removed))
if __name__=='__main__':main()
