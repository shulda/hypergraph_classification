"""Bounded symbolic mask pilot; exclude proved positive families, learn negative cubes."""
from learn4 import *
import anchor4 as z3
import sparse4,sat4,local4
import ctypes as ct, time, re,argparse
L=list(product(P,repeat=2))
X=lambda t:f'X{t.bit_length()-1}'
OR,AND,NOT=z3.OR,z3.AND,z3.NOT
def bits(m):
    while m:b=m&-m;yield b;m-=b
def disj(F,H):return OR([NOT(X(b)) for b in bits(F)]+[X(b) for b in bits(H)])
def orbit(F,H):return {(image(F,p),image(H,p)) for p in PERMS}
def model(out):return sum(1<<int(i) for i in re.findall(r'\(X(\d+) true\)',out))
lib=ct.CDLL('./ap6lib.so');lib.ap6.argtypes=[ct.c_uint64,ct.POINTER(ct.c_int)];lib.ap6.restype=ct.c_int
def witness(m):
    out=(ct.c_int*16)()
    if lib.ap6(m,out):return dict(mask=m,n=4,a=list(out[:6]),b=list(out[6:12]),t=list(out[12:16]),kind='AP6')
    try:r=sparse4.find(m,3,'both',.2)
    except TimeoutError:r=None
    if r:return r
    for n in (5,6,7):
        _,r=sat4.run(m,n,None,250)
        if r:r['kind']='SAT';return r
    return None

def init_formula(maxlen):
    st=['(set-option :timeout 1000)','(set-logic QF_FD)']+[f'(declare-const X{i} Bool)' for i in range(len(T))]
    def add(x):st.append('(assert '+x+')')
    # exclude all currently proved positive families
    for c in P:add(OR(NOT(X(bit((a,b,c,c)))) for a,b in CR(P,2)))
    for pi in range(1,8):
        v=lambda x:(pi>>x)&1
        odd=[X(bit(t)) for t in T if sum(map(v,t))%2]
        for d,e in product(P,repeat=2):
            if v(d) or not v(e):continue
            req=[NOT(X(bit(t))) for t in T if sum(map(v,t))%2==0 and sum(x in (d,e) for x in t)>=2]
            add(OR(odd+req))
    add(OR(NOT(X(bit(t))) if t[0]^t[1]^t[2]^t[3]==0 else X(bit(t)) for t in T))
    # Exclude two-colour local rectangle certificates.
    # p and r are ordered types. B_abt means t can occur with a,b in a tetrahedron.
    B={}
    for a,b in CR(P,2):
        for t in P:
            name=f'B{a}{b}{t}';st.append('(declare-const '+name+' Bool)')
            add('(= '+name+' '+OR(X(bit((a,b,t,s))) for s in P)+')');B[a,b,t]=B[b,a,t]=name
    for d,e in C(P,2):
        ds=[X(bit((*p,d,d))) for p in L];es=[X(bit((*p,e,e))) for p in L]
        tests=[OR([ds[i],es[i]]) for i in range(16)]
        tests.extend(OR([NOT(ds[i]),NOT(es[i]),X(bit((*p,d,e)))]) for i,p in enumerate(L))
        for i,p in enumerate(L):
            for j,r in enumerate(L):
                if i==j:continue
                # If i forces d and j forces e then no compatible triangle containing both.
                for t in P:
                    tests.append(OR([NOT(ds[i]),es[i],ds[j],NOT(es[j]),NOT(B[p[0],r[0],t]),NOT(B[p[1],r[1],t])]))
        add(NOT(AND(tests)))
    # exact AP4/AP5 (no SAP requirement)
    for a,b in C(P,2):add(OR(X(bit((a,b,u,v))) for u,v in CR(P,2)))
    aux={}
    for pp in CR(range(16),3):
        if all(L[j][0]==L[j][1] for j in pp):continue
        A=[L[j][0] for j in pp];B=[L[j][1] for j in pp]
        M=set()
        for x,y,z in product(P,repeat=3):
            s=bit((*L[pp[0]],x,y))|bit((*L[pp[1]],x,z))|bit((*L[pp[2]],y,z));M.add(s)
        minimal=[]
        for m in sorted(M,key=lambda m:(m.bit_count(),m)):
            if not any(n&m==n for n in minimal):minimal.append(m)
        terms=[]
        for m in minimal:
            if m.bit_count()==1:terms.append(X(m));continue
            if m not in aux:
                name='Y'+str(m);aux[m]=name;st.append('(declare-const '+name+' Bool)');add('(= '+name+' '+AND(X(b) for b in bits(m))+')')
            terms.append(aux[m])
        for t in P:add(OR([NOT(X(bit((t,*A)))),NOT(X(bit((t,*B))))]+terms))
    # full symmetry break with lexicographic bit-vector comparison (unsigned)
    def bv(seq):return '(concat '+' '.join(f'(ite X{i} #b1 #b0)' for i in seq)+')'
    base=bv(list(reversed(range(35))))
    for p in PERMS[1:]:add('(bvule '+base+' '+bv([p[i] for i in reversed(range(35))])+')')
    cubes=set()
    for filename in ['learned.jsonl','cegar_500.jsonl','cegar_453.jsonl']:
        for r in map(json.loads,open(filename)):
            if 'F' not in r:continue
            F,H=r['F'],r['H']
            if filename!='learned.jsonl' or (F|H).bit_count()<=maxlen:cubes.update(orbit(F,H))
    for F,H in sorted(cubes):add(disj(F,H))
    return '\n'.join(st),cubes,len(aux)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--seconds',type=float,default=15);p.add_argument('--maxlen',type=int,default=12);p.add_argument('--iterations',type=int,default=1000);a=p.parse_args();start=time.monotonic()
    st,cubes,naux=init_formula(a.maxlen);print('seed cubes',len(cubes),'aux',naux,'formula chars',len(st),flush=True)
    cfg=z3.mkcfg();ctx=z3.mkctx(cfg);z3.delcfg(cfg)
    def ev(x):return z3.ev(ctx,x.encode()).decode().strip()
    try:
        out=ev(st);assert not out,out
        counts={}
        with open('cegar.jsonl','w') as f:
            for i in range(a.iterations):
                if time.monotonic()-start>a.seconds:break
                out=ev('(check-sat)')
                if out!='sat':print('solver',out,flush=True);break
                m=model(ev('(get-value ('+' '.join(f'X{i}' for i in range(35))+'))'))
                pos=local4.cert(m)
                if pos is not None:
                    f.write(json.dumps(dict(kind='LOCAL_SAP',certificate=pos))+'\n');f.flush();print('LOCAL_SAP',pos,flush=True);break
                r=witness(m)
                if r is None:
                    f.write(json.dumps(dict(mask=m,kind='OPEN'))+'\n');f.flush();print('OPEN',m,flush=True);break
                F,H=finite(m,r['n'],r['a'],r['b'],r['t']) if 'n' in r else sparse(r);F,H=canon(F,H)
                new=orbit(F,H)-cubes;assert new; cubes.update(new)
                assert not ev('\n'.join('(assert '+disj(u,v)+')' for u,v in sorted(new)))
                f.write(json.dumps(dict(F=F,H=H,certificate=r))+'\n');f.flush();k=r['kind'];counts[k]=counts.get(k,0)+1
                if i%20==0:print('step',i+1,counts,'elapsed',round(time.monotonic()-start,2),flush=True)
        print('end',counts,'elapsed',round(time.monotonic()-start,2),flush=True)
    finally:z3.delctx(ctx)
