from itertools import permutations, combinations, combinations_with_replacement
from math import factorial, lcm, comb, log10
from collections import Counter

def cycle_lengths(p):
    seen=set(); ls=[]
    for i in range(len(p)):
        if i not in seen:
            j=i; k=0
            while j not in seen:
                seen.add(j); j=p[j]; k+=1
            ls.append(k)
    return ls

def power(p,k):
    a=tuple(range(len(p)))
    for _ in range(k): a=tuple(p[i] for i in a)
    return a

def edge_cycles(n,r):
    es=list(combinations(range(n),r)); ix={e:i for i,e in enumerate(es)}
    return Counter(tuple(sorted(cycle_lengths([ix[tuple(sorted(p[i] for i in e))] for e in es]))) for p in permutations(range(n)))

def fixed_vertex_orbits(p,ecs,n):
    ls=cycle_lengths(p)
    s=0
    for cyc,m in ecs.items():
        prod=1
        for k in cyc: prod*=sum(a for a in ls if k%a==0)
        s+=m*prod
    assert s%factorial(n)==0
    return s//factorial(n)

def count_masks(n,r,q):
    ecs=edge_cycles(n,r); total=0; hist=Counter()
    for p in permutations(range(q)):
        order=lcm(*cycle_lengths(p)); s=sum(fixed_vertex_orbits(power(p,k),ecs,n) for k in range(order)); assert s%order==0
        c=s//order; hist[c]+=1; total+=1<<c
    assert total%factorial(q)==0
    return fixed_vertex_orbits(tuple(range(q)),ecs,n), total//factorial(q),hist

for q in range(1,6):
    for r,n in [(3,4),(4,5),(3,5)]:
        N,A,hist=count_masks(n,r,q)
        if n==r+1:
            assert N==comb(q+r,r+1)
            types=list(combinations_with_replacement(range(q),n)); ix={t:i for i,t in enumerate(types)}
            h2=Counter(len(cycle_lengths([ix[tuple(sorted(p[i] for i in t))] for t in types])) for p in permutations(range(q)))
            assert hist==h2
        ecs=edge_cycles(n,r)
        s=0
        for p in permutations(range(q)):
            order=lcm(*cycle_lengths(p)); c=sum(fixed_vertex_orbits(power(p,k),ecs,n) for k in range(order))//order
            s+=1<<(c-len(cycle_lengths(p)))
        assert s%factorial(q)==0
        B=s//factorial(q)
        print(f'q={q} r={r} n={n}: types={N}, total={A if A.bit_length()<150 else "log10="+str(log10(A))}, bounded={B if B.bit_length()<150 else "log10="+str(log10(B))}, unbounded={A-B if (A-B).bit_length()<150 else "log10="+str(log10(A-B))}, cycles={dict(sorted(hist.items()))}')

# All hereditary pairs (T4,T5) at q=2 with no forbidden triples.
E=list(combinations(range(5),2)); ix={e:i for i,e in enumerate(E)}
P=[[ix[tuple(sorted(p[i] for i in e))] for e in E] for p in permutations(range(5))]
M=(1<<10)-1
canon=[min(sum(((m>>i)&1)<<pi[i] for i in range(10)) for pi in P) for m in range(1024)]
types=sorted(set(canon)); assert len(types)==34
support={t:sum(1<<j for j in {sum((t>>i)&1 for i,e in enumerate(E) if v in e) for v in range(5)}) for t in types}
comp={t:canon[M^t] for t in types}
def rev5(m):return sum(((m>>i)&1)<<(4-i) for i in range(5))
identity=swap=0
for T in range(32):
    V=[t for t in types if support[t]&~T==0]
    identity+=1<<len(V)
    if rev5(T)==T:
        f=sum(t==comp[t] for t in V)
        swap+=1<<((len(V)+f)//2)
print('all hereditary pairs T4,T5, q2:', (identity+swap)//2, 'labelled:',identity,'swap-fixed:',swap)
