#!/usr/bin/env python3
"""Exact certificates for small rational discrete-time linear dynamics."""
import itertools, json, sys
from fractions import Fraction
from pathlib import Path
import re
import sympy as s


def q(x):
    if isinstance(x, bool) or not isinstance(x, (int, str)) or not re.fullmatch(r"-?[0-9]{1,18}(?:/[0-9]{1,18}|\.[0-9]{1,18})?", str(x)):
        raise ValueError('use integer or rational string')
    f = Fraction(x)
    return s.Rational(f.numerator, f.denominator)


def mat(x, n=None):
    if not isinstance(x, list) or not 1 <= len(x) <= 5 or any(not isinstance(r, list) or len(r) != len(x) for r in x) or (n is not None and len(x) != n):
        raise ValueError('square matrix with common dimension 1..5 required')
    return s.Matrix([[q(v) for v in r] for r in x])


def vec(x,n):
    if not isinstance(x,list) or len(x)!=n: raise ValueError('vector size mismatch')
    return s.Matrix([q(v) for v in x])


def dump(x):
    if isinstance(x,s.MatrixBase): return [[str(v) for v in r] for r in x.tolist()]
    if isinstance(x,s.Rational): return str(x)
    raise TypeError(type(x))


def pd(A):
    return A == A.T and all(A[:k,:k].det()>0 for k in range(1,A.rows+1))


def psd(A):
    return A == A.T and all(A.extract(I,I).det()>=0 for k in range(1,A.rows+1) for I in itertools.combinations(range(A.rows),k))


def lyap(A):
    # Unique solution of P-A^T P A = I when the linear operator is invertible.
    n=A.rows; basis=[]
    for i in range(n):
        for j in range(n):
            E=s.zeros(n);E[i,j]=1
            basis.append(s.Matrix(list(E-A.T*E*A)))
    L=s.Matrix.hstack(*basis)
    if L.det()==0: return None
    p=L.inv()*s.Matrix(list(s.eye(n)))
    P=s.Matrix(n,n,list(p))
    return P if pd(P) and P-A.T*P*A==s.eye(n) else None


def common(d, As):
    n=As[0].rows
    if 'P' in d:
        Ps=[mat(d['P'],n)]
        if not pd(Ps[0]): raise ValueError('P must be symmetric positive definite')
    else:
        sols=[lyap(A) for A in As]; valid=[P for P in sols if P is not None]
        Ps=[s.eye(n)]+valid
        if valid: Ps.append(sum(valid,s.zeros(n)))
    for P in Ps:
        if all(pd(P-A.T*P*A) for A in As):
            # If Q=P-A^TPA positive definite, choose an exact rational contraction.
            if 'gamma_squared' in d:
                gammas=[q(d['gamma_squared'])]
            else: gammas=[1-s.Rational(1,2**k) for k in range(1,65)]
            for g in gammas:
                if 0<=g<1 and all(psd(g*P-A.T*P*A) for A in As):
                    return {'status':'CERTIFIED_ARBITRARY_SWITCHING','P':P,'gamma_squared':g,'inequality_residuals':[g*P-A.T*P*A for A in As], 'scope':'same P; zero disturbance; all words over supplied modes'}
    return {'status':'NO_CERTIFICATE_FOUND','tested_candidates':len(Ps),'scope':'not an instability result or proof that no common Lyapunov function exists'}


def product(As, word):
    if not isinstance(word,list) or not 1<=len(word)<=64 or any(type(i)!=int or not 0<=i<len(As) for i in word): raise ValueError('word must use mode indices; length 1..64')
    P=s.eye(As[0].rows)
    for i in word:P=As[i]*P
    return P


def schur2(P):
    if P.rows==1:
        v=abs(P[0,0]); return 'STRICTLY_STABLE' if v<1 else 'SPECTRAL_RADIUS_GT_ONE' if v>1 else 'UNIT_CIRCLE_BOUNDARY'
    if P.rows!=2: raise ValueError('exact periodic classification supports dimension 1 or 2')
    t=P.trace();d=P.det();j=[1-t+d,1+t+d,1-d]
    return 'STRICTLY_STABLE' if all(v>0 for v in j) else 'SPECTRAL_RADIUS_GT_ONE' if any(v<0 for v in j) else 'UNIT_CIRCLE_BOUNDARY'


def periodic(d,As):
    if 'word' in d:
        w=d['word'];P=product(As,w)
        return {'status':schur2(P),'word':w,'cycle_product':P,'individual':[schur2(A) for A in As],'trace':P.trace(),'determinant':P.det(),'scope':'fixed repeated word; boundary does not establish bounded powers'}
    H=d.get('max_length',4)
    if type(H)!=int or not 1<=H<=8 or sum(len(As)**k for k in range(1,H+1))>20000: raise ValueError('word search cap exceeded')
    target=d.get('target','STRICTLY_STABLE')
    if target not in ('STRICTLY_STABLE','SPECTRAL_RADIUS_GT_ONE'):raise ValueError('invalid target')
    allowed=d.get('require_all_modes',False)
    if type(allowed)!=bool:raise ValueError('require_all_modes must be boolean')
    count=0
    for k in range(1,H+1):
        for w in itertools.product(range(len(As)),repeat=k):
            if allowed and len(set(w))!=len(As):continue
            count+=1; P=product(As,list(w))
            if schur2(P)==target:return {'status':'WORD_FOUND','classification':target,'word':list(w),'cycle_product':P,'checked_words':count,'scope':'shortest by length among admitted finite menu; not arbitrary switching'}
    return {'status':'NO_WORD_IN_BOUNDED_SEARCH','checked_words':count,'max_length':H}


def box(raw,n):
    if not isinstance(raw,list) or len(raw)!=n:raise ValueError('box dimension mismatch')
    lo=[];hi=[]
    for p in raw:
        if not isinstance(p,list) or len(p)!=2:raise ValueError('interval pair required')
        a,b=map(q,p)
        if a>b:raise ValueError('reversed interval')
        lo.append(a);hi.append(b)
    return s.Matrix([(a+b)/2 for a,b in zip(lo,hi)]),s.diag(*[(b-a)/2 for a,b in zip(lo,hi)])


def reach(d,As):
    # Zonotope exact for one fixed word and independent per-time disturbance boxes.
    n=As[0].rows; word=d['word'];product(As,word)
    c,G=box(d['initial_box'],n); c0=c;G0=G
    raw=d['disturbance_boxes']
    if not isinstance(raw,list) or len(raw)!=len(word):raise ValueError('one independent disturbance box per step required')
    Bs=[box(b,n) for b in raw]
    for i,(b,D) in zip(word,Bs):
        A=As[i];c=A*c+b;G=(A*G).row_join(D)
    v=vec(d['direction'],n); weights=list(v.T*G); signs=s.Matrix([1 if x>=0 else -1 for x in weights]);rad=sum(abs(x) for x in weights);mid=(v.T*c)[0]
    initial=c0+G0*signs[:n,:];state=initial;dist=[]
    for j,(i,(b,D)) in enumerate(zip(word,Bs)):
        w=b+D*signs[(j+1)*n:(j+2)*n,:];dist.append(w);state=As[i]*state+w
    assert state==c+G*signs and (v.T*state)[0]==mid+rad
    return {'status':'EXACT_SUPPORT','min':mid-rad,'max':mid+rad,'center':c,'generators':G,'maximizer_initial':initial,'maximizer_disturbances':dist,'maximizer_final':state,'scope':'fixed word; independent full boxes at each step; no state constraints'}


def solve(d):
    if not isinstance(d,dict):raise ValueError('object required')
    mode=d.get('mode')
    if mode=='common':allowed={'P','gamma_squared'}
    elif mode=='periodic':allowed={'word'} if 'word' in d else {'max_length','target','require_all_modes'}
    elif mode=='reach':allowed={'word','initial_box','disturbance_boxes','direction'}
    else:raise ValueError('unknown mode')
    extra=set(d)-allowed-{'mode','matrices'}
    if extra:raise ValueError('unsupported model fields: '+', '.join(sorted(extra)))
    raw=d['matrices'];
    if not isinstance(raw,list) or not 1<=len(raw)<=8:raise ValueError('1..8 matrices required')
    As=[mat(raw[0])]+[mat(A,len(raw[0])) for A in raw[1:]]
    mode=d['mode']
    if mode=='common':return common(d,As)
    if mode=='periodic':return periodic(d,As)
    if mode=='reach':return reach(d,As)
    raise ValueError('unknown mode')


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
    except (ValueError,TypeError,KeyError,IndexError,ZeroDivisionError,OSError,UnicodeError,RecursionError,OverflowError) as e:
        print(json.dumps({'status':'INVALID_INPUT','reason':str(e)}));sys.exit(2)
