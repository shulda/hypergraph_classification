"""Certificate coverage checker for ALL q=3 masks modulo S3.
Input: finite witnesses produced by q3.cpp and q3_bounded.cpp, new explicit SAT
witnesses, independently checked sparse and parity certificates (audit_sparse),
and the explicit C5 lift. No correctness assumption on the searching solver.
"""
from itertools import combinations as C, combinations_with_replacement as CR, permutations,product
from pathlib import Path
from collections import Counter
from functools import lru_cache
import csv,json,sys
root=Path(sys.argv[1]).resolve()
results=Path(__file__).resolve().parents[1]/"results"
P=tuple(range(3)); TYPES=list(CR(P,4)); ix={t:i for i,t in enumerate(TYPES)}
@lru_cache(None)
def allowed(m):return {t for i,t in enumerate(TYPES) if m>>i&1}
def check(condition,*detail):
    if not condition:raise AssertionError(detail)
status={}; source={}; stats=Counter()
def mark(m,result,certificate):
    if m in status:check(status[m]==result,'contradiction',m,result,status[m]);return
    status[m]=result;source[m]=certificate;stats[certificate.split(':')[0]]+=1

def audit_finite(m,n,a,b,t,E,B):
    T=allowed(m);check(len(a)==len(b)==len(E) and len(t)==len(B),m,'length');check(set(a+b+t)<=set(P),m,'colours')
    A=dict(zip(B,t));X=dict(zip(E,a));Y=dict(zip(E,b))
    check(X!=Y,m,'identification possible')
    for L in (X,Y):
        H=A|{(*e,n):c for e,c in L.items()}
        check(all(tuple(sorted(H[u] for u in C(v,3))) in T for v in C(range(n+1),4)),m,'illegal factor')
    check(not any(all(tuple(sorted((X[u,v],Y[u,v],z[u],z[v]))) in T for u,v in E) for z in product(P,repeat=n)),m,'completion exists')
def colex(n,k):return sorted(C(range(n),k),key=lambda t:t[::-1])
for file in ('q3_witnesses.tsv','q3_bounded_witnesses.tsv'):
    for i,r in enumerate(csv.DictReader(open(root/file),delimiter='\t'),2):
        if r['failure']!='AP':continue
        m,n=int(r['mask']),int(r['base_size']);a,b,t=[list(map(int,r[k])) for k in ('link_x_colex','link_y_colex','base_colex')]
        audit_finite(m,n,a,b,t,colex(n,2),colex(n,3));mark(m,'NON_AP',f'{file}:{i}')
for file in ('targeted_sat_witnesses.jsonl','bounded_sat_witnesses.jsonl'):
    for i,line in enumerate(open(results/file),1):
        r=json.loads(line);m,n=r['mask'],r['n'];audit_finite(m,n,r['a'],r['b'],r['t'],list(C(range(n),2)),list(C(range(n),3)));mark(m,'NON_AP',f'{file}:{i}')
# Explicit C5 lifting witness, checked again here (not just the lemma).
n=6;A=range(5);edges={tuple(sorted((i,(i+1)%5))) for i in A}
E=list(C(range(n),2));B=list(C(range(n),3));t=[0 if 5 in v else int(sum(e in edges for e in C(v,2))==2) for v in B]
a=[2 if e in edges else 0 for e in E];b=a.copy();b[E.index((4,5))]=1
audit_finite(3551,n,a,b,t,E,B);mark(3551,'NON_AP','C5_lift:3551')
# Execute previous independent sparse/parity verifier. Its output is an additional
# check; its certificate data is then read, without assuming the status table.
import audit_sparse as sparse
check(len(sparse.found)==41 and len(sparse.positive)==4,'sparse audit')
for m in sparse.found:mark(m,'NON_AP','sparse_certificate:'+str(m))
for m in sparse.positive:mark(m,'SAP','parity_certificate:'+str(m))
# Independent palette orbit enumeration: take lex-min image of every labelled mask.
perms=[tuple(ix[tuple(sorted(p[c] for c in t))] for t in TYPES) for p in permutations(P)]
def image(m,p):return sum(1<<p[i] for i in range(len(TYPES)) if m>>i&1)
canonical=set();remaining=set(range(1<<len(TYPES)))
while remaining:
    m=min(remaining);O={image(m,p) for p in perms};check(m==min(O),'canonical');canonical.add(m);remaining-=O
check(len(canonical)==5728,'orbit count')
check(set(status)<=canonical,'noncanonical certificate')
# Constant positive certificates and independent search for Ramsey exclusions.
# Directly evaluate the lemma, not C++ filter logic. Only consider uncovered masks.
subsets=[s for k in range(1,4) for s in C(P,k)]
ramsey=[];constants=[];bounded=0
for m in sorted(canonical):
    T=allowed(m);monos=[d for d in P if (d,)*4 in T];bounded+=not monos
    cs=[d for d in P if all(tuple(sorted((a,b,d,d))) in T for a,b in product(P,repeat=2))]
    if cs:
        mark(m,'SAP','constant:'+str(cs[0]));constants.append((m,cs[0]));continue
    if m in status:continue
    found=None
    for d in monos:
        ps=[S for S in subsets if all(tuple(sorted((d,*u))) in T for u in CR(S,3))]
        for U,V in product(ps,repeat=2):
            W=list(product(U,V))
            if any(a!=b for a,b in W) and not any(all(tuple(sorted((a,b,c,c))) in T for a,b in W) for c in P):
                found=(d,U,V);break
        if found:break
    if found:
        mark(m,'NON_AP','Ramsey_rectangle:'+str(found));ramsey.append(dict(mask=m,t=found[0],U=found[1],V=found[2]))
check(set(status)==canonical,'uncovered',sorted(canonical-set(status)))
check(bounded==752,'bounded count');check(len(constants)==268,'constant count');check(sum(v=='SAP' for v in status.values())==272,'SAP count')
check(all(status[m]=='NON_AP' for m in canonical if not any((d,)*4 in allowed(m) for d in P)),'bounded positive')
print('Certificate coverage:',dict(sorted(stats.items())))
print('Orbits:',len(canonical),'bounded:',bounded,'SAP:',sum(v=='SAP' for v in status.values()),'NON_AP:',sum(v=='NON_AP' for v in status.values()))
with open(root/'q3_full_classification.tsv','w') as f:
    f.write('mask\tstatus\tcertificate\n')
    for m in sorted(canonical):f.write(f'{m}\t{status[m]}\t{source[m]}\n')
with open(root/'q3_positive.tsv','w') as f:
    f.write('mask\tstrategy\n')
    for m in sorted(canonical):
        if status[m]=='SAP':f.write(f'{m}\t{source[m]}\n')
with open(root/'q3_ramsey_certificates.jsonl','w') as f:
    for r in ramsey:f.write(json.dumps(r)+'\n')
