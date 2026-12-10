"""Symbolic search for q4 nonconstant anchor certificates, optionally excluding all parity quotients."""
from itertools import combinations as C, combinations_with_replacement as CR, product
from pathlib import Path
import ctypes as ct,ctypes.util, time, json, argparse,re
P=tuple(range(4));T=list(CR(P,4));ix={t:i for i,t in enumerate(T)};L=list(product(P,repeat=2))
lib=ct.CDLL(ctypes.util.find_library('z3'))
def f(name,r,*a):
    z=getattr(lib,name);z.restype=r;z.argtypes=list(a);return z
ptr=ct.c_void_p;string=ct.c_char_p
mkcfg=f('Z3_mk_config',ptr);delcfg=f('Z3_del_config',None,ptr);mkctx=f('Z3_mk_context',ptr,ptr);delctx=f('Z3_del_context',None,ptr);ev=f('Z3_eval_smtlib2_string',string,ptr,string)
def OR(xs):
    xs=list(xs);return 'false' if not xs else xs[0] if len(xs)==1 else '(or '+' '.join(xs)+')'
def AND(xs):
    xs=list(xs);return 'true' if not xs else xs[0] if len(xs)==1 else '(and '+' '.join(xs)+')'
def NOT(x):return '(not '+x+')'
def X(*t):return f'X{ix[tuple(sorted(t))]}'
def run(ms,mode):
    st=[f'(set-option :timeout {ms})','(set-logic QF_FD)'];names=[f'X{i}' for i in range(len(T))]+[f'f{p}_{d}' for p in range(16) for d in P]
    for name in names:st.append('(declare-const '+name+' Bool)')
    def add(x):st.append('(assert '+x+')')
    for p,(a,b) in enumerate(L):
        add(OR(f'f{p}_{d}' for d in P))
        for d,e in C(P,2):add(OR([NOT(f'f{p}_{d}'),NOT(f'f{p}_{e}')]))
        for d in P:add(OR([NOT(f'f{p}_{d}'),X(a,b,0,d)]))
    for c in P:add(OR(NOT(X(a,b,c,c)) for a,b in CR(P,2)))
    if mode=='nonparity':
        for pi in range(1,8):add(OR(X(*t) for t in T if sum((pi>>c)&1 for c in t)%2))
    if mode=='new':
        for pi in range(1,8):
            v=lambda x:(pi>>x)&1
            odd=[X(*t) for t in T if sum(map(v,t))%2]
            for d,e in product(P,repeat=2):
                if v(d) or not v(e):continue
                req=[NOT(X(*t)) for t in T if sum(map(v,t))%2==0 and sum(x in (d,e) for x in t)>=2]
                add(OR(odd+req))
        add(OR(NOT(X(*t)) if t[0]^t[1]^t[2]^t[3]==0 else X(*t) for t in T))
    for p,r,s in CR(range(16),3):
        # triangle compatibility symmetric in p,r,s; require all three choices of root
        A=[L[j][0] for j in (p,r,s)];B=[L[j][1] for j in (p,r,s)];name=f'c{p}_{r}_{s}'
        st.append('(declare-const '+name+' Bool)');add('(= '+name+' '+OR(AND([X(t,*A),X(t,*B)]) for t in P)+')')
        for u,v,w in set([(p,r,s),(p,s,r),(r,s,p)]):
            a,b=L[w]
            for d,e in product(P,repeat=2):
                if u==v and d!=e:continue
                add(OR([NOT(name),NOT(f'f{u}_{d}'),NOT(f'f{v}_{e}'),X(a,b,d,e)]))
    cfg=mkcfg();ctx=mkctx(cfg);delcfg(cfg)
    try:
        start=time.monotonic();out=ev(ctx,('\n'.join(st)+'\n(check-sat)').encode()).decode().strip();print(mode,out,round(time.monotonic()-start,3),flush=True)
        if out=='sat':
            out=ev(ctx,('(get-value ('+' '.join(names)+'))').encode()).decode();yes=set(re.findall(r'\((\w+) true\)',out));m=sum(1<<i for i in range(len(T)) if f'X{i}' in yes);F=[next(d for d in P if f'f{p}_{d}' in yes) for p in range(16)]
            cert=dict(mask=m,root=0,F=F,mode=mode)
            with open('anchor_certs.jsonl','a') as fo:fo.write(json.dumps(cert)+'\n');fo.flush()
            print(cert,flush=True)
    finally:delctx(ctx)
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--ms',type=int,default=5000);ap.add_argument('--mode',choices=['any','nonparity','new'],default='nonparity');a=ap.parse_args();run(a.ms,a.mode)
