"""Finite real rational diagonal target certificates; no infinite convergence claim."""
from fractions import Fraction as F

def finite_certificate(s,g):
    s=list(map(F,s)); g=list(map(F,g))
    if len(s)!=len(g) or not s: raise ValueError('nonempty equal-length real rational vectors required')
    for i,(si,gi) in enumerate(zip(s,g)):
        if not si and gi:
            return {'status':'NONIDENTIFIABLE','invisible_index':i,'witness':[F(int(j==i)) for j in range(len(s))]}
    h=[gi/si if si else F(0) for si,gi in zip(s,g)]
    x=[hi/si if si else F(0) for si,hi in zip(s,h)]
    return {'status':'FINITE_STABLE','norm_squared':sum((v*v for v in h),F(0)),'representer':h,'witness':x}

if __name__=='__main__':
    for N in (4,16,64):
        s=[F(1,n) for n in range(1,N+1)]
        print('N=',N,'g_n=1/n C_N^2=',finite_certificate(s,s)['norm_squared'],'g_n=1/n^2 C_N^2=',float(finite_certificate(s,[v*v for v in s])['norm_squared']))
