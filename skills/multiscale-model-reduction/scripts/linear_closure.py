"""Minimal exact target row-space closure for fixed exogenous linear maps."""
import sympy as s
from orbit_io import cli, keys, arr, obj, vec, integer

def matrix(rows,n):
    return s.Matrix([[s.Rational(v.numerator,v.denominator) for v in vec(row,n)] for row in rows])

def strings(M):return [[str(v) for v in row] for row in M.tolist()]

def solve(d):
    keys(d,['targets','maps']);m=obj(d['maps']);integer(len(m),1,8)
    targets=arr(d['targets']);integer(len(targets),1,8);n=integer(len(arr(targets[0])),1,8)
    T=matrix(targets,n);maps={k:matrix(arr(A,n),n) for k,A in m.items()}
    if T.rank()==0:raise ValueError('at least one nonzero target required')
    basis=[];proof=[];C=s.zeros(0,n)
    def add(row,origin,word):
        nonlocal C
        new=C.col_join(row)
        if new.rank()>C.rows:C=new;basis.append(row);proof.append({'target_row':origin,'matrix_word':word})
    for j in range(T.rows):add(T[j,:],j,[])
    obstruction=None
    for name,A in maps.items():
        v=next((v for v in T.nullspace() if T*A*v!=s.zeros(T.rows,1)),None)
        if v is not None:
            obstruction={'mode':name,'difference':[str(x) for x in v],'next_target_difference':[str(x) for x in T*A*v]};break
    k=0
    while k<len(basis):
        for name,A in maps.items():add(basis[k]*A,proof[k]['target_row'],proof[k]['matrix_word']+[name])
        k+=1
    pivots=list(C.rref()[1]);R=C[:,pivots].inv();Q=T[:,pivots]*R;reduced={}
    assert Q*C==T
    for name,A in maps.items():
        D=(C*A)[:,pivots]*R;assert D*C==C*A;reduced[name]=strings(D)
    return {'status':'EXACT_MINIMUM_LINEAR_CLOSURE','dimension':C.rows,'basis':strings(C),'basis_provenance':proof,'target_map':strings(Q),'reduced_maps':reduced,'obstruction':obstruction,'scope':'All real initial states, common externally selected mode sequence, homogeneous exact linear maps; not state-dependent action menus, nonlinear reduction or physical identification.'}

if __name__=='__main__':cli(solve)
