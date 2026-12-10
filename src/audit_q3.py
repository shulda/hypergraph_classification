"""Independent audit of explicit finite witnesses and orbit counts; not an AP proof."""
from itertools import combinations as C, combinations_with_replacement as CR, permutations, product
from collections import Counter
from functools import lru_cache
import csv
T = list(CR(range(3),4))
@lru_cache(None)
def allowed(m):
    return {t for i,t in enumerate(T) if m>>i&1}
def colex(n,k):
    return sorted(C(range(n),k),key=lambda t:t[::-1])
def orbit_count(n, k, alphabet):
    cells=list(C(range(n),k)); ix={e:i for i,e in enumerate(cells)}
    total=0; denom=0
    for p in permutations(range(n)):
        f=[ix[tuple(sorted(p[i] for i in e))] for e in cells]
        seen=set(); cycles=0
        for i in range(len(f)):
            if i in seen: continue
            cycles+=1
            while i not in seen:
                seen.add(i);i=f[i]
        total+=alphabet**cycles;denom+=1
    assert total%denom==0
    return total//denom
assert [orbit_count(n,2,6) for n in range(2,6)]==[6,56,2451,533358]
counts=Counter()
with open('q3_witnesses.tsv') as f:
    for r in csv.DictReader(f,delimiter='\t'):
        m,n=int(r['mask']),int(r['base_size']); Tm=allowed(m)
        a,b,t=[tuple(map(int,r[k])) for k in ('link_x_colex','link_y_colex','base_colex')]
        E=colex(n,2); B=colex(n,3); ei={e:i for i,e in enumerate(E)}; bi={e:i for i,e in enumerate(B)}
        assert len(a)==len(b)==len(E) and len(t)==len(B)
        ok=lambda xs: tuple(sorted(xs)) in Tm
        assert all(ok([t[bi[u]] for u in C(v,3)]) for v in C(range(n),4))
        for l in (a,b):
            assert all(ok([t[i]]+[l[ei[e]] for e in C(v,2)]) for i,v in enumerate(B))
        assert (a!=b)==(r['failure']=='AP')
        assert not any(all(ok([a[k],b[k],z[i],z[j]]) for k,(i,j) in enumerate(E)) for z in product(range(3),repeat=n))
        counts[n,r['failure']]+=1
print('Verified finite negative certificates:',dict(sorted(counts.items())))
with open('q3_survivors.tsv') as f:
    survivors=list(csv.DictReader(f,delimiter='\t'))
assert len(survivors)==53 and sum(int(r['SAP7']) for r in survivors)==52
print('Survivor file: 53 AP candidates, 52 SAP candidates (not positive certificates).')
