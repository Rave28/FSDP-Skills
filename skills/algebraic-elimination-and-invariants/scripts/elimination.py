"""Exact rational polynomial elimination, invariant checks and paired trajectories.
No parsing/evaluation of untrusted symbolic strings. Run in a bounded process.
"""
import sympy as S
from exact_io import cli, keys, arr, q, integer
from itertools import combinations_with_replacement

class Limit(Exception):pass

def polynomial(terms,vs):
    expr=0
    if len(arr(terms))>100:raise ValueError('too many terms')
    for c,p in terms:
        p=[integer(i,0,8) for i in arr(p,len(vs))]
        if sum(p)>8:raise ValueError('degree cap')
        a=q(c);expr+=S.Rational(a.numerator,a.denominator)*S.prod(v**k for v,k in zip(vs,p))
    return checked(expr,vs)

def checked(e,vs):
    p=S.Poly(e,*vs,domain=S.QQ)
    if len(p.terms())>2000 or p.total_degree()>24:raise Limit('polynomial expansion limit')
    return p.as_expr()

def export(e,vs):
    return [[str(c),list(p)] for p,c in S.Poly(e,*vs,domain=S.QQ).terms() if c]

def subst(e,vs,vals):return checked(e.subs(dict(zip(vs,vals)),simultaneous=True),vs)

def basis(eq,vs):
    # SymPy exact Groebner algorithm; resource limits are external (see contract).
    return S.groebner(eq,*vs,order='lex',domain=S.QQ)

def original_certificate(target,eq,vs):
    """Optional exact bounded-degree identity in the original generators."""
    if target==0:return [[] for _ in eq]
    for degree in range(5):
        mons=[S.Integer(1)]
        for k in range(1,degree+1):
            mons.extend(S.prod(vs[i] for i in ids) for ids in combinations_with_replacement(range(len(vs)),k))
        if len(mons)*len(eq)>450:return None
        cols=[S.Poly(g*m,*vs,domain=S.QQ).as_dict() for g in eq for m in mons];rhs=S.Poly(target,*vs,domain=S.QQ).as_dict()
        exps=sorted(set(rhs).union(*(set(c) for c in cols)))
        if len(exps)>800:return None
        if not cols:return None
        M=S.Matrix([[c.get(e,0) for c in cols] for e in exps]);b=S.Matrix([rhs.get(e,0) for e in exps])
        try:sol,params=M.gauss_jordan_solve(b)
        except ValueError:continue
        sol=sol.subs({t:0 for t in params});mult=[S.expand(sum(sol[i*len(mons)+j]*m for j,m in enumerate(mons))) for i in range(len(eq))]
        assert S.expand(target-sum(x*y for x,y in zip(mult,eq)))==0
        return [export(t,vs) for t in mult]
    return None

def rational_point(x,n):
    a=[q(t) for t in arr(x,n)];return [S.Rational(t.numerator,t.denominator) for t in a]

def solve(d):
    mode=d.get('mode')
    if mode=='eliminate':
        keys(d,['mode','n','equations','eliminate'],['query','witness']);n=integer(d['n'],1,6);vs=S.symbols('x0:'+str(n));k=integer(d['eliminate'],0,n)
        eq=[polynomial(t,vs) for t in arr(d['equations'])]
        if len(eq)>12:raise ValueError('equation cap')
        G=basis(eq,vs); b=[p.as_expr() for p in G.polys]; unit=(b==[1]); out={'status':'EMPTY_COMPLEX_VARIETY' if unit else 'ELIMINATION_BASIS','basis':[export(p,vs) for p in b],'relations':[export(p,vs) for p in b if not p.free_symbols.intersection(vs[:k])],'eliminated_prefix':k,'scope':'QQ ideal and necessary relations on projected solutions; not exact real projected image'}
        if 'query' in d:
            p=polynomial(d['query'],vs);a,r=G.reduce(p);out['query_remainder']=export(r,vs);out['query_in_ideal']=r==0;out['basis_multipliers']=[export(x,vs) for x in a];assert S.expand(p-r-sum(x*y for x,y in zip(a,b)))==0
            if r==0:out['original_generator_multipliers']=original_certificate(p,eq,vs)
        if 'witness' in d:
            w=rational_point(d['witness'],n);m=dict(zip(vs,w));out['real_rational_domain_witness_valid']=all(p.subs(m)==0 for p in eq)
        return out
    if mode not in ('invariant','observe'):raise ValueError('unknown mode')
    keys(d,['mode','n','map','target'],['equations'] if mode=='invariant' else ['sensors','horizon','rival','equations'])
    n=integer(d['n'],1,3);x=S.symbols('x0:'+str(n));f=[polynomial(t,x) for t in arr(d['map'],n)];p=polynomial(d['target'],x)
    eq=[polynomial(t,x) for t in arr(d.get('equations',[]))]
    if len(eq)>8:raise ValueError('equation cap')
    if mode=='invariant':
        G=basis(eq,x); closure=[G.reduce(subst(t,x,f))[1] for t in eq]; delta=checked(subst(p,x,f)-p,x);r=G.reduce(delta)[1];unit=list(G)==[1]
        return {'status':'EMPTY_COMPLEX_VARIETY' if unit else ('INVARIANT_CERTIFIED' if all(t==0 for t in closure) and r==0 else 'NOT_CERTIFIED'),'delta':export(delta,x),'delta_remainder':export(r,x),'domain_closure_remainders':[export(t,x) for t in closure],'scope':'polynomial discrete map; ideal membership sufficient; no necessity claim on nonradical or real ideals'}
    if 'sensors' not in d or 'horizon' not in d:raise ValueError('missing sensors or horizon')
    h=integer(d['horizon'],0,4); sensors=[polynomial(t,x) for t in arr(d['sensors'])]
    if not 1<=len(sensors)<=4:raise ValueError('sensor cap')
    # Same deterministic dynamics, same specified input schedule (autonomous here).
    z=S.symbols('z0:'+str(n));v=x+z;w=list(x);observations=[];first=None;last=None;delta=p-p.xreplace(dict(zip(x,z)))
    ee=eq+[t.xreplace(dict(zip(x,z))) for t in eq]
    for k in range(h+1):
        observations.extend(subst(t,x,w) for t in sensors)
        pair=ee+[checked(t-t.xreplace(dict(zip(x,z))),v) for t in observations]
        G=basis(pair,v);a,r=G.reduce(delta);last=(G,a,r)
        if r==0 and list(G)!=[1] and first is None:first=k
        if k<h:w=[subst(t,x,w) for t in f]
    G,a,r=last;b=[g.as_expr() for g in G.polys];assert S.expand(delta-r-sum(u*t for u,t in zip(a,b)))==0
    unit=b==[1];out={'status':'EMPTY_COMPLEX_FIBER_RELATION' if unit else ('TARGET_EQUALITY_CERTIFIED' if r==0 else 'UNRESOLVED'),'first_certified_horizon':first,'horizon':h,'observations':[export(t,x) for t in observations],'pair_basis':[export(t,v) for t in b],'target_difference_remainder':export(r,v),'basis_multipliers':[export(t,v) for t in a],'scope':'exact deterministic polynomial histories, equality premises at initial time; ideal-membership sufficient not necessary, no noise guarantee'}
    if r==0 and not unit:out['original_generator_multipliers']=original_certificate(delta,pair,v)
    if 'rival' in d:
        aa,bb=arr(d['rival'],2);aa=rational_point(aa,n);bb=rational_point(bb,n);A=dict(zip(x,aa));B=dict(zip(x,bb));valid=all(t.subs(A)==t.subs(B)==0 for t in eq) and all(t.subs(A)==t.subs(B) for t in observations) and p.subs(A)!=p.subs(B)
        out['rival_valid']=valid
        if valid:out['status']='NONIDENTIFIABLE_WITNESS';out['target_values']=[str(p.subs(A)),str(p.subs(B))]
    return out

def run(d):
    try:return solve(d)
    except Limit as e:return {'status':'SEARCH_LIMIT','reason':str(e)}

if __name__=='__main__':cli(run)
