"""Assemble the full sorted canonical pool, checking all stored per-prefix counts."""
import csv,sys,array
from pathlib import Path
D=Path(sys.argv[1]);old=Path(sys.argv[2]);assert sys.byteorder=='little' and array.array('Q').itemsize==8

def rows(files):
 d={}
 for f in files:
  for r in csv.DictReader(f.open(),delimiter='\t'):
   i=int(r['prefix']);assert i not in d;d[i]=r
 assert set(d)==set(range(4096));return d
prev=rows(old.glob('count-*.tsv'));new=rows(D.glob('extract-[0-7].tsv'));xs=array.array('Q');mono=sum(1<<i for i in [0,20,30,34]);bounded=0
for i in range(4096):
 r=new[i];assert all(prev[i][k]==r[k] for k in ('negative','positive','open'))
 f=D/'pool'/f'{i}.bin';n=int(r['canonical']);assert f.stat().st_size==8*n
 v=array.array('Q');v.frombytes(f.read_bytes());b=sum(not (m&mono) for m in v);assert b==int(r['bounded_canonical']);bounded+=b;xs.extend(v)
xs=sorted(xs);assert len(xs)==4714117 and bounded==1839544 and all(a<b for a,b in zip(xs,xs[1:]));(D/'pool.bin').write_bytes(array.array('Q',xs).tobytes());print('PASS all 4096 per-shard coverage counts and canonical file sizes; pool',len(xs),'bounded',bounded)
