"""Minimum sufficient census menu on the admitted compact vital-rate polytope."""
from fractions import Fraction as F
from itertools import combinations
from sympy import Matrix
from exact_io import keys, arr, vec, q, cli
from demography import fit, row, mat, dot, fr


def solve(d):
    keys(d,['mode','fertility_max','observations','target','menu'])
    if d['mode']!='census':raise ValueError('census mode required')
    base={k:v for k,v in d.items() if k!='menu'}
    initial=fit(base);scope='All compatible fixed vital rates, exact future readings from the offered cohorts; no physical preparation or field inference.'
    if initial['status']!='EXACT_CENSUS_COMPATIBILITY':return dict(initial,scope=scope)
    target=vec(d['target'],4);T=mat([target]);fmax=q(d['fertility_max'])
    E=[row(vec(o['initial'],2,True),o['channel']) for o in d['observations']]
    rhs=[q(o['value']) for o in d['observations']]
    C=[[-int(i==j) for j in range(4)] for i in range(4)]+[[1,0,1,0],[0,1,0,0],[0,0,0,1]]
    caps=[0,0,0,0,1,fmax,1];tight=[];interior=[]
    for a,b in zip(C,caps):
        r=fit(dict(base,target=a));lo,hi=r['target_interval']
        if lo==b:E.append(a);rhs.append(b);tight.append({'row':a,'value':b})
        else:interior.append(r['target_min_witness'])
    # Average strict-slack witnesses: relative interior of this polytope.
    w=[sum(v[j] for v in interior)/len(interior) for j in range(4)] if interior else list(initial['target_min_witness'])
    menu=arr(d['menu']);names=[];rows=[]
    if len(menu)>12:raise ValueError('too many offered census channels')
    for o in menu:
        keys(o,['id','initial','channel']);n=o['id']
        if type(n) is not str or not n or n in names:raise ValueError('invalid/duplicate census ID')
        names.append(n);rows.append(row(vec(o['initial'],2,True),o['channel']))
    out={'target_interval':initial['target_interval'],'always_active_constraints':tight,'scope':scope}
    def design(indices):
        rr=E+[rows[i] for i in indices]
        return mat(rr) if rr else Matrix.zeros(0,4)
    for k in range(min(4,len(menu))+1):
        for I in combinations(range(len(menu)),k):
            A=design(I)
            if A.col_join(T).rank()!=A.rank():continue
            if A.rows:
                z,p=A.T.gauss_jordan_solve(T.T);weights=[fr(v.subs({u:0 for u in p})) for v in z]
            else:weights=[]
            assert A.T*Matrix(weights)==T.T if weights else T==Matrix.zeros(1,4)
            return dict(out,status='EXACT_MINIMUM_MENU',selected=[names[i] for i in I],known_offset=dot(weights[:len(E)],rhs),future_weights=weights[len(E):])
    A=design(range(len(menu)));h=next([fr(z) for z in v] for v in A.nullspace() if (T*v)[0]!=0)
    step=min([F(1)]+[(b-dot(a,w))/abs(dot(a,h)) for a,b in zip(C,caps) if dot(a,h)!=0])/2
    assert step>0
    x=[a-step*b for a,b in zip(w,h)];y=[a+step*b for a,b in zip(w,h)]
    assert all(dot(a,z)<=b for z in (x,y) for a,b in zip(C,caps))
    assert all(dot(a,x)==dot(a,y)==b for a,b in zip(E,rhs)) and all(dot(a,x)==dot(a,y) for a in rows)
    return dict(out,status='NO_SUFFICIENT_OFFERED_MENU',selected=None,rival_rates=[x,y],rival_targets=[dot(target,x),dot(target,y)])


if __name__=='__main__':cli(solve)
