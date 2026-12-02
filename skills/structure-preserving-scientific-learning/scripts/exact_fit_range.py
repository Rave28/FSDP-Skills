"""Sharp linear target range over all exactly compatible stochastic maps."""
from itertools import combinations
from sympy import Matrix, zeros
from exact_io import cli, keys, arr, vec
from conservative_fit import dataset, mat, out, fr

def solve(d):
    keys(d,['inputs','outputs','target_weights']);X,Y,k=dataset(d);W=mat([vec(row,k) for row in arr(d['target_weights'],k)])
    n=k*k;rows=[];rhs=[]
    for j in range(k):
        rows.append([int(i%k==j) for i in range(n)]);rhs.append(1)
    for i in range(k):
        for t in range(X.cols):
            rows.append([X[j%k,t] if j//k==i else 0 for j in range(n)]);rhs.append(Y[i,t])
    E=Matrix(rows);b=Matrix(rhs);r=E.rank();base={'rank':X.rank(),'scope':'Exact noiseless observations and a common nonnegative column-stochastic map; linear functional only, no statistical or physical validation.'}
    if E.row_join(b).rank()!=r:return dict(base,status='INCONSISTENT_EXACT_MODEL')
    inds=list(E.T.rref()[1]);A=E[inds,:];c=b[inds,:];vertices=set()
    for support in combinations(range(n),r):
        B=A[:,list(support)]
        if B.det()==0:continue
        z=B.inv()*c
        if any(v<0 for v in z):continue
        v=zeros(n,1)
        for i,value in zip(support,z):v[i]=value
        assert E*v==b;vertices.add(tuple(v))
    if not vertices:return dict(base,status='INCONSISTENT_EXACT_MODEL')
    scored=sorted((sum(a*b for a,b in zip(W,v)),v) for v in vertices)
    lo,x=scored[0];hi,y=scored[-1]
    return dict(base,status='EXACT_SHARP_TARGET_RANGE',range=[fr(lo),fr(hi)],minimizer=out(Matrix(k,k,x)),maximizer=out(Matrix(k,k,y)),unique_map=len(vertices)==1,vertices=len(vertices))

if __name__=='__main__':cli(solve)
