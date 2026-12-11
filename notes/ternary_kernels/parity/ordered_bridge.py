#!/usr/bin/env python3
"""Generalized bridge certificate: two distinct D-base colours, no mono needed."""
import argparse,json
from itertools import combinations_with_replacement as CR,product
from classify_parity import P,bit

def cert(m,cuts):
    for h in cuts:
        for C0 in (tuple(a for a in P if h>>a&1),tuple(a for a in P if not(h>>a&1))):
            D=tuple(a for a in P if a not in C0);pairs=list(CR(D,2))
            for s in C0:
                if not m&bit((s,)*4) or any(not m&bit((s,s,a,b)) for a,b in pairs):continue
                if any(all(m&bit((a,b,d,d)) for a,b in pairs) for d in D):continue
                for u,v,w in product(D,repeat=3):
                    if v!=w and all(m&bit((u,u,x,a)) for a,x in product(D,(v,w))) and all(m&bit(t) for t in ((v,v,v,w),(v,v,w,w))):
                        return dict(mask=m,cut=h,s=s,D=D,kind='ordered_bridge',u=u,v=v,w=w)
    return None
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('input');a.add_argument('out');args=a.parse_args();rows=[json.loads(l) for l in open(args.input)];certs=[c for r in rows if (c:=cert(r['mask'],r['cuts']))];open(args.out,'w').writelines(json.dumps(c,sort_keys=True)+'\n' for c in certs);print('ordered_bridge',len(certs),'of',len(rows))
