#!/usr/bin/env python3
"""Exact rational grouped static-subspace certificates, diagonal positive D.
Requires sympy. No sampled-frequency claim; exact finite matrices and theorem.
"""
import json, sys, itertools
import sympy as s


def rat(x):
    if isinstance(x, bool) or not isinstance(x,(int,str)):
        raise ValueError('rational must be integer or rational string')
    try: y=s.Rational(x)
    except Exception as e: raise ValueError('invalid rational') from e
    return y


def mat(rows):
    if not isinstance(rows,list) or not rows or any(not isinstance(r,list) or not r for r in rows):
        raise ValueError('nonempty rectangular matrix required')
    if len({len(r) for r in rows})!=1: raise ValueError('ragged matrix')
    return s.Matrix([[rat(x) for x in r] for r in rows])


def psd(M):
    if M!=M.T: return False
    # Exact elimination with symmetric positive pivot, including semidefinite case.
    while M.rows:
        if any(M[i,i]<0 for i in range(M.rows)): return False
        p=next((i for i in range(M.rows) if M[i,i]>0),None)
        if p is None: return M==s.zeros(M.rows)
        order=[p]+[i for i in range(M.rows) if i!=p]
        M=M.extract(order,order)
        v=M[1:,0]; M=M[1:,1:]-v*v.T/M[0,0]
    return True


def certify(data):
    if set(data)!={'rates','B','A','groups','alpha'}: raise ValueError('exact keys rates,B,A,groups,alpha required')
    rates=[rat(x) for x in data['rates']]; n=len(rates)
    B=mat(data['B']); A=mat(data['A']); p=B.cols
    alpha=rat(data['alpha']); groups=data['groups']
    if not 1<=n<=128 or not 1<=p<=6 or B.rows!=n or A.shape!=(p,p): raise ValueError('dimension/scope')
    if any(x<=0 for x in rates) or alpha<0 or A!=A.T: raise ValueError('positive rates, symmetric A, nonnegative alpha required')
    if not isinstance(groups,list) or len(groups)!=n or any(type(g) is not int or g<0 for g in groups): raise ValueError('one nonnegative integer group per rate')
    C=s.diag(*[1/d for d in rates])*B
    H0=B.T*C; H1=C.T*C; S=A-H0
    if not psd(S-alpha*s.eye(p)): raise ValueError('declared Schur margin not supported')
    blocks=[]; total=0; eps=0; bound=0; output_m0=s.zeros(p); output_m1=s.zeros(p)
    for g in sorted(set(groups)):
        ids=[i for i,x in enumerate(groups) if x==g]; d=s.diag(*[rates[i] for i in ids]); b=B[ids,:]; c=C[ids,:]
        vcols=c.columnspace(); l=min(rates[i] for i in ids); h=max(rates[i] for i in ids)
        if not vcols:
            blocks.append({'group':g,'indices':ids,'rank':0,'bound':'0'}); continue
        V=s.Matrix.hstack(*vcols); G=V.T*V; R=V.T*d*V; F=V.T*b
        T=R.inv()*F
        if V*T!=c: raise ArithmeticError('static witness failed')
        m0=F.T*T; m1=T.T*G*T
        output_m0+=m0; output_m1+=m1
        # ||(I-QQ^T)D Q||_2^2 <= min(width^2/4, Frobenius^2).
        kf=s.trace(G.inv()*(V.T*d*d*V-R*G.inv()*R))
        if kf<0: raise ArithmeticError('negative exact residual squared')
        k2=min((h-l)**2/4,kf); c2=s.trace(c.T*c)
        hbound=2*k2*c2/(5*l) # 2/(3 sqrt(3)) < 2/5
        gb=k2*c2/l**3
        if alpha>0: gb=min(gb,hbound/alpha**2)
        eps+=hbound; bound+=gb; total+=V.cols
        blocks.append({'group':g,'indices':ids,'rank':V.cols,'basis':V.tolist(),'mass':G.tolist(),'D_reduced':R.tolist(),'B_reduced':F.tolist(),'lambda_min':l,'lambda_max':h,'kappa2_upper':k2,'C_frobenius2':c2,'H_error_upper':hbound,'bound':gb})
    if H0!=output_m0 or H1!=output_m1: raise ArithmeticError('moment identity failed')
    return {'status':'EXACT_RATIONAL_CONDITIONAL_CERTIFICATE','resolved_dimension':p,'hidden_dimension':n,'memory_dimension':total,'alpha':alpha,'H0':H0.tolist(),'H1':H1.tolist(),'Schur':S.tolist(),'zero_mode_dimension':p-S.rank(),'H_error_bound':eps,'output_L2_gain_error_bound':bound,'blocks':blocks,'scope':'symmetric reciprocal LTI; zero initial state for input-output bound; zero-mode conservation and static moments exact; no field or floating rounding certification'}


def main():
    try:
        if len(sys.argv)!=2: raise ValueError('usage: certify.py input.json')
        with open(sys.argv[1]) as f: data=json.load(f)
        print(json.dumps(certify(data),default=str,indent=2))
    except (ValueError,TypeError,KeyError,ZeroDivisionError) as e:
        print(json.dumps({'status':'INVALID_INPUT','reason':str(e)}),file=sys.stderr); sys.exit(2)
if __name__=='__main__': main()
