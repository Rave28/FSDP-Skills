#!/usr/bin/env python3
"""Small exact rational-complex quantum channel and measurement certificates."""
import itertools,json,sys,math
from fractions import Fraction
from pathlib import Path
import re
import sympy as s


def rational(v):
    if isinstance(v,bool) or not isinstance(v,(int,str)) or not re.fullmatch(r"-?[0-9]{1,18}(?:/[0-9]{1,18}|\.[0-9]{1,18})?",str(v)):raise ValueError('use integer or rational string')
    x=Fraction(v);return s.Rational(x.numerator,x.denominator)


def z(v):
    if isinstance(v,list):
        if len(v)!=2:raise ValueError('complex entry must be [real,imag]')
        return rational(v[0])+s.I*rational(v[1])
    return rational(v)


def matrix(raw,rows=None,cols=None):
    if not isinstance(raw,list) or not 1<=len(raw)<=8 or not isinstance(raw[0],list) or not 1<=len(raw[0])<=8 or any(not isinstance(r,list) or len(r)!=len(raw[0]) for r in raw):raise ValueError('matrix dimension 1..8 required')
    if rows is not None and len(raw)!=rows or cols is not None and len(raw[0])!=cols:raise ValueError('matrix shape mismatch')
    return s.Matrix([[z(v) for v in r] for r in raw])


def simp(A):return A.applyfunc(s.simplify)


def bad_minor(A):
    for k in range(1,A.rows+1):
        for I in itertools.combinations(range(A.rows),k):
            d=s.simplify(A.extract(I,I).det())
            if d<0:return {'indices':list(I),'determinant':d}
    return None


def density(A):
    if A.rows!=A.cols or A!=A.H or s.simplify(A.trace())!=1 or bad_minor(A) is not None:raise ValueError('invalid density operator')
    return A


def dimensions(d):
    a,b=d['input_dim'],d['output_dim']
    if type(a)!=int or type(b)!=int or min(a,b)<1 or a*b>8:raise ValueError('positive dimensions with product <= 8 required')
    return a,b


def partial_output(J,a,b):return s.Matrix(a,a,lambda i,j:s.simplify(sum(J[i*b+k,j*b+k] for k in range(b))))


def choi(Ks,a,b):
    J=s.zeros(a*b)
    for K in Ks:
        v=s.Matrix([K[j,i] for i in range(a) for j in range(b)])
        J+=v*v.H
    return simp(J)


def channel(d):
    a,b=dimensions(d)
    if ('choi' in d)==('kraus' in d):raise ValueError('supply exactly one of choi or kraus')
    if 'kraus' in d:
        raw=d['kraus']
        if not isinstance(raw,list) or not 1<=len(raw)<=32:raise ValueError('1..32 Kraus operators required')
        Ks=[matrix(K,b,a) for K in raw];J=choi(Ks,a,b)
        # Independent trace-preserving check in the Kraus representation.
        assert partial_output(J,a,b)==simp(sum((K.H*K for K in Ks),s.zeros(a)).T)
    else:J=matrix(d['choi'],a*b,a*b)
    if J!=J.H:return {'status':'NOT_CPTP','reason':'non-Hermitian Choi matrix'}
    T=partial_output(J,a,b);m=bad_minor(J);cp=m is None;tp=T==s.eye(a)
    return {'status':'CPTP' if cp and tp else 'NOT_CPTP','complete_positive':cp,'trace_preserving':tp,'negative_principal_minor':m,'output_partial_trace':T,'choi_unnormalized':J,'convention':'input tensor output, J=sum_ij |i><j| tensor Phi(|i><j|)'}


def transpose_mix(d):
    dim=d['dimension'];p=rational(d['p'])
    if type(dim)!=int or not 2<=dim<=32 or not 0<=p<=1:raise ValueError('dimension 2..32 and p in [0,1] required')
    a=(1-p)/dim+p;b=(1-p)/dim-p;cp=b>=0
    out={'status':'CPTP' if cp else 'POSITIVE_NOT_COMPLETELY_POSITIVE','symmetric_eigenvalue':a,'antisymmetric_eigenvalue':b,'symmetric_multiplicity':dim*(dim+1)//2,'antisymmetric_multiplicity':dim*(dim-1)//2,'maximum_p':s.Rational(1,dim+1),'choi_normalization':'unnormalized','trace_preserving':True}
    if not cp:out['negative_witness']='(|0,1>-|1,0>)/sqrt(2)'
    else:out['construction']={'threshold_transpose_channel_weight':p*(dim+1),'depolarizing_channel_weight':1-p*(dim+1),'threshold_kraus':'sqrt(2/(d+1)) Eii; (Eij+Eji)/sqrt(d+1) for i<j'}
    return out


def partial_transpose(A,a,b):return s.Matrix(a*b,a*b,lambda r,c:A[(r//b)*b+c%b,(c//b)*b+r%b])


def ppt(d):
    a,b=dimensions(d);A=density(matrix(d['rho'],a*b,a*b));P=partial_transpose(A,a,b);minor=bad_minor(P)
    return {'status':'ENTANGLED_NPT' if minor else 'PPT_ONLY','partial_transpose':P,'negative_principal_minor':minor,'scope':'NPT implies entangled; PPT alone not a general separability certificate'}


def discriminate(d):
    A=density(matrix(d['rho0'],2,2));B=density(matrix(d['rho1'],2,2));p=rational(d['prior0'])
    if not 0<=p<=1:raise ValueError('prior outside [0,1]')
    D=simp(p*A-(1-p)*B);t=s.simplify(D.trace());det=s.simplify(D.det());disc=s.simplify(t*t-4*det)
    lplus=s.simplify((t+s.sqrt(disc))/2);lminus=s.simplify((t-s.sqrt(disc))/2)
    if lminus>=0:E=s.eye(2)
    elif lplus<=0:E=s.zeros(2)
    else:E=simp((D-lminus*s.eye(2))/(lplus-lminus))
    F=simp(s.eye(2)-E);success=s.simplify(p*(E*A).trace()+(1-p)*(F*B).trace());expected=s.simplify((1+abs(lplus)+abs(lminus))/2)
    if s.simplify(success-expected)!=0:raise ArithmeticError('symbolic certificate mismatch')
    return {'status':'HELSTROM_OPTIMAL','success':success,'effect_guess0':E,'effect_guess1':F,'difference_eigenvalues':[lplus,lminus],'scope':'two known qubit density operators, one copy, given priors, minimum average error'}


def solve(d):
    if not isinstance(d,dict):raise ValueError('object required')
    return {'channel':channel,'transpose_mix':transpose_mix,'ppt':ppt,'discriminate':discriminate}[d['mode']](d)


def dump(v):
    if isinstance(v,s.MatrixBase):return [[str(x) for x in row] for row in v.tolist()]
    if isinstance(v,s.Basic):return str(v)
    raise TypeError(type(v))

def unique(pairs):
    d={}
    for k,v in pairs:
        if k in d:raise ValueError('duplicate JSON key: '+k)
        d[k]=v
    return d

if __name__=='__main__':
    try:
        if len(sys.argv)>2:raise ValueError('one JSON path or stdin expected')
        if len(sys.argv)==2:
            with Path(sys.argv[1]).open('rb') as fh:raw=fh.read(1000001)
        else:raw=sys.stdin.buffer.read(1000001)
        if len(raw)>1000000:raise ValueError('input too large')
        print(json.dumps(solve(json.loads(raw,object_pairs_hook=unique)),default=dump,indent=2))
    except (ValueError,KeyError,IndexError,TypeError,ZeroDivisionError,OSError,UnicodeError,RecursionError,OverflowError) as e:
        print(json.dumps({'status':'INVALID_INPUT','reason':str(e)}));sys.exit(2)
