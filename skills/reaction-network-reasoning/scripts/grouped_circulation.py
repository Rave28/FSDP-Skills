"""Exact structural circulation observability for partitioned label preparations.
Requires SymPy. No real tracer preparation, calibration or compatibility solver.
"""
import json
import re
import sys
from itertools import combinations
from collections import defaultdict
import sympy as sp


def graph_input(data, search=False):
    base={'n','edges','known_symmetric_totals'}
    allowed=base if search else base|{'colors','target'}
    required=base if search else base|{'colors'}
    if not isinstance(data,dict) or not required<=set(data)<=allowed:
        raise ValueError('missing or unexpected fields')
    n=data['n']; edges=data['edges']; known=data['known_symmetric_totals']
    if type(n) is not int or not 1<=n<=(7 if search else 64) or type(known) is not bool:
        raise ValueError('n must be 1..7 for search or 1..64 for analysis; known_symmetric_totals boolean')
    if not isinstance(edges,list) or len(edges)>128:
        raise ValueError('edges must be a list of at most 128 pairs')
    E=[]
    for e in edges:
        if not isinstance(e,list) or len(e)!=2 or any(type(v) is not int or not 0<=v<n for v in e) or e[0]==e[1]:
            raise ValueError('invalid edge')
        E.append(tuple(sorted(e)))
    if len(set(E))!=len(E):raise ValueError('duplicate undirected edge')
    if len(components(n,E,list(range(len(E))),include_isolated=True))!=1:
        raise ValueError('connected graph required')
    if search:return n,E,known
    c=data['colors']
    if not isinstance(c,list) or len(c)!=n or any(type(v) is not int or not 0<=v<n for v in c) or set(c)!=set(range(max(c)+1)):
        raise ValueError('colors must cover contiguous integers from zero')
    return n,E,known,c


def components(n,E,indices,include_isolated=False):
    """Return (vertices,edge indices) for components of a selected edge set."""
    parent=list(range(n))
    def root(i):
        while parent[i]!=i:
            parent[i]=parent[parent[i]]; i=parent[i]
        return i
    active=set(range(n)) if include_isolated else set()
    for e in indices:
        i,j=E[e]; active.update((i,j)); parent[root(i)]=root(j)
    V=defaultdict(list); I=defaultdict(list)
    for i in sorted(active):V[root(i)].append(i)
    for e in indices:I[root(E[e][0])].append(e)
    return [(v,I[k]) for k,v in V.items()]


def incidence(n,E):
    B=sp.zeros(n,len(E))
    for k,(i,j) in enumerate(E):B[i,k]=-1;B[j,k]=1
    return B


def matrices(n,E,known,c):
    """Reduced observation rows and explicit descriptors mapping to label slopes."""
    B=incidence(n,E); rows=[]; desc=[]; blocks=defaultdict(list)
    for e,(i,j) in enumerate(E):blocks[tuple(sorted((c[i],c[j])))].append(e)
    for (a,b),indices in sorted(blocks.items()):
        if a==b:continue
        for vertices,I in components(n,E,indices):
            if known:
                for v in vertices:
                    row=[int(B[v,k]) if k in I else 0 for k in range(len(E))]
                    incident=[k for k in I if v in E[k]]
                    other=b if c[v]==a else a
                    rows.append(row);desc.append({'kind':'local_current_balance','color':other,'node':v,'symmetric_edges':incident,
                       'slope_terms':[[other,v,2]],'symmetric_terms':[[k,-1] for k in incident]})
            else:
                row=[0]*len(E)
                for k in I:
                    i,j=E[k];row[k]=1 if c[i]==a else -1
                terms=[[a,v,1] if c[v]==b else [b,v,-1] for v in vertices]
                rows.append(row);desc.append({'kind':'component_current','colors':[a,b],'vertices':vertices,'slope_terms':terms})
    R=sp.Matrix(rows) if rows else sp.zeros(0,len(E))
    return B,R,desc


def rank(A):
    return len(A.rref()[1])


def perturbation(n,E,known,c,k):
    """Lift a hidden skew current to signed forward/backward flux perturbations."""
    if known:return [(k[e]/2,-k[e]/2) for e in range(len(E))]
    pairs=[(k[e]/2,-k[e]/2) for e in range(len(E))]
    blocks=defaultdict(list)
    for e,(i,j) in enumerate(E):
        if c[i]!=c[j]:blocks[tuple(sorted((c[i],c[j])))].append(e)
    for (a,b),indices in blocks.items():
        for V,I in components(n,E,indices):
            # Orient edges from the lower color to the higher color. Solve for
            # forward perturbation f with sum f=0 at high-color receivers and
            # sum f=sum k at low-color receivers, so backward=f-k.
            A=sp.zeros(len(V),len(I)); rhs=sp.zeros(len(V),1); loc={v:r for r,v in enumerate(V)}
            signs=[]
            for col,e in enumerate(I):
                i,j=E[e];s=1 if c[i]==a else -1;signs.append(s)
                lo,hi=(i,j) if s==1 else (j,i)
                A[loc[lo],col]=A[loc[hi],col]=1
                rhs[loc[lo]]+=s*k[e]
            sol,pars=A.gauss_jordan_solve(rhs);sol=sol.subs({p:0 for p in pars})
            for col,e in enumerate(I):
                f=sol[col];rev=f-signs[col]*k[e]
                pairs[e]=(f,rev) if signs[col]==1 else (rev,f)
    return pairs


def rational(v):
    if type(v) is not int and (not isinstance(v,str) or len(v)>80 or not re.fullmatch(r'-?\d+(?:/\d+|\.\d+)?',v)):
        raise ValueError('target coefficients must be bounded rational strings or integers')
    try:return sp.Rational(v)
    except (ValueError,TypeError,ZeroDivisionError) as exc:raise ValueError('invalid target coefficient') from exc


def analyze(data):
    n,E,known,c=graph_input(data);B,R,desc=matrices(n,E,known,c)
    A=B.col_join(R);null=A.nullspace();d=len(E)-n+1
    result={'status':'STRUCTURAL_RESULT','edge_order':[list(e) for e in E],'preparations':max(c),
        'cycle_dimension':d,'hidden_dimension':len(null),'identified_current_dimensions':d-len(null),
        'all_currents_identified':not null,'observations':desc,
        'scope':'exact grouped slopes, connected bidirected support, stationary positive interior; last group inferred by conservation'}
    witness=null[0] if null else None
    if 'target' in data:
        t=data['target']
        if not isinstance(t,list) or len(t)!=len(E):raise ValueError('target length must equal number of edges')
        target=sp.Matrix(len(E),1,[rational(x) for x in t]);bad=[v for v in null if (target.T*v)[0]!=0]
        result['target_identified']=not bad
        if bad:witness=bad[0];result['witness_target_change']=str((target.T*witness)[0])
        else:
            w,pars=A.T.gauss_jordan_solve(target);w=w.subs({p:0 for p in pars})
            result['decoder']={'conservation_weights':[str(x) for x in w[:n]],'observation_weights':[str(x) for x in w[n:]],
                'note':'exact linear decoder; not optimized for noise amplification'}
    if witness is not None:
        result['witness_current']=[str(v) for v in witness]
        result['witness_flux_change']=[[str(a),str(b)] for a,b in perturbation(n,E,known,c,witness)]
        result['witness_note']='signed perturbation, not nonnegative fluxes; add a sufficiently small multiple to an interior symmetric stationary base, respecting exit caps'
    return result


def partitions(n):
    def go(c):
        if len(c)==n:yield c;return
        for v in range(max(c)+2):yield from go(c+[v])
    yield from go([0])


def minimum_partition(data):
    n,E,known=graph_input(data,search=True)
    P=sorted(partitions(n),key=lambda c:max(c));count=0
    for c in P:
        B,R,_=matrices(n,E,known,c);count+=1
        if rank(B.col_join(R))==len(E):
            return {'status':'MINIMUM_PARTITION','colors':c,'preparations':max(c),'partitions_checked':count,
                'scope':'all vertex partitions, exact full node slopes, one group inferred; not arbitrary overlapping patterns'}
    raise AssertionError('singleton partition must identify currents')


def unique(pairs):
    d={}
    for k,v in pairs:
        if k in d:raise ValueError('duplicate JSON key')
        d[k]=v
    return d


def main():
    try:
        if len(sys.argv)!=2:raise ValueError('usage: grouped_circulation.py input.json')
        with open(sys.argv[1],encoding='utf-8') as f:
            raw=f.read(65537)
        if len(raw)>65536:raise ValueError('input exceeds 65536 characters')
        data=json.loads(raw,object_pairs_hook=unique,parse_float=str)
        if not isinstance(data,dict):raise ValueError('object required')
        mode=data.pop('mode',None)
        if mode=='analyze':r=analyze(data)
        elif mode=='minimum_partition':r=minimum_partition(data)
        else:raise ValueError('invalid mode')
        print(json.dumps(r,indent=2));return 0
    except (ValueError,TypeError,OSError,OverflowError) as e:
        print(json.dumps({'status':'INVALID_INPUT','detail':str(e)}));return 2


if __name__=='__main__':sys.exit(main())
