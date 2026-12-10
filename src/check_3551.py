"""Independent explicit 8-vertex AP witness for mask 3551."""
from itertools import combinations as C, combinations_with_replacement as CR, product
m = 3551
T = {t for i,t in enumerate(CR(range(3),4)) if m>>i&1}
assert T == set(CR(range(3),4)) - {(0,0,2,2),(0,2,2,2),(1,1,2,2),(1,2,2,2),(2,2,2,2)}
A = tuple(range(5))
E = {tuple(sorted((i,(i+1)%5))) for i in A}
base = {t:int(sum(e in E for e in C(t,2))==2) for t in C(A,3)}
# u=5; x and y both represented by 6 in their individual factors.
base.update({(i,j,5):0 for i,j in C(A,2)})
f = []
for k in range(2):
    b = dict(base)
    b.update({(i,j,6):2 if (i,j) in E else 0 for i,j in C(A,2)})
    b.update({(i,5,6):int(k==1 and i==4) for i in A})
    assert all(tuple(sorted(b[t] for t in C(v,3))) in T for v in C(range(7),4))
    f.append(b)
assert f[0]!=f[1]
assert not any(all(tuple(sorted((f[0][i,j,6],f[1][i,j,6],z[i],z[j]))) in T
    for i,j in C(range(6),2)) for z in product(range(3),repeat=6))
print("Verified mask 3551: AP failure on eight vertices.")
