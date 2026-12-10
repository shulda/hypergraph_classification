"""Check shard partition and fixed-mask arithmetic, independently of discovery."""
from pathlib import Path
import csv
D=Path(__file__).resolve().parent
R=[r for i in range(4) for r in csv.DictReader((D/f'count-{i}.tsv').open(),delimiter='\t')]
assert len(R)==4096 and {int(r['prefix']) for r in R}==set(range(4096))
assert all(sum(int(r[k]) for k in ('negative','positive','open'))==2**23 and 0<=int(r['bounded_open'])<=int(r['open']) for r in R)
F=list(csv.DictReader((D/'fixed_final.tsv').open(),delimiter='\t'))
assert [(r['permutation'],int(r['multiplicity']),int(r['dimension'])) for r in F]==[('1023',6,22),('1032',3,19),('1203',8,13),('1230',6,10)]
assert all(sum(int(r[k]) for k in ('negative','positive','open'))==2**int(r['dimension']) and 0<=int(r['bounded_open'])<=int(r['open']) for r in F)
L={k:sum(int(r[k]) for r in R) for k in ('negative','positive','open','bounded_open')}
A={k:L[k]+sum(int(r[k])*int(r['multiplicity']) for r in F) for k in L}
assert all(v%24==0 for v in A.values());B={k:v//24 for k,v in A.items()}
assert sum(B[k] for k in ('negative','positive','open'))==1432772864 and B['positive']==5594095
L['unbounded_open']=L['open']-L['bounded_open'];B['unbounded_open']=B['open']-B['bounded_open']
s='category\tlabelled\torbits\n'+''.join(f'{k}\t{L[k]}\t{B[k]}\n' for k in L)
print(s,end='')
if (D/'results_final.tsv').exists():assert (D/'results_final.tsv').read_text()==s
else:(D/'results_final.tsv').write_text(s)
