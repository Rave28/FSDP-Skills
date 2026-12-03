"""Exact finite Markov flux and path-law constructions; logarithms approximate only."""
from math import log,log1p,fsum,isfinite
from common import F,fields,vector,matrix,integer,cli

def vm(p,M):
    n=len(p); return [sum((p[i]*M[i][j] for i in range(n)),F(0)) for j in range(n)]
def mm(A,B): return [vm(p,B) for p in A]
def identity(n): return [[F(i==j) for j in range(n)] for i in range(n)]
def joint(p,P): return [[p[i]*x for x in row] for i,row in enumerate(P)]
def transpose(A): return [list(row) for row in zip(*A)]
def probability(p,positive=False):
    if sum(p)!=1 or any(v<0 or (positive and v==0) for v in p): raise ValueError('invalid probability vector')
    return p

def transition(x,n):
    M=matrix(x,n,n,12)
    for row in M: probability(row)
    return M

def log_ratio(r):
    # Cancellation-resistant near 1; large ratios evaluated with integer logs.
    if F(1,2)<=r<=2: return log1p(float(r-1))
    return log(r.numerator)-log(r.denominator)

def entropy(a,b):
    """KL for equal-mass nonnegative arrays, not necessarily normalized (rate case)."""
    n=len(a); terms={}; unequal=False; missing=[]
    if sum(map(sum,a))!=sum(map(sum,b)): raise ArithmeticError('unequal comparison mass')
    for i in range(n):
        for j in range(n):
            p,q=a[i][j],b[i][j]
            if p!=q: unequal=True
            if p and not q: missing.append([i,j])
            elif p and p!=q:
                r=p/q; terms[r]=terms.get(r,F(0))+p
    if missing: return {'status':'INFINITE','support_witnesses':missing,'value_nats_approx':None}
    return term_result(terms,'POSITIVE_FINITE' if unequal else 'ZERO')

def term_result(terms,status):
    # Exact rational coefficients and logarithm arguments; no floating test for positivity.
    val=0.0 if status=='ZERO' else None
    try:
        val=fsum(float(w)*log_ratio(r) for r,w in terms.items())
        if not isfinite(val) or (status=='POSITIVE_FINITE' and val<=0): val=None
    except (OverflowError,ValueError): val=None
    return {'status':status,'terms':[{'weight':w,'ratio':r} for r,w in sorted(terms.items()) if w and r!=1], 'value_nats_approx':val,'approximation_note':'ordinary floating point; status is exact, not thresholded'}

def cycles(Fx):
    n=len(Fx); J=[[max(F(0),Fx[i][j]-Fx[j][i]) for j in range(n)] for i in range(n)]; initial=[row[:] for row in J]; out=[]
    while any(any(row) for row in J):
        i=next(i for i,row in enumerate(J) if any(row)); path=[]; ix={}
        while i not in ix:
            ix[i]=len(path); path.append(i)
            # Residual nonnegative circulation has a successor at each arrived vertex.
            i=next((j for j,x in enumerate(J[i]) if x>0),None)
            if i is None: raise ArithmeticError('not a circulation')
        path=path[ix[i]:]; edges=list(zip(path,path[1:]+path[:1])); w=min(J[u][v] for u,v in edges)
        ratio=F(1); inf=False
        for u,v in edges:
            J[u][v]-=w
            if Fx[v][u]==0: inf=True
            else: ratio*=Fx[u][v]/Fx[v][u]
        out.append({'cycle':path,'current':w,'affinity_ratio':None if inf else ratio,'affinity_status':'INFINITE' if inf else 'POSITIVE_FINITE'})
    rebuilt=[[F(0)]*n for _ in range(n)]
    for c in out:
        path=c['cycle']
        for i,j in zip(path,path[1:]+path[:1]): rebuilt[i][j]+=c['current']
    if rebuilt!=initial: raise ArithmeticError('cycle reconstruction failure')
    return out

def stationary(d):
    fields(d,['mode','kind','operator','stationary'],['groups']); p=probability(vector(d['stationary'],cap=12),True); n=len(p)
    kind=d['kind']
    if kind=='discrete':
        M=transition(d['operator'],n)
        if vm(p,M)!=p: raise ValueError('not stationary')
        X=joint(p,M)
    elif kind=='continuous':
        M=matrix(d['operator'],n,n,12)
        if any(sum(row)!=0 or any(x<0 for j,x in enumerate(row) if j!=i) for i,row in enumerate(M)) or any(vm(p,M)): raise ValueError('invalid stationary generator')
        X=[[p[i]*M[i][j] if i!=j else F(0) for j in range(n)] for i in range(n)]
    else: raise ValueError('unknown process kind')
    if any(sum(X[i])!=sum(X[j][i] for j in range(n)) for i in range(n)): raise ArithmeticError('flux divergence')
    # Pair current-weighted log ratios, exact positivity from positive terms.
    pair_terms={}; infinite=[]
    for i in range(n):
        for j in range(i+1,n):
            a,b=X[i][j],X[j][i]
            if a==b: continue
            hi,lo=max(a,b),min(a,b)
            if lo==0: infinite.append([i,j]); continue
            r=hi/lo; pair_terms[r]=pair_terms.get(r,F(0))+hi-lo
    ep={'status':'INFINITE','support_witnesses':infinite,'value_nats_approx':None} if infinite else term_result(pair_terms,'POSITIVE_FINITE' if pair_terms else 'ZERO')
    out={'status':'STATIONARY_FLUX_CERTIFIED','kind':kind,'flux':X,'net_currents':[[X[i][j]-X[j][i] for j in range(n)] for i in range(n)],'detailed_balance':ep['status']=='ZERO','entropy_production':ep,'cycle_decomposition':cycles(X),'units':'nats per step' if kind=='discrete' else 'nats per declared time unit','comparison':'stationary path reversal with identity state involution; physical interpretation requires time-even state semantics and the admitted reverse model','physical_work_heat':'not inferred'}
    if 'groups' in d:
        g=d['groups']
        if not isinstance(g,list) or len(g)!=n or any(not isinstance(v,str) or not 1<=len(v)<=64 for v in g): raise ValueError('invalid groups')
        names=sorted(set(g)); ix={v:i for i,v in enumerate(names)}; k=len(names); C=[[F(0)]*k for _ in range(k)]
        for i in range(n):
            for j in range(n): C[ix[g[i]]][ix[g[j]]]+=X[i][j]
        out['coarse_graining']={'groups':names,'aggregated_flux':C,'pair_law_asymmetry':entropy(C,transpose(C)),'scope':'stationary aggregated edge flux; no Markov lumpability assumed; log-sum bound on fine asymmetry'}
    return out

def protocol(d):
    fields(d,['mode','initial','forward_stages','reverse_kernels_by_forward_stage'])
    p=probability(vector(d['initial'],cap=12)); n=len(p); Fwd=d['forward_stages']; Rev=d['reverse_kernels_by_forward_stage']
    if not isinstance(Fwd,list) or not isinstance(Rev,list) or not 1<=len(Fwd)<=12 or len(Rev)!=len(Fwd): raise ValueError('stage count mismatch or outside contract')
    P=[transition(x,n) for x in Fwd]; Q=[transition(x,n) for x in Rev]; start=p[:]; M=identity(n); stages=[]; history=[p]; terms={}; inf=False
    for A,B in zip(P,Q):
        nextp=vm(p,A); f=joint(p,A); r=transpose(joint(nextp,B)); k=entropy(f,r); stages.append(k)
        if k['status']=='INFINITE': inf=True
        else:
            for t in k['terms']: terms[t['ratio']]=terms.get(t['ratio'],F(0))+t['weight']
        M=mm(M,A); p=nextp; history.append(p)
    R=identity(n)
    for B in reversed(Q): R=mm(R,B)
    ep=entropy(joint(start,M),transpose(joint(p,R)))
    status='ZERO' if all(s['status']=='ZERO' for s in stages) else 'POSITIVE_FINITE'
    path={'status':'INFINITE','value_nats_approx':None} if inf else term_result(terms,status)
    if path['status']=='ZERO' and ep['status']!='ZERO': raise ArithmeticError('path-endpoint inconsistency')
    if path['status']!='INFINITE' and ep['status']=='INFINITE': raise ArithmeticError('endpoint support inconsistency')
    return {'status':'PATH_LAW_DECOMPOSITION','forward_marginals':history,'forward_endpoint_transition':M,'reverse_endpoint_transition':R,'stage_relative_entropies':stages,'path_relative_entropy':path,'endpoint_relative_entropy':ep,'same_forward_protocol_swapped_endpoint':entropy(joint(start,M),transpose(joint(start,M))),'scope':'reverse starts at forward final law; reverse kernels supplied in forward-index order and executed in reverse order; endpoint KL <= path KL by data processing; physical reversal/work requires independent model'}

def solve(d):
    if not isinstance(d,dict): raise ValueError('expected object')
    if d.get('mode')=='stationary': return stationary(d)
    if d.get('mode')=='protocol': return protocol(d)
    raise ValueError('unknown mode')
if __name__=='__main__': cli(solve)
