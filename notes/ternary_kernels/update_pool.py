#!/usr/bin/env python3
"""Remove only certified unrestricted AP exclusions. Palette failures do not remove masks."""
from pathlib import Path
import hashlib,gzip,csv,sys
import numpy as np
raw=Path(sys.argv[1]).read_bytes();assert hashlib.sha256(raw).hexdigest()=='8e33adcded87940efe57ddd28a9295f4338d16e0236d35caebb64fb21b6067fd'
A=np.frombuffer(raw,dtype='<u8');assert len(A)==1092840 and np.all(A[1:]>A[:-1])
with open('palette_sat_unrestricted_exclusions.tsv') as f:X=np.array([int(r['mask']) for r in csv.DictReader(f,delimiter='\t')],dtype='<u8')
assert len(X)==588 and len(np.unique(X))==len(X) and np.all(np.isin(X,A))
B=A[~np.isin(A,X)];assert len(B)==1092252
from itertools import combinations_with_replacement
T=list(combinations_with_replacement(range(4),4));mono=sum(1<<T.index((a,)*4) for a in range(4));bounded=int(np.count_nonzero((B&mono)==0))
assert bounded==455124 and len(B)-bounded==637128
print('Updated pool:',len(B),'bounded',bounded,'unbounded',len(B)-bounded,flush=True)
p=Path(sys.argv[2]);p.write_bytes(B.tobytes());gzip_path=p.with_suffix(p.suffix+'.gz');gzip_path.write_bytes(gzip.compress(B.tobytes(),mtime=0))
print('raw SHA256',hashlib.sha256(p.read_bytes()).hexdigest());print('gzip SHA256',hashlib.sha256(gzip_path.read_bytes()).hexdigest())
