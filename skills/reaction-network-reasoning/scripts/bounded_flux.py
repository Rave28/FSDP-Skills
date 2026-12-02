"""Sharp target range in a small exact box-constrained steady flux model."""
import json,sys
from itertools import combinations,product
import sympy as s
from reaction import matrix,vector,vec


def solve(d):
    required={'S','balance','upper','target'};optional={'measurements','values'}
    if type(d) is not dict or not required<=d.keys() or set(d)-required-optional or ('measurements' in d)!=('values' in d):raise ValueError('unsupported or missing flux model fields')
    A=matrix(d['S']);n=A.cols
    if not 1<=n<=6:raise ValueError('1..6 fluxes required')
    b=vector(d['balance'],A.rows);u=vector(d['upper'],n);c=vector(d['target'],n)
    if any(x<0 for x in u):raise ValueError('negative capacity')
    if 'measurements' in d:
        M=matrix(d['measurements'],cols=n);A=A.col_join(M);b=b.col_join(vector(d['values'],M.rows))
    r=A.rank();scope='Exact admitted balance and additional linear equalities, independent finite flux caps; no kinetic, thermodynamic or field feasibility.'
    if A.row_join(b).rank()!=r:return dict(status='INCONSISTENT_EQUALITIES',scope=scope)
    keep=list(A.T.rref()[1]);E=A[keep,:] if keep else s.zeros(0,n);rhs=b[keep,:] if keep else s.zeros(0,1);I=s.eye(n);vertices=set()
    for idx in combinations(range(n),n-r):
        B=E.col_join(I[list(idx),:] if idx else s.zeros(0,n))
        if B.det()==0:continue
        inv=B.inv()
        for z in product(*[(0,u[j]) for j in idx]):
            v=inv*rhs.col_join(s.Matrix(z) if z else s.zeros(0,1))
            if A*v==b and all(0<=v[j]<=u[j] for j in range(n)):vertices.add(tuple(v))
    if not vertices:return dict(status='NO_ADMISSIBLE_FLUX',scope=scope)
    ranked=sorted((c.dot(s.Matrix(v)),v) for v in vertices);lo,x=ranked[0];hi,y=ranked[-1]
    return dict(status='EXACT_SHARP_FLUX_RANGE',range=[str(lo),str(hi)],minimizer=vec(x),maximizer=vec(y),target_identified=lo==hi,vertex_count=len(vertices),equality_rank=r,scope=scope)


def unique(pairs):
    d={}
    for k,v in pairs:
        if k in d:raise ValueError('duplicate JSON key')
        d[k]=v
    return d

if __name__=='__main__':
    try:
        if len(sys.argv)!=2:raise ValueError('one JSON path required')
        with open(sys.argv[1],'rb') as f:raw=f.read(1000001)
        if len(raw)>1000000:raise ValueError('input too large')
        print(json.dumps(solve(json.loads(raw,object_pairs_hook=unique)),indent=2))
    except (ValueError,TypeError,KeyError,OSError,ArithmeticError) as e:sys.exit(str(e))
