#!/usr/bin/env python3
"""Exact structural analysis for declared, harmless reaction network models.
Requires SymPy. No kinetic fitting, numerical tolerances, or physical execution.
"""
import sys, json, itertools, re
from pathlib import Path
import sympy as s

def rational(v):
    if isinstance(v,bool) or not isinstance(v,(str,int)) or len(str(v))>100 or not re.fullmatch(r'[+-]?\d+(?:/[1-9]\d*|\.\d+)?',str(v)):
        raise ValueError('Use exact integers, decimal strings, or rational strings with positive denominators')
    return s.Rational(v)

def matrix(x, rows=None, cols=None):
    if not isinstance(x,list) or not x or len(x)>256 or any(not isinstance(r,list) or not r for r in x):
        raise ValueError('Expected a nonempty bounded rectangular matrix')
    n=len(x[0]); m=len(x)
    if n>160 or any(len(r)!=n for r in x) or (rows is not None and m!=rows) or (cols is not None and n!=cols):
        raise ValueError('Invalid matrix dimensions')
    return s.Matrix([[rational(v) for v in row] for row in x])

def vector(x,n):
    if not isinstance(x,list) or len(x)!=n: raise ValueError('Invalid vector length')
    return s.Matrix([rational(v) for v in x])

def ser(M):
    return [[str(M[i,j]) for j in range(M.cols)] for i in range(M.rows)]

def vec(M):return [str(v) for v in M]

def graph(d):
    n=d.get('n'); E=d.get('edges')
    if type(n)!=int or not 2<=n<=16 or not isinstance(E,list) or not 1<=len(E)<=60:raise ValueError('Graph size out of scope')
    es=[]
    for e in E:
        if not isinstance(e,list) or len(e)!=2 or any(type(i)!=int or not 0<=i<n for i in e) or e[0]==e[1]:raise ValueError('Invalid edge')
        es.append(tuple(sorted(e)))
    if len(set(es))!=len(es):raise ValueError('Duplicate edges')
    es=sorted(es); arcs=[a for i,j in es for a in ((i,j),(j,i))]; B=s.zeros(n,len(arcs))
    for k,(i,j) in enumerate(arcs):B[i,k]=-1;B[j,k]=1
    return n,es,arcs,B

def labels(x,n,max_count=20):
    if not isinstance(x,list) or len(x)>max_count:raise ValueError('Invalid label list')
    out=[vector(v,n) for v in x]
    if any(a<0 or a>1 for v in out for a in v):raise ValueError('Label fractions outside [0,1]')
    return out

def tracer_matrix(B,arcs,lab):
    return B.col_join(s.Matrix.vstack(*[B*s.diag(*[a[i] for i,j in arcs]) for a in lab])) if lab else B

def power_labels(n,edges):
    degree=max(sum(i in e for e in edges) for i in range(n))
    tags=[s.Rational(i,n-1) for i in range(n)]
    return [s.Matrix([t**k for t in tags]) for k in range(1,degree+1)]

def rival(M,v,h):
    # Both endpoints nonnegative, one differs from v. A strictly positive
    # witness always admits a two-sided null direction, boundary may not.
    for q in (h,-h):
        if any(v[i]==0 and q[i]<0 for i in range(v.rows)):continue
        bounds=[v[i]/(-q[i]) for i in range(v.rows) if q[i]<0]
        e=min([s.Integer(1)]+bounds)/2
        w=v+e*q
        assert w!=v and all(a>=0 for a in w) and M*w==M*v
        return {'reference':vec(v),'alternative':vec(w),'shared_observations':vec(M*v),'verified':True}
    return None

def linear_result(S,M,d):
    N=M.nullspace(); K=S.T.nullspace(); cols=M.cols
    out={'rank':cols-len(N),'nullity':len(N),'conservation_dimension':len(K),'conservation_basis':[vec(v) for v in K],'kernel_basis':[vec(v) for v in N]}
    b=None; witness=None
    if 'reference_flux' in d:
        witness=vector(d['reference_flux'],cols)
        if any(v<0 for v in witness):raise ValueError('Reference flux must be nonnegative')
    if 'observations' in d:
        b=matrix(d['observations'],M.rows,1)
        if witness is not None and M*witness!=b:raise ValueError('Reference flux disagrees with observations')
        if M.row_join(b).rank()>out['rank']:
            out['observation_status']='INCONSISTENT_LINEAR_EQUALITIES';return out
        sol,pars=M.gauss_jordan_solve(b); sol=sol.subs({p:0 for p in pars});out['particular_affine_solution']=vec(sol)
        out['observation_status']='AFFINE_COMPATIBLE_NONNEGATIVITY_NOT_DECIDED'
        if not N:
            out['observation_status']='UNIQUE_NONNEGATIVE_SOLUTION' if all(v>=0 for v in sol) else 'NO_NONNEGATIVE_SOLUTION'
        elif witness is not None:out['observation_status']='NONNEGATIVE_WITNESS_SUPPLIED'
    elif witness is not None:b=M*witness;out['observation_status']='NONNEGATIVE_WITNESS_SUPPLIED'
    c=None
    if 'target' in d:
        c=vector(d['target'],cols); changed=[h for h in N if c.dot(h)!=0]
        if changed:
            out['target']={'status':'LINEAR_AMBIGUITY','kernel_direction':vec(changed[0])}
        else:
            weights,p=M.T.gauss_jordan_solve(c);weights=weights.subs({t:0 for t in p});assert M.T*weights==c
            out['target']={'status':'LINEARLY_IDENTIFIED','measurement_weights':vec(weights)}
            if b is not None and out.get('observation_status')!='NO_NONNEGATIVE_SOLUTION':out['target']['value']=str(weights.dot(b))
    if witness is not None:
        for h in N:
            if c is not None and c.dot(h)==0:continue
            w=rival(M,witness,h)
            if w is not None:out['nonnegative_rival']=w;break
    return out

def dynamic(d):
    L=matrix(d.get('L'));n=L.rows
    if not 2<=n<=12 or L.cols!=n or L!=L.T or L*s.ones(n,1)!=s.zeros(n,1) or any(L[i,j]>0 for i in range(n) for j in range(n) if i!=j):raise ValueError('Require symmetric graph Laplacian with nonpositive off-diagonal and zero row sums')
    E=[(i,j) for i in range(n) for j in range(i+1,n) if L[i,j]<0]
    if not E:raise ValueError('Empty graph outside scope')
    labs=labels(d.get('initial_labels'),n)
    if not labs:raise ValueError('At least one initial label vector required')
    cols=[s.ones(n,1)]
    for a in labs:
        for k in range(n):cols.append(a);a=L*a
    W=s.Matrix.hstack(*s.Matrix.hstack(*cols).columnspace());assert L*W==W*W.gauss_jordan_solve(L*W)[0]
    H=[]
    for i,j in E:
        b=s.zeros(n,1);b[i]=1;b[j]=-1;H.append(b*b.T)
    A=s.Matrix.hstack(*[s.Matrix(list(h*W)) for h in H]);N=A.nullspace()
    out={'span_rank':W.cols,'edge_count':len(E),'edge_nullity':len(N),'status':'FULL_SPAN_IDENTIFIED' if W.cols==n else ('EDGE_WEIGHTS_IDENTIFIED_ON_FIXED_SUPPORT' if not N else 'EXACT_RIVAL')}
    if N:
        h=N[0];delta=sum((a*b for a,b in zip(h,H)),s.zeros(n));w=s.Matrix([-L[i,j] for i,j in E]);eps=min([s.Integer(1)]+[w[i]/abs(h[i]) for i in range(len(E)) if h[i]!=0])/2;L2=L+eps*delta
        assert L2!=L and (L2-L)*W==s.zeros(n,W.cols) and all(L2[i,j]<0 for i,j in E)
        out['rival']={'alternative_L':ser(L2),'edge_direction':vec(h),'epsilon':str(eps),'verified':True}
    return out

def analyze(d):
    if not isinstance(d,dict):raise ValueError('Expected JSON object')
    mode=d.get('mode')
    if mode=='stoichiometry':
        S=matrix(d.get('S'));M=S
        if 'measurements' in d:M=S.col_join(matrix(d['measurements'],cols=S.cols))
        return linear_result(S,M,d)
    if mode in ('tracer','design'):
        n,E,arcs,B=graph(d);out={'arcs':[list(a) for a in arcs]}
        if mode=='tracer':
            lab=labels(d.get('labels'),n);M=tracer_matrix(B,arcs,lab);out.update(linear_result(B,M,d));out['power_label_design']=[vec(a) for a in power_labels(n,E)];return out
        menu=labels(d.get('menu'),n,12)
        if n>10 or len(E)>20:raise ValueError('Exact menu search limited to n<=10, m<=20')
        c=vector(d['target'],len(arcs)) if 'target' in d else None
        for k in range(len(menu)+1):
            for I in itertools.combinations(range(len(menu)),k):
                M=tracer_matrix(B,arcs,[menu[i] for i in I]);r=M.rank()
                if (r==M.cols if c is None else M.col_join(c.T).rank()==r):
                    out.update({'status':'FULL_RANK_DESIGN' if c is None else 'TARGET_ROWSPAN_DESIGN','minimum_experiments':k,'menu_indices':list(I),'rank':r});return out
        out.update({'status':'NO_DESIGN_IN_DECLARED_MENU','rank':tracer_matrix(B,arcs,menu).rank()});return out
    if mode=='dynamic':return dynamic(d)
    raise ValueError('Unknown mode')

def main():
    try:
        if len(sys.argv)!=2:raise ValueError('Usage: reaction.py input.json')
        def reject_duplicates(pairs):
            d={}
            for k,v in pairs:
                if k in d:raise ValueError('Duplicate JSON key')
                d[k]=v
            return d
        x=json.loads(Path(sys.argv[1]).read_text(),object_pairs_hook=reject_duplicates)
        print(json.dumps(analyze(x),indent=2));return 0
    except (ValueError,TypeError,OSError) as e:print(json.dumps({'status':'INVALID_INPUT','reason':str(e)}),file=sys.stderr);return 2
if __name__=='__main__':sys.exit(main())
