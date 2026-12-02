#!/usr/bin/env python3
"""Exact two-stage plant/benign population census model. No biological protocols."""
from fractions import Fraction as F
from itertools import combinations
from sympy import Matrix, Rational
from exact_io import q, arr, vec, integer, keys, cli

def sm(v): return Rational(v.numerator,v.denominator)
def fr(v): return F(int(v.p),int(v.q))
def mat(rows): return Matrix([[sm(v) for v in row] for row in rows])
def dot(a,b): return sum((x*y for x,y in zip(a,b)),F(0))
def mv(M,x): return [dot(r,x) for r in M]
def mm(A,B): return [[dot(r,c) for c in zip(*B)] for r in A]

def vital(x):
    a,f,m,s=vec(x,4,True)
    if a+m>1 or s>1: raise ValueError('survival/maturation budget exceeded')
    return [[a,f],[m,s]]

def growth(M):
    (a,b),(c,d)=M
    # For a nonnegative two-by-two matrix, Perron root is at least both diagonal entries.
    det=(1-a)*(1-d)-b*c
    if max(a,d)>1 or det<0: return 'ABOVE_ONE'
    if det==0 or max(a,d)==1: return 'EQUAL_ONE'
    return 'BELOW_ONE'

def closure(M): return M[0][0]+M[1][0]==M[0][1]+M[1][1]

def project(d):
    keys(d,['mode','vital_rates','initial','cycles'])
    stages=[vital(v) for v in arr(d['vital_rates'])]
    if not 1<=len(stages)<=12: raise ValueError('1..12 stages in periodic word')
    x=vec(d['initial'],2,True); n=integer(d['cycles'],0,100)
    P=[[F(1),F(0)],[F(0),F(1)]]
    for M in stages: P=mm(M,P)
    trace=[x]
    for _ in range(n): trace.append(mv(P,trace[-1]))
    return {'status':'EXACT_DECLARED_PROJECTION','period_map':P,'period_perron_vs_one':growth(P),
        'stage_perron_vs_one':[growth(M) for M in stages], 'period_total_closure':closure(P),
        'stage_total_closure':[closure(M) for M in stages], 'cycle_states':trace,
        'cycle_totals':[sum(v) for v in trace],
        'scope':'Spectral threshold of the period map, not a claim for every initial cohort or real population.'}

def row(prep,channel):
    j,a=prep
    if channel=='juvenile':return [j,a,F(0),F(0)]
    if channel=='adult':return [F(0),F(0),j,a]
    if channel=='total':return [j,a,j,a]
    raise ValueError('unknown census channel')

def fit(d):
    keys(d,['mode','fertility_max','observations','target'],['menu'])
    fmax=q(d['fertility_max']);
    if fmax<0: raise ValueError('negative fertility cap')
    obs=arr(d['observations']);
    if len(obs)>24: raise ValueError('too many census readings')
    A=[]; b=[]
    for o in obs:
        keys(o,['initial','channel','value']);p=vec(o['initial'],2,True);v=q(o['value'])
        if v<0: raise ValueError('negative census value')
        A.append(row(p,o['channel']));b.append(v)
    t=vec(d['target'],4)
    E=mat(A) if A else Matrix.zeros(0,4); B=Matrix([sm(x) for x in b]) if b else Matrix.zeros(0,1)
    rank=E.rank()
    if E.row_join(B).rank()!=rank: return {'status':'INCONSISTENT_CENSUS_EQUALITIES'}
    indices=list(E.T.rref()[1]); E0=E[indices,:] if indices else Matrix.zeros(0,4);B0=B[indices,:] if indices else Matrix.zeros(0,1)
    # Compact feasible polytope with 4 coordinates; its vertices exist if nonempty.
    I=Matrix.eye(4); C=(-I).col_join(Matrix([[1,0,1,0],[0,1,0,0],[0,0,0,1]]));rhs=Matrix([0,0,0,0,1,sm(fmax),1])
    vs=set()
    for act in combinations(range(7),4-rank):
        M=E0.col_join(C[list(act),:] if act else Matrix.zeros(0,4));v=B0.col_join(rhs[list(act),:] if act else Matrix.zeros(0,1))
        if M.det()==0: continue
        x=M.inv()*v
        if E*x==B and all(z<=0 for z in C*x-rhs):vs.add(tuple(fr(z) for z in x))
    if not vs:return {'status':'NO_ADMISSIBLE_VITAL_RATES'}
    vs=sorted(vs); low=min(vs,key=lambda x:dot(t,x)); high=max(vs,key=lambda x:dot(t,x))
    interval=[dot(t,low),dot(t,high)]
    witness_by={}
    for v in vs: witness_by.setdefault(growth([list(v[:2]),list(v[2:])]),v)
    ans={'status':'EXACT_CENSUS_COMPATIBILITY','linear_census_rank':rank,'vertex_count':len(vs),
         'rate_intervals':[[min(v[i] for v in vs),max(v[i] for v in vs)] for i in range(4)],
         'target_interval':interval,'target_identified':interval[0]==interval[1],
         'target_min_witness':low,'target_max_witness':high,
         'spectral_threshold_vertex_witnesses':witness_by,
         'spectral_scope':'Each reported witness is real; absent threshold classes are not excluded by vertex checks.',
         'scope':'Exact expectation/census model with fixed rates and a supplied fertility cap, not noisy sample inference.'}
    menu=arr(d.get('menu',[]));
    if len(menu)>12: raise ValueError('too many offered census channels')
    names=[]; rows=[]
    for o in menu:
        keys(o,['id','initial','channel']); n=o['id']
        if type(n) is not str or not n or n in names: raise ValueError('invalid/duplicate census ID')
        names.append(n);rows.append(row(vec(o['initial'],2,True),o['channel']))
    if menu:
        tr=mat([t]); sol=None
        for k in range(len(menu)+1):
            for S in combinations(range(len(menu)),k):
                X=E.col_join(mat([rows[i] for i in S]) if S else Matrix.zeros(0,4))
                if X.col_join(tr).rank()==X.rank(): sol=[names[i] for i in S];break
            if sol is not None:break
        ans['rowspace_sufficient_menu']=sol
        ans['menu_scope']='Minimum count for unconstrained exact row-span sufficiency in this offered menu; feasibility of actual cohort preparation and noise not certified.'
    return ans

def competition(d):
    keys(d,['mode','intrinsic','competition'])
    r,t=vec(d['intrinsic'],2,True);A=arr(d['competition'],2);(a,b),(c,e)=[vec(v,2,True) for v in A]
    if min(r,t,a,b,c,e)<=0:raise ValueError('strictly positive competition and intrinsic coefficients required')
    K1=r/a;K2=t/e;v1=r-b*K2;v2=t-c*K1;D=a*e-b*c
    ans={'status':'EXACT_COMPETITION_EQUILIBRIA','single_species_equilibria':[[K1,F(0)],[F(0),K2]],
         'rare_species_linear_growth_at_other_equilibrium':[v1,v2], 'positive_coexistence':None,
         'scope':'Deterministic two benign plant populations with constant competitive coefficients, local equilibrium claims only.'}
    if D:
        x=(r*e-b*t)/D;y=(a*t-c*r)/D
        if x>0 and y>0:
            ans['positive_coexistence']=[x,y];ans['jacobian_trace']=-a*x-e*y;ans['jacobian_determinant']=x*y*D
            ans['local_coexistence_stability']='LOCALLY_ASYMPTOTICALLY_STABLE' if D>0 else 'SADDLE'
    else:
        ans['degenerate_equilibrium_lines']='CONSISTENT' if a*t==c*r and b*t==e*r else 'INCONSISTENT'
    if v1==0 or v2==0:ans['boundary_threshold']='DEGENERATE_ZERO_LINEAR_GROWTH'
    else:ans['boundary_threshold']='MUTUAL_POSITIVE_RARE_GROWTH' if min(v1,v2)>0 else ('MUTUAL_NEGATIVE_RARE_GROWTH' if max(v1,v2)<0 else 'ASYMMETRIC_RARE_GROWTH')
    return ans

def run(d):
    if d.get('mode')=='projection':return project(d)
    if d.get('mode')=='census':return fit(d)
    if d.get('mode')=='competition':return competition(d)
    raise ValueError('unknown mode')
if __name__=='__main__':cli(run)
