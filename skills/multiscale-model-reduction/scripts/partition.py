#!/usr/bin/env python3
"""Exact smallest memory dimension among contiguous sorted spectral partitions
passing the additive width-based upper certificate, not globally optimal ROM.
"""
import json,sys
import sympy as s
from certify import certify,rat,mat,psd


def interval_costs(d,B,alpha):
    n=len(d); C=s.diag(*[1/x for x in d])*B; costs={}
    for i in range(n):
        c2=s.S.Zero
        for j in range(i+1,n+1):
            c2+=sum(x*x for x in C[j-1,:]); l=d[i];h=d[j-1]
            coeff=1/l**3
            if alpha>0: coeff=min(coeff,2/(5*l*alpha**2))
            costs[i,j]=(C[i:j,:].rank(),(h-l)**2*c2*coeff/4)
    return costs


def select(data):
    if set(data)!={'rates','B','A','alpha','tolerance'}: raise ValueError('rates,B,A,alpha,tolerance required')
    d=[rat(x) for x in data['rates']];B=mat(data['B']);A=mat(data['A']);a=rat(data['alpha']);tol=rat(data['tolerance']);n=len(d);p=B.cols
    if not 1<=n<=32 or not 1<=p<=6 or B.rows!=n or A.shape!=(p,p): raise ValueError('scope: n<=32, p<=6, matching dimensions')
    if any(x<=0 for x in d) or a<0 or tol<0 or A!=A.T:raise ValueError('positive rates, symmetric A, nonnegative alpha/tolerance required')
    if not psd(A-B.T*s.diag(*[1/x for x in d])*B-a*s.eye(p)):raise ValueError('Schur margin unsupported')
    order=sorted(range(n),key=lambda i:(d[i],i));ds=[d[i] for i in order];bs=B[order,:];costs=interval_costs(ds,bs,a)
    dp=[{} for _ in range(n+1)]; dp[0][0]=(s.S.Zero,[])
    for j in range(1,n+1):
        for i in range(j):
            r,c=costs[i,j]
            for old,(cost,spans) in dp[i].items():
                k=old+r; v=cost+c
                if k not in dp[j] or v<dp[j][k][0]:dp[j][k]=(v,spans+[(i,j)])
    feasible=[r for r,(v,_) in dp[n].items() if v<=tol]
    if not feasible:raise ArithmeticError('singleton partition should have zero width bound')
    best=min(feasible); bound,spans=dp[n][best];g=[None]*n
    for group,(i,j) in enumerate(spans):
        for k in order[i:j]:g[k]=group
    d2={k:v for k,v in data.items() if k!='tolerance'};d2['groups']=g;cert=certify(d2)
    if cert['memory_dimension']!=best or cert['output_L2_gain_error_bound']>bound:raise ArithmeticError('partition witness disagreement')
    return {'status':'OPTIMAL_FOR_DECLARED_CONTIGUOUS_WIDTH_CERTIFICATE','memory_dimension':best,'width_certificate':bound,'groups':g,'sorted_indices':order,'spans':spans,'frontier':{str(r):cost for r,(cost,_) in sorted(dp[n].items())},'tolerance':tol,'refined_certificate':cert}

if __name__=='__main__':
    try:
        if len(sys.argv)!=2:raise ValueError('usage: partition.py input.json')
        with open(sys.argv[1]) as f:data=json.load(f)
        print(json.dumps(select(data),default=str,indent=2))
    except (ValueError,TypeError,KeyError) as e:
        print(json.dumps({'status':'INVALID_INPUT','reason':str(e)}),file=sys.stderr);sys.exit(2)
