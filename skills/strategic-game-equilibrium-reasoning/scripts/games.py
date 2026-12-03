#!/usr/bin/env python3
"""Exact bounded two-player normal-form equilibrium families and correlated optima."""
from fractions import Fraction as F
from itertools import combinations, product
import json, re, sys


def rat(x):
    if type(x) is int:
        if abs(x).bit_length()>256:raise ValueError('integer too large')
        return F(x)
    if not isinstance(x,str) or len(x)>80 or not re.fullmatch(r'[+-]?\d+(?:/\d+|\.\d+)?',x):raise ValueError('use exact finite rational strings or integers')
    return F(x)


def obj(pairs):
    d={}
    for k,v in pairs:
        if k in d:raise ValueError('duplicate JSON key: '+k)
        d[k]=v
    return d


def require(d,fields):
    if not isinstance(d,dict) or set(d)!=set(fields):raise ValueError('expected keys '+str(fields))


def game(d):
    A,B=d['row'],d['column']
    if not isinstance(A,list) or not isinstance(B,list) or not 1<=len(A)<=3 or len(B)!=len(A):raise ValueError('1..3 actions per player')
    if any(not isinstance(r,list) for r in A+B):raise ValueError('matrix rows must be lists')
    m=len(A[0]);n=len(A)
    if not 1<=m<=3 or any(len(r)!=m for r in A+B):raise ValueError('rectangular equal shapes, 1..3 actions')
    return [[rat(x) for x in r] for r in A],[[rat(x) for x in r] for r in B]


def dot(a,b):return sum((x*y for x,y in zip(a,b)),F(0))
def basis(i,n):return tuple(F(i==j) for j in range(n))

def rref(eq,n):
    """Independent equivalent equalities, or None for contradiction."""
    a=[list(map(F,r))+[F(v)] for r,v in eq];j=0
    for k in range(n):
        p=next((i for i in range(j,len(a)) if a[i][k]),None)
        if p is None:continue
        a[j],a[p]=a[p],a[j];w=a[j][k];a[j]=[v/w for v in a[j]]
        for i in range(len(a)):
            if i!=j and a[i][k]:
                w=a[i][k];a[i]=[v-w*u for v,u in zip(a[i],a[j])]
        j+=1
    if any(not any(r[:n]) and r[n] for r in a):return None
    return [(tuple(r[:n]),r[n]) for r in a[:j]]


def vertices(eq,ineq,n):
    """All vertices of a DECLARED bounded polytope; exact finite enumeration."""
    eq=rref(eq,n)
    if eq is None:return []
    result=set();needed=n-len(eq)
    for ids in combinations(range(len(ineq)),needed):
        rows=rref(eq+[ineq[i] for i in ids],n)
        if rows is None or len(rows)!=n:continue
        x=tuple(v for _,v in rows) # full rank RREF identity
        if all(dot(r,x)<=v for r,v in ineq):result.add(x)
    return sorted(result)


def probability_ineq(n):return [(tuple(-x for x in basis(i,n)),F(0)) for i in range(n)]

def extend(x,indices,n):
    a=[F(0)]*n
    for i,v in zip(indices,x):a[i]=v
    return tuple(a)


def supports(n):return [s for k in range(1,n+1) for s in combinations(range(n),k)]


def side(indices,other_support,payoffs):
    # For a player mixture over 'indices', constrain the other player's
    # selected support to best responses. payoffs indexed [other_action][action].
    n=len(indices);anchor=other_support[0]
    diff=lambda k:tuple(payoffs[k][i]-payoffs[anchor][i] for i in indices)
    eq=[((F(1),)*n,F(1))]+[(diff(k),F(0)) for k in other_support[1:]]
    ineq=probability_ineq(n)+[(diff(k),F(0)) for k in range(len(payoffs)) if k not in other_support]
    vs=vertices(eq,ineq,n)
    # Strictly positive mixture on declared support exists iff every coordinate
    # is positive at some vertex. Average all vertices gives one witness.
    if not vs or any(not any(v[i]>0 for v in vs) for i in range(n)):return None
    w=tuple(sum(v[i] for v in vs)/len(vs) for i in range(n))
    return vs,w


def prob(x,n):
    if not isinstance(x,(tuple,list)) or len(x)!=n:raise ValueError('probability shape')
    x=tuple(rat(v) for v in x)
    if min(x)<0 or sum(x)!=1:raise ValueError('probabilities must sum to one and be nonnegative')
    return x


def audit(A,B,p,q):
    n,m=len(A),len(A[0]);u=[dot(r,q) for r in A];v=[dot(p,[B[i][j] for i in range(n)]) for j in range(m)]
    e=(dot(p,u),dot(q,v));regret=(max(u)-e[0],max(v)-e[1])
    return {'expected_payoffs':e,'best_response_values':[max(u),max(v)],'unilateral_regret':regret,'is_nash':regret==(0,0)}


def nash(A,B):
    n,m=len(A),len(A[0]);BT=list(zip(*B));components=[]
    for S in supports(n):
        for T in supports(m):
            p=side(S,T,BT);q=side(T,S,A)
            if p is None or q is None:continue
            pv,pw=p;qv,qw=q;pw=extend(pw,S,n);qw=extend(qw,T,m)
            pp=[extend(x,S,n) for x in pv];qq=[extend(x,T,m) for x in qv]
            a=audit(A,B,pw,qw);assert a['is_nash']
            assert all(audit(A,B,x,y)['is_nash'] for x in pp for y in qq)
            components.append({'row_support':S,'column_support':T,'row_polytope_vertices':pp,'column_polytope_vertices':qq,'row_witness':pw,'column_witness':qw,'witness_audit':a})
    assert components # finite games have a Nash equilibrium
    pure=[(i,j) for i in range(n) for j in range(m) if audit(A,B,basis(i,n),basis(j,m))['is_nash']]
    vals={A[i][j]+B[i][j] for i in range(n) for j in range(m)}
    cs=None
    if len(vals)==1:
        w=components[0];p,q=w['row_witness'],w['column_witness'];pay=audit(A,B,p,q)['expected_payoffs'][0]
        lo=min(dot(p,[A[i][j] for i in range(n)]) for j in range(m));hi=max(dot(r,q) for r in A);assert lo==hi==pay
        cs={'constant_sum':next(iter(vals)),'row_value':pay,'row_security_strategy':p,'column_security_strategy':q,'primal_security_lower':lo,'dual_security_upper':hi}
    return {'status':'EXACT_NASH_SUPPORT_FAMILIES','support_components':components,'pure_equilibria':pure,'constant_sum_certificate':cs,'scope':'All Nash equilibria in the declared finite two-player complete-information normal-form game with independent mixed strategies. Closed products can overlap; not equilibrium selection or observed behavior.'}


def ce_inequalities(A,B):
    n,m=len(A),len(A[0]);N=n*m;out=[]
    for i in range(n):
        for k in range(n):
            if i!=k:out.append((tuple(A[k][j]-A[a][j] if a==i else F(0) for a in range(n) for j in range(m)),F(0)))
    for j in range(m):
        for l in range(m):
            if j!=l:out.append((tuple(B[i][l]-B[i][b] if b==j else F(0) for i in range(n) for b in range(m)),F(0)))
    return out


def ce_audit(A,B,x):
    n,m=len(A),len(A[0]);rows=ce_inequalities(A,B);slack=[-dot(r,x) for r,_ in rows];pa=dot(x,[v for r in A for v in r]);pb=dot(x,[v for r in B for v in r]);
    return {'expected_payoffs':[pa,pb],'recommendation_deviation_slacks':slack,'is_correlated_equilibrium':all(s>=0 for s in slack)}


def correlated(A,B,objective,weights):
    n,m=len(A),len(A[0]);N=n*m
    if n>2 or m>2:raise ValueError('correlated optimization limited to at most 2x2')
    if objective not in ('weighted','egalitarian'):raise ValueError('declare weighted or egalitarian objective')
    a=[x for row in A for x in row];b=[x for row in B for x in row];eq=[((F(1),)*N,F(1))];ineq=probability_ineq(N)+ce_inequalities(A,B)
    if objective=='weighted':
        if not isinstance(weights,list) or len(weights)!=2:raise ValueError('declare two weights')
        w=list(map(rat,weights))
        if min(w)<0 or not any(w):raise ValueError('nonnegative weights, at least one positive')
        c=[w[0]*u+w[1]*v for u,v in zip(a,b)];dim=N
    else:
        if weights is not None:raise ValueError('egalitarian mode requires null weights')
        dim=N+1;eq=[(r+(F(0),),v) for r,v in eq];ineq=[(r+(F(0),),v) for r,v in ineq]
        lo,hi=min(a+b),max(a+b)
        ineq.extend([(tuple(-u for u in a)+(F(1),),F(0)),(tuple(-v for v in b)+(F(1),),F(0)),((F(0),)*N+(F(-1),),-lo),((F(0),)*N+(F(1),),hi)])
        c=[F(0)]*N+[F(1)]
    vs=vertices(eq,ineq,dim);assert vs
    best=max(dot(c,v) for v in vs);witnesses=[v for v in vs if dot(c,v)==best];x=witnesses[0][:N];a=ce_audit(A,B,x);assert a['is_correlated_equilibrium']
    return {'status':'EXACT_CORRELATED_OPTIMUM','objective':objective,'optimum':best,'vertices_checked':len(vs),'maximizing_vertices':witnesses,'joint_distribution':[x[i*m:(i+1)*m] for i in range(n)],'audit':a,'scope':'Exact vertex optimum over the declared bounded correlated-equilibrium polytope (extended with payoff floor for egalitarian). Conditional recommendations assumed privately observed; no enforcement, participation or real-world selection established.'}


def run(d):
    if not isinstance(d,dict):raise ValueError('expected object')
    mode=d.get('mode');common=['mode','row','column']
    extra={'nash':[],'audit_nash':['p','q'],'correlated':['objective','weights'],'audit_correlated':['distribution']}.get(mode)
    if extra is None:raise ValueError('unknown mode')
    require(d,common+extra);A,B=game(d);n,m=len(A),len(A[0])
    if mode=='nash':return nash(A,B)
    if mode=='audit_nash':return {'status':'NASH_AUDIT',**audit(A,B,prob(d['p'],n),prob(d['q'],m))}
    if mode=='correlated':return correlated(A,B,d['objective'],d['weights'])
    x=d['distribution']
    if not isinstance(x,list) or len(x)!=n or any(not isinstance(r,list) or len(r)!=m for r in x):raise ValueError('distribution shape')
    return {'status':'CORRELATED_AUDIT',**ce_audit(A,B,prob([v for r in x for v in r],n*m))}


def encode(x):
    if isinstance(x,F):return str(x)
    raise TypeError(type(x).__name__)

if __name__=='__main__':
    try:
        if len(sys.argv)>2:raise ValueError('supply one JSON file or stdin')
        inp=open(sys.argv[1],encoding='utf8') if len(sys.argv)==2 else sys.stdin
        print(json.dumps(run(json.load(inp,object_pairs_hook=obj)),default=encode,indent=2,sort_keys=True))
    except (ValueError,TypeError,KeyError,ZeroDivisionError,AttributeError,IndexError) as exc:
        print(json.dumps({'status':'INVALID_INPUT','reason':str(exc)}),file=sys.stderr);sys.exit(2)
