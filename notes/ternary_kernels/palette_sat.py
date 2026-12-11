#!/usr/bin/env python3
"""Bounded strong-palette counterexample search on the two AP6-surviving kernels.
The SAT formula permits identical links. UNSAT/unknown is NOT a positive global certificate.
Only explicit SAT witnesses are used to reject palettes. All output is append-free/fresh.
"""
from itertools import combinations as C, combinations_with_replacement as CR, permutations,product
import ctypes as ct, ctypes.util, argparse, csv, json, time
from pathlib import Path
P=tuple(range(4)); T=list(CR(P,4)); ix={t:i for i,t in enumerate(T)}
H=sum(1<<i for i,t in enumerate(T) if sum(a<2 for a in t)>=2)
PERMS=list(permutations(P)); maps={p:tuple(ix[tuple(sorted(p[a] for a in t))] for t in T) for p in PERMS}
def image(m,p):return sum(1<<j for i,j in enumerate(maps[p]) if m>>i&1)
def normalize(m,s):
    a=[image(m,p) for p in PERMS if sum(1<<p[i] for i in P if s>>i&1)==3]
    return min((v&H,v) for v in a)
def rows(path):return csv.DictReader(open(path),delimiter='\t')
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
def run(m,n,ms):
    allowed={t for i,t in enumerate(T) if m>>i&1}; forbidden=[v for v in product(P,repeat=4) if tuple(sorted(v)) not in allowed]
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
    def bad(i,u,v):return f'bad{i}_{min(u,v)}{max(u,v)}'
    for i in range(len(E)):
        for u,v in CR(range(2),2):
            name=bad(i,u,v); st.append('(declare-const '+name+' Bool)')
            add('(= '+name+' '+OR(AND([c(f'a{i}',a),c(f'b{i}',b)]) for a,b in product(P,repeat=2) if tuple(sorted((a,b,u,v))) not in allowed)+')')
    for z in product(range(2),repeat=n):add(OR(bad(i,z[u],z[v]) for i,(u,v) in enumerate(E)))
    cfg=mkcfg(); ctx=mkctx(cfg);delcfg(cfg)
    try:
        out=ev(ctx,('\n'.join(st)+'\n(check-sat)').encode()).decode().strip()
        if out=='sat':
            import re
            vals=ev(ctx,('(get-value ('+' '.join(c(name,d) for name in names for d in P)+'))').encode()).decode()
            trues=set(re.findall(r'\((\w+) true\)',vals)); sol={name:next(d for d in P if c(name,d) in trues) for name in names}
            a=[sol[f'a{i}'] for i in range(len(E))];b0=[sol[f'b{i}'] for i in range(len(E))];t=[sol[f't{i}'] for i in range(len(B))]
            return out,dict(mask=m,n=n,a=a,b=b0,t=t)
        return out,None
    finally:delctx(ctx)
def factor_types(w):
    n=w['n'];E=list(C(range(n),2));B=list(C(range(n),3));e={u:i for i,u in enumerate(E)};b={u:i for i,u in enumerate(B)}
    fs={tuple(sorted(w['t'][b[u]] for u in C(v,3))) for v in C(range(n),4)}
    for l in (w['a'],w['b']):
        for i,v in enumerate(B):fs.add(tuple(sorted([w['t'][i]]+[l[e[u]] for u in C(v,2)])))
    return sum(1<<ix[t] for t in fs)
def main():
    a=argparse.ArgumentParser();a.add_argument('--prefix',default='env_full');a.add_argument('--out',default='palette_sat_witnesses.jsonl');a.add_argument('--seconds',type=float,default=10);a.add_argument('--ms',type=int,default=250);a.add_argument('--nmax',type=int,default=7);args=a.parse_args()
    targets=[]
    for r in rows(args.prefix+'.flags.tsv'):
        m=int(r['T']);fl=int(r['AP6'])
        for s in range(16):
            if fl>>s&1:
                k,t=normalize(m,s);targets.append((m,s,k,t))
    assert len(targets)==61
    leaves=[(int(r['K']),int(r['U'])) for r in rows(args.prefix+'.leaves.tsv')];assert len(leaves)==23
    groups={v:[] for v in leaves}
    for row in targets:
        k,t=row[2:];leaf=next(v for v in leaves if v[0]==k and t&~v[1]==0);groups[leaf].append(row)
    groups=[g for g in groups.values() if g];remaining=set(targets);start=time.monotonic();calls=0
    with open(args.out,'x') as out:
        for n in range(5,args.nmax+1):
            pending=[(g,n) for g in groups];nextgroups=[]
            while pending and time.monotonic()-start<args.seconds:
                g,n=pending.pop();g=[r for r in g if r in remaining]
                if not g:continue
                k=g[0][2];U=0
                for r in g:assert k==r[2];U|=r[3]
                assert U&H==k
                res,w=run(U,n,args.ms);calls+=1
                if not w:
                    print('test',k,U,n,len(g),res,flush=True);nextgroups.append(g);continue
                F=factor_types(w);assert F&~U==0
                gone={r for r in remaining if r[2]==k and r[3]&F==F};remaining-=gone
                w.update(K=k,F=F,removed=len(gone));out.write(json.dumps(w)+'\n');out.flush()
                print('test',k,U,n,len(g),res,'globally removed',len(gone),flush=True)
                parts={}
                for r in g:
                    if r not in remaining:continue
                    missing=F&~r[3];assert missing;parts.setdefault(missing&-missing,[]).append(r)
                pending.extend((v,n) for v in parts.values())
            groups=nextgroups+[g for g,n in pending]
            if not remaining or time.monotonic()-start>=args.seconds:break
    print('calls',calls,'remaining',len(remaining),'elapsed',round(time.monotonic()-start,3),flush=True)
    with open(args.out+'.remaining.tsv','x') as f:
        f.write('mask\tS\tK\tnormalized\n');f.writelines('\t'.join(map(str,r))+'\n' for r in sorted(remaining))
if __name__=='__main__':main()
