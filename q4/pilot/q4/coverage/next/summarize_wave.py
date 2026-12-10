"""Check complete shard partition and Burnside arithmetic for wave stages."""
import csv,sys
from pathlib import Path
root=Path(__file__).resolve().parent
for stage,prefix,fixed,result in [('AP6','count','fixed_wave.tsv','results.tsv'),('SAT','sat-count','fixed_wave_sat.tsv','results_final.tsv')]:
 R=[r for i in range(4) for r in csv.DictReader((root/f'{prefix}-{i}.tsv').open(),delimiter='\t')]
 assert len(R)==4096 and {int(r['prefix']) for r in R}==set(range(4096))
 assert all(sum(int(r[k]) for k in ('negative','positive','open'))==2**23 and 0<=int(r['bounded_open'])<=int(r['open']) for r in R)
 F=list(csv.DictReader((root/fixed).open(),delimiter='\t'))
 assert [(r['permutation'],int(r['multiplicity']),int(r['dimension'])) for r in F]==[('1023',6,22),('1032',3,19),('1203',8,13),('1230',6,10)]
 assert all(sum(int(r[k]) for k in ('negative','positive','open'))==2**int(r['dimension']) and 0<=int(r['bounded_open'])<=int(r['open']) for r in F)
 D={k:sum(int(r[k]) for r in R) for k in ('negative','positive','open','bounded_open')}
 A={k:D[k]+sum(int(r[k])*int(r['multiplicity']) for r in F) for k in D}
 assert all(v%24==0 for v in A.values());B={k:v//24 for k,v in A.items()}
 assert sum(B[k] for k in ('negative','positive','open'))==1432772864 and B['positive']==5594095
 D['unbounded_open']=D['open']-D['bounded_open'];B['unbounded_open']=B['open']-B['bounded_open']
 expect='category\tlabelled\torbits\n'+''.join(f'{k}\t{D[k]}\t{B[k]}\n' for k in D)
 assert (root/result).read_text()==expect
 print(stage,'PASS',B)
