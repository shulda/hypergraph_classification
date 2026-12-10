"""Bounded one-point AP/SAP counterexample search via libz3 SMT-LIB C API.
Usage: timeout 20s python targeted_sat.py --nmin 6 --nmax 8 --ms 900
No SAT/UNSAT result is trusted as a positive global result.
"""
from itertools import combinations as C, combinations_with_replacement as CR, permutations,product
import ctypes as ct, ctypes.util, argparse, json, time
P=tuple(range(3)); T=list(CR(P,4)); OPEN=[4153,5292,5772,5804,8126,14067,14270]
lib=ct.CDLL(ctypes.util.find_library('z3'))
def f(name,r,*a):
    z=getattr(lib,name);z.restype=r;z.argtypes=list(a);return z
ptr=ct.c_void_p; string=ct.c_char_p
mkcfg=f('Z3_mk_config',ptr); delcfg=f('Z3_del_config',None,ptr); mkctx=f('Z3_mk_context',ptr,ptr); delctx=f('Z3_del_context',None,ptr); ev=f('Z3_eval_smtlib2_string',string,ptr,string)
def OR(xs):
    xs=list(xs);return 'false' if not xs else xs[0] if len(xs)==1 else '(or '+' '.join(xs)+')'
def AND(xs):
    xs=list(xs);return 'true' if not xs else xs[0] if len(xs)==1 else '(and '+' '.join(xs)+')'
def NOT(x):return '(not '+x+')'
def run(m,n,k,ms):
    allowed={t for i,t in enumerate(T) if m>>i&1}; forbidden=set(product(P,repeat=4))-{v for v in product(P,repeat=4) if tuple(sorted(v)) in allowed}
    s=next((c for c in P if all(t.count(c)%2==0 for t in allowed)),None)
    E=list(C(range(n),2)); B=list(C(range(n),3)); e={p:i for i,p in enumerate(E)}; b={p:i for i,p in enumerate(B)}
    names=[f'{p}{i}' for p,num in [('a',len(E)),('b',len(E)),('t',len(B))] for i in range(num)]
    c=lambda name,d:f'{name}_{d}'
    st=[f'(set-option :timeout {ms})','(set-logic QF_FD)']
    def add(x):st.append('(assert '+x+')')
    for name in names:
        for d in P:st.append('(declare-const '+c(name,d)+' Bool)')
        add(OR(c(name,d) for d in P))
        for u,v in C(P,2):add(OR([NOT(c(name,u)),NOT(c(name,v))]))
    def tet(ns):
        for t in forbidden:add(OR(NOT(c(name,d)) for name,d in zip(ns,t)))
    for v in C(range(n),4):tet([f't{b[p]}' for p in C(v,3)])
    for i,v in enumerate(B):
        for p in 'ab':tet([f't{i}']+[f'{p}{e[u]}' for u in C(v,2)])
    if s is not None:
        for i,(u,v) in enumerate(E):
            eq=f'(= {c(f"a{i}",s)} {c(f"b{i}",s)})'
            add(eq if (u<k)==(v<k) else NOT(eq))
    else:
        add(OR(AND([c(f'a{i}',a),c(f'b{i}',b)]) for i in range(len(E)) for a in P for b in P if a!=b))
    # bad_{edge,zpair} iff the two links and those two completion colours make a forbidden tetrahedron.
    def bad(i,u,v):return f'bad{i}_{min(u,v)}{max(u,v)}'
    for i in range(len(E)):
        for u,v in CR(P,2):
            name=bad(i,u,v); st.append('(declare-const '+name+' Bool)')
            add('(= '+name+' '+OR(AND([c(f'a{i}',a),c(f'b{i}',b)]) for a,b in product(P,repeat=2) if tuple(sorted((a,b,u,v))) not in allowed)+')')
    if s is None:
        for z in product(P,repeat=n):add(OR(bad(i,z[u],z[v]) for i,(u,v) in enumerate(E)))
    else:
        D=tuple(d for d in P if d!=s)
        for S in (list(range(k)),list(range(k,n))):
            for z0 in product(D,repeat=len(S)):
                z=dict(zip(S,z0));add(OR(bad(e[u,v],z[u],z[v]) for u,v in C(S,2)))
    # Solver gets all clauses, then model (same context). A satisfiable model is audited separately.
    cfg=mkcfg(); ctx=mkctx(cfg);delcfg(cfg)
    try:
        out=ev(ctx,('\n'.join(st)+'\n(check-sat)').encode()).decode().strip()
        if out=='sat':
            import re
            vals=ev(ctx,('(get-value ('+' '.join(c(name,d) for name in names for d in P)+'))').encode()).decode()
            trues=set(re.findall(r'\((\w+) true\)',vals)); sol={name:next(d for d in P if c(name,d) in trues) for name in names}
            a=[sol[f'a{i}'] for i in range(len(E))];b0=[sol[f'b{i}'] for i in range(len(E))];t=[sol[f't{i}'] for i in range(len(B))]
            return out,dict(mask=m,n=n,k=k,a=a,b=b0,t=t)
        return out,None
    finally:delctx(ctx)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--nmin',type=int,default=6);p.add_argument('--nmax',type=int,default=8);p.add_argument('--ms',type=int,default=900);p.add_argument('--masks',type=int,nargs='+',default=OPEN);p.add_argument('--out',default='targeted_sat_witnesses.jsonl');args=p.parse_args();done=set()
    with open(args.out,'a') as f0:
        for n in range(args.nmin,args.nmax+1):
            for m in args.masks:
                if m in done:continue
                A=[t for i,t in enumerate(T) if m>>i&1];s=next((c for c in P if all(t.count(c)%2==0 for t in A)),None)
                for k in (range(3,n//2+1) if s is not None else [None]):
                    start=time.monotonic();res,w=run(m,n,k,args.ms); print(m,n,k,res,round(time.monotonic()-start,3),flush=True)
                    if w:
                        f0.write(json.dumps(w)+'\n');f0.flush();done.add(m);break
