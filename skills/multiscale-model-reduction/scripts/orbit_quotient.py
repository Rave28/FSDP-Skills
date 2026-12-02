"""Exact orbit partition and controlled Markov lumpability witnesses."""
from fractions import Fraction as F
from orbit_io import cli, keys, arr, obj, integer, q

def solve(d):
    keys(d,['states','generators','actions','output']);n=integer(d['states'],1,32)
    gens=arr(d['generators']);out=[q(v) for v in arr(d['output'],n)]
    if len(gens)>16:raise ValueError('at most 16 generators')
    parent=list(range(n))
    def root(i):
        while parent[i]!=i:i=parent[i]
        return i
    for p in gens:
        arr(p,n)
        if any(type(x) is not int for x in p) or sorted(p)!=list(range(n)):raise ValueError('generator must be a permutation')
        for i,j in enumerate(p):parent[root(i)]=root(j)
    blocks=[]
    for r in sorted({root(i) for i in range(n)}):blocks.append([i for i in range(n) if root(i)==r])
    blocks.sort(); idx={i:k for k,b in enumerate(blocks) for i in b}
    a=obj(d['actions']);menu={}
    if not 1<=len(a)<=12:raise ValueError('1..12 action names')
    for name,act in a.items():
        keys(act,['P','reward']);P=arr(act['P'],n);R=[q(x) for x in arr(act['reward'],n)];rows=[]
        for row in P:
            if row is None:rows.append(None);continue
            v=[q(x) for x in arr(row,n)]
            if any(x<0 for x in v) or sum(v)!=1:raise ValueError('stochastic rows required')
            rows.append(v)
        menu[name]=(rows,R)
    equivariant=True
    for p in gens:
        for P,R in menu.values():
            for i in range(n):
                if (P[i] is None)!=(P[p[i]] is None):equivariant=False
                elif P[i] is not None and (R[i]!=R[p[i]] or any(P[i][j]!=P[p[i]][p[j]] for j in range(n))):equivariant=False
        if any(out[i]!=out[p[i]] for i in range(n)):equivariant=False
    base={'orbits':blocks,'state_to_orbit':[idx[i] for i in range(n)],'generator_equivariant':equivariant}
    for b in blocks:
        i=b[0]
        for j in b[1:]:
            if out[i]!=out[j]:return dict(base,status='QUOTIENT_REJECTED',witness={'states':[i,j],'reason':'output','values':[out[i],out[j]]})
            for name,(P,R) in menu.items():
                reason=None;v=None
                if (P[i] is None)!=(P[j] is None):reason='eligibility';v=[P[i] is not None,P[j] is not None]
                elif P[i] is not None:
                    if R[i]!=R[j]:reason='reward';v=[R[i],R[j]]
                    else:
                        for c in blocks:
                            x=sum(P[i][k] for k in c);y=sum(P[j][k] for k in c)
                            if x!=y:return dict(base,status='QUOTIENT_REJECTED',witness={'states':[i,j],'action':name,'reason':'block_transition','target_block':c,'values':[x,y]})
                if reason:return dict(base,status='QUOTIENT_REJECTED',witness={'states':[i,j],'action':name,'reason':reason,'values':v})
    reduced={}
    for name,(P,R) in menu.items():
        reduced[name]={'P':[None if P[b[0]] is None else [sum(P[b[0]][j] for j in c) for c in blocks] for b in blocks], 'reward':[R[b[0]] if P[b[0]] is not None else None for b in blocks]}
    return dict(base,status='EXACT_CONTROLLED_QUOTIENT',actions=reduced,output=[out[b[0]] for b in blocks],scope='fixed action labels, quotient-observed policies, deterministic rewards and invariant outputs; exact block path law')
if __name__=='__main__':cli(solve)
