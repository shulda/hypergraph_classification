"""Decode the committed compact q4 certificate corpus and reconstruct learned cubes.
Record: five little-endian bytes of the allowed mask, one tag byte.
Tag <128: base size n; 2-bit colours of link a, link b, base t (lex combinations).
Tag >=128: 128+palette length; 4-bit ordered link-pair indices then 2-bit g values.
Each of the two packed arrays in the sparse record is separately byte-aligned.
"""
from pathlib import Path
from math import comb
from itertools import combinations_with_replacement as CR
import gzip,json,csv
from learn4 import finite,sparse,canon,PERMS,image

def decode(path):
    data=gzip.decompress(Path(path).read_bytes());i=0
    def take(n):
        nonlocal i
        assert i+n<=len(data);v=int.from_bytes(data[i:i+n],'little');i+=n;return v
    def unpack(n,w):
        v=take((n*w+7)//8);assert v>>(n*w)==0;return [(v>>(j*w))&((1<<w)-1) for j in range(n)]
    while i<len(data):
        m=take(5);n=take(1);assert m<1<<35
        if n<128:
            assert 2<=n<=10;k=comb(n,2);xs=unpack(2*k+comb(n,3),2)
            yield dict(mask=m,n=n,a=xs[:k],b=xs[k:2*k],t=xs[2*k:],kind='AP6' if n==4 else 'SAT')
        else:
            k=n-128;assert 2<=k<=4;W=[divmod(v,4) for v in unpack(k,4)];g=unpack(comb(k+1,2),2)
            yield dict(mask=m,p=W[0],U=W[1:],g=g,kind='mono' if len(set(g))==1 else 'forest')

def dump(path,rows):
    with open(path,'w') as f:
        for r in rows:f.write(json.dumps(r)+'\n')

def cube(r):
    F,H=canon(*(finite(r['mask'],r['n'],r['a'],r['b'],r['t']) if 'n' in r else sparse(r)))
    return dict(F=F,H=H,certificate=r)

if __name__=='__main__':
    # Run in pilot/q4. Binary files are in export/.
    a=list(decode('export/sample.bin.gz'));assert len(a)==303
    S=sorted(r['mask'] for r in a);assert len(set(S))==303
    with open('sample.tsv','w') as f:f.write('mask\n');f.writelines(f'{m}\n' for m in S)
    sp=[r for r in a if 'p' in r];sa=[r for r in a if 'n' in r];assert len(sp)==284 and len(sa)==19
    dump('sparse.jsonl',sorted(sp+[dict(mask=r['mask'],kind='OPEN') for r in sa],key=lambda r:r['mask']))
    dump('sat.jsonl',sa)
    with open('after_sparse.tsv','w') as f:f.write('mask\n');f.writelines(f'{m}\n' for m in sorted(r['mask'] for r in sa))
    for tag,num,filename in [('cegar500',500,'cegar_500.jsonl'),('cegar453',453,'cegar_453.jsonl'),('cegar808',809,'cegar_808.jsonl')]:
        r=list(decode(f'export/{tag}.bin.gz'));assert len(r)==num
        if tag=='cegar808':dump('newpar.jsonl',r[-1:]);r=r[:-1]
        dump(filename,map(cube,r))
    print('Decoded 303 sample witnesses, 1761 CEGAR witnesses, and one additional AP witness.')
