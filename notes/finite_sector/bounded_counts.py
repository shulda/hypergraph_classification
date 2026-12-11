"""Burnside counts for bounded masks, optionally verify checkpoint lower bounds."""
from itertools import permutations, combinations_with_replacement
from math import factorial
import sys
for q in range(1,6):
    P=range(q); T=list(combinations_with_replacement(P,4)); ix={t:i for i,t in enumerate(T)}
    s=b=0
    for p in permutations(P):
        pm=[ix[tuple(sorted(p[a] for a in t))] for t in T]; seen=set(); nc=nb=0
        for i in range(len(T)):
            if i in seen:continue
            nc+=1;nb+=len(set(T[i]))>1;j=i
            while j not in seen:seen.add(j);j=pm[j]
        s+=1<<nc;b+=1<<nb
    assert s%factorial(q)==b%factorial(q)==0
    print(q,s//factorial(q),b//factorial(q))
if len(sys.argv)>1:
    import gzip,hashlib,numpy as np
    raw=gzip.open(sys.argv[1],'rb').read() if sys.argv[1].endswith('.gz') else open(sys.argv[1],'rb').read()
    assert hashlib.sha256(raw).hexdigest()=='8a33d7f093309176b7d4f47e3b062bc134931fa9b36b3f895529fc9353adaf73'
    x=np.frombuffer(raw,dtype='<u8'); T=list(combinations_with_replacement(range(4),4));ix={t:i for i,t in enumerate(T)}
    assert len(x)==196380 and np.all(x[1:]>x[:-1]);assert not np.any(x&sum(1<<ix[(a,)*4] for a in range(4)))
    bits=((x[:,None]>>np.arange(35,dtype=np.uint64))&1).astype('uint8')
    L=[np.max(np.array([bits[:,[ix[tuple(sorted((t,a,u,v)))] for u in range(4) for v in range(4)]].sum(1)+(t==a) for t in range(4)]),axis=0) for a in range(4)]
    N=2+np.array(L).sum(0); print('verified bounded checkpoint',len(x),'lower-bound range',int(N.min()),int(N.max()));assert N.min()==46 and N.max()==66
