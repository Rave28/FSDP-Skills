"""Exact finite transferable-utility least core and Shapley allocation."""
import itertools as it, math
import sympy as sp
from exact_io import arr, integer, keys, obj, q, cli

def rat(v):
    f=q(v);return sp.Rational(f.numerator,f.denominator)
def bounded_lp(cons,c):
    # Exact primal/dual optimum of a bounded feasible polytope, maximize c^T z.
    A=sp.Matrix([r[0] for r in cons]);b=sp.Matrix([r[1] for r in cons]);c=sp.Matrix(c);n=len(c);best=None
    for idx in it.combinations(range(len(cons)),n):
        T=A[list(idx),:]
        if T.det()==0:continue
        x=T.inv()*b[list(idx),:]
        if all(t<=0 for t in A*x-b) and (best is None or (c.T*x)[0]>(c.T*best)[0]):best=x
    assert best is not None
    dual=None;bind=[i for i,t in enumerate(A*best-b) if t==0]
    for idx in it.combinations(bind,n):
        T=A[list(idx),:]
        if T.det()==0:continue
        y=T.T.inv()*c
        if all(t>=0 for t in y):
            full=sp.zeros(len(cons),1)
            for j,i in enumerate(idx):full[i]=y[j]
            assert A.T*full==c and (b.T*full)[0]==(c.T*best)[0]
            dual=full;break
    assert dual is not None
    cert={'A':[[str(t) for t in row] for row in A.tolist()],'b':list(map(str,b)),'c':list(map(str,c)),'constraint_names':[r[2] for r in cons],'primal':list(map(str,best)),'dual':list(map(str,dual)),'objective':str((c.T*best)[0])}
    return best,cert

def uplift(v,V,n,N,names,singles):
    # Keep every proper coalition value fixed; find minimum NEW grand total >= V.
    # A sufficiently large common increment over singleton values gives a feasible cap.
    inc=max([sp.S(0),V-sum(singles)]+[v[m]-sum(singles[i] for i in range(n) if m>>i&1) for m in range(1,N)])
    cap=sum(singles)+n*inc
    cons=[([-int(bool(m>>i&1)) for i in range(n)],-v[m],'coalition:'+names[m]) for m in range(1,N)]
    cons.extend([([-1]*n,-V,'original_grand_value_floor'),([1]*n,cap,'feasible_total_cap')])
    x,cert=bounded_lp(cons,[-1]*n)
    return {'minimum_additional_grand_value':str(sum(x)-V),'repaired_grand_value':str(sum(x)),'allocation':list(map(str,x)),'certificate':cert,'scope':'all proper-coalition values fixed; extra grand-coalition-only value must actually be attainable and transferable'}

def run(d):
    keys(d,['players','values'],['allocation','compute_uplift'])
    p=arr(d['players']);n=integer(len(p),2,4)
    if any(type(s)!=str or not s or len(s)>40 or ',' in s for s in p) or len(set(p))!=n:raise ValueError('invalid players')
    N=(1<<n)-1; names={mask:','.join(p[i] for i in range(n) if mask>>i&1) for mask in range(N+1)}
    values=obj(d['values'])
    if set(values)!=set(names.values()):raise ValueError('complete canonical coalition table required (empty key for empty set)')
    v={m:rat(values[k]) for m,k in names.items()};V=v[N]
    if v[0]!=0:raise ValueError('empty coalition value must be zero')
    singles=[v[1<<i] for i in range(n)]
    shp=[sum(sp.Rational(math.factorial(m.bit_count())*math.factorial(n-m.bit_count()-1),math.factorial(n))*(v[m|1<<i]-v[m]) for m in range(N+1) if not m>>i&1) for i in range(n)]
    def assess(x):
        gaps={names[m]:str(v[m]-sum(x[i] for i in range(n) if m>>i&1)) for m in range(1,N)}
        block=[k for k,g in gaps.items() if sp.Rational(g)>0]
        return {'allocation':list(map(str,x)),'efficient':sum(x)==V,'individually_rational':all(x[i]>=singles[i] for i in range(n)),'blocking_coalitions':block,'coalition_excesses':gaps,'in_core':sum(x)==V and not block}
    res={'shapley':assess(shp),'scope':'deterministic TU game with hard singleton outside options; nonnegative common excess allowance epsilon, not normative fairness'}
    if 'allocation' in d:res['submitted']=assess([rat(t) for t in arr(d['allocation'],n)])
    if 'compute_uplift' in d and type(d['compute_uplift']) is not bool:raise ValueError('compute_uplift must be Boolean')
    if d.get('compute_uplift',False):res['grand_value_repair']=uplift(v,V,n,N,names,singles)
    if sum(singles)>V:
        res.update(status='NO_INDIVIDUALLY_RATIONAL_EFFICIENT_ALLOCATION',outside_option_sum=str(sum(singles)),grand_value=str(V));return res
    # variables x_0...x_(n-2), eps; eliminate x_last=V-sum x_i.
    def row(mask,soft):
        last=int(bool(mask>>(n-1)&1));return [last-int(bool(mask>>i&1)) for i in range(n-1)]+[-int(soft)],last*V-v[mask]
    cons=[]
    for i in range(n):
        a,b=row(1<<i,False);cons.append((a,b,'IR:'+p[i]))
    for m in range(1,N):
        if m.bit_count()>1:
            a,b=row(m,True);cons.append((a,b,'coalition:'+names[m]))
    base=singles[:];base[-1]+=V-sum(base)
    hi=max([sp.S(0)]+[v[m]-sum(base[i] for i in range(n) if m>>i&1) for m in range(1,N)])
    cons.extend([([0]*(n-1)+[-1],sp.S(0),'epsilon_nonnegative'),([0]*(n-1)+[1],hi,'feasible_upper_bound')])
    best,cert=bounded_lp(cons,[0]*(n-1)+[-1]);cert['maximum_negative_epsilon']=cert['objective']
    alloc=list(best[:-1]);alloc.append(V-sum(alloc));eps=best[-1]
    res.update(status='CORE_NONEMPTY' if eps==0 else 'CORE_EMPTY_LEAST_CORE_WITNESS',epsilon=str(eps),least_core=assess(alloc),certificate=cert)
    return res
if __name__=='__main__':cli(run)
