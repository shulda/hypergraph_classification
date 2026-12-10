"""Check all complete coverage logs and perform Burnside summation."""
import csv,glob
from pathlib import Path
expected={
 'initial':([33765336456,133836198,460565714],[1407929759,5594095,19249010]),
 'mono':([33830176316,133836198,395725854],[1410640612,5594095,16538157]),
 'final':([33863651778,133836198,362250392],[1412038907,5594095,15139862])}
def read(prefix):
 r=[x for f in glob.glob(f'coverage/{prefix}-[0-7]-[0-3].tsv') for x in csv.DictReader(open(f),delimiter='\t')]
 assert len(r)==4096 and {int(x['prefix']) for x in r}==set(range(4096));assert all(sum(int(x[k]) for k in ('negative','positive','open'))==2**23 for x in r)
 return r
print('stage\tnegative_labelled\tpositive_labelled\topen_labelled\tnegative_orbits\tpositive_orbits\topen_orbits')
for stage,prefix,fixed in [('initial','block','fixed_output'),('mono','mono','mono_fixed_output'),('final','final','final_fixed_output')]:
 r=read(prefix);a=[sum(int(x[k]) for x in r) for k in ('negative','positive','open')];b=a.copy();mul=[]
 for l in open(f'coverage/{fixed}.txt'):
  if not l.startswith('coverage/'):continue
  _,m,*c=l.split();mul.append(int(m));b=[u+int(m)*int(v) for u,v in zip(b,c)]
 assert sorted(mul)==[3,6,6,8] and all(x%24==0 for x in b);b=[x//24 for x in b];assert (a,b)==expected[stage];assert sum(b)==1432772864
 print(stage,*a,*b,sep='\t')
r=read('check');assert [sum(int(x[k]) for x in r) for k in ('negative','positive','open')]==expected['final'][0]
a=sum(int(x['bounded_open']) for x in r);b=a;mul=[]
for l in open('coverage/bounded_fixed_output.txt'):
 _,m,neg,pos,op=l.split();assert int(pos)==0;mul.append(int(m));b+=int(m)*int(op)
assert sorted(mul)==[3,6,6,8] and b%24==0 and b//24==5351985
print('independent_full_count\tPASS')
print('bounded_open_labelled',a,'bounded_open_orbits',b//24,'unbounded_open_orbits',expected['final'][1][2]-b//24,sep='\t')
