"""Exact finite evidence certificates. All arrays and bounds are caller-admitted.
No source authentication, online oracle, real acquisition, or permission implied.
"""
from itertools import combinations


def _integers(xs):
    return isinstance(xs,(tuple,list)) and all(type(x) is int for x in xs)


def integer_sum_min(q,lo,hi,total):
    """Attained minimum squared distance, integer box and exact sum.
    Arithmetic O(d log R), excluding bit complexity; returns (score, witness).
    """
    if not (_integers(q) and _integers(lo) and _integers(hi) and len(q)==len(lo)==len(hi)>0 and type(total) is int and all(a<=b for a,b in zip(lo,hi)) and sum(lo)<=total<=sum(hi)):
        raise ValueError('invalid integer box or inconsistent sum')
    if total==sum(hi):
        x=list(hi)
    else:
        low=min(a-b for a,b in zip(lo,q));high=max(a-b for a,b in zip(hi,q))
        def at(t):return [max(a,min(b,c+t)) for a,b,c in zip(lo,hi,q)]
        while low+1<high:
            mid=(low+high)//2
            if sum(at(mid))<=total:low=mid
            else:high=mid
        x=at(low);extra=total-sum(x);nxt=at(low+1)
        eligible=[i for i in range(len(x)) if nxt[i]>x[i]]
        if not 0<=extra<=len(eligible):raise ArithmeticError('water-fill invariant failed')
        for i in eligible[:extra]:x[i]+=1
    return sum((a-b)**2 for a,b in zip(q,x)),x


def uniform_sum_max(q,lo,hi,total):
    """Attained maximum for UNIFORM integer bounds only, not general boxes."""
    if not (_integers(q) and q and all(type(t) is int for t in (lo,hi,total)) and lo<=hi and len(q)*lo<=total<=len(q)*hi):raise ValueError('invalid uniform box or sum')
    n=len(q)
    if hi==lo:x=[lo]*n
    else:
        k,r=divmod(total-n*lo,hi-lo)
        values=[hi]*k+([lo+r] if r else [])+[lo]*(n-k-int(bool(r)))
        x=[0]*n
        for i,v in zip(sorted(range(n),key=lambda i:(q[i],i)),values):x[i]=v
    return sum((a-b)**2 for a,b in zip(q,x)),x


def minimum_shared_certificate(ids,lower,exact):
    """Retrospective unit-block certificate; all blocks of every winner mandatory.
    lower[q][p][g], exact[q][p][g], nonnegative integer contributions.
    Require independently attained per-query lower bounds on unread independent
    blocks, independent rows, fixed common candidate and block menu, and a stable
    lexicographic ID tie-break. If only sound loose bounds, sufficiency remains,
    but do not claim necessity in the physical information model. No online claim.
    """
    if not isinstance(ids,(tuple,list)) or not ids or not all(isinstance(p,str) and p for p in ids) or len(set(ids))!=len(ids):raise ValueError('invalid IDs')
    if not isinstance(lower,(list,tuple)) or not isinstance(exact,(list,tuple)) or not lower or len(lower)!=len(exact):raise ValueError('query shape')
    if not isinstance(lower[0],(list,tuple)) or not lower[0] or not _integers(lower[0][0]):raise ValueError('block shape')
    G=len(lower[0][0]);N=len(ids);Q=len(lower)
    if not 1<=G<=12 or N*Q*G*(1<<G)>10_000_000:raise ValueError('SEARCH_LIMIT: declared finite work cap')
    for lrow,erow in zip(lower,exact):
        if not isinstance(lrow,(list,tuple)) or not isinstance(erow,(list,tuple)) or len(lrow)!=N or len(erow)!=N:raise ValueError('candidate coverage')
        for l,e in zip(lrow,erow):
            if not (_integers(l) and _integers(e) and len(l)==len(e)==G and all(0<=a<=b for a,b in zip(l,e))):raise ValueError('invalid lower or exact contribution')
    wins=[min((sum(r),p) for p,r in zip(ids,row)) for row in exact];mandatory={p for _,p in wins};blocks=[];checked=0
    for p,id in enumerate(ids):
        if id in mandatory:chosen=tuple(range(G))
        else:
            chosen=None
            for k in range(G+1):
                for gs in combinations(range(G),k):
                    checked+=1;selected=set(gs)
                    if all((sum(exact[q][p][g] if g in selected else lower[q][p][g] for g in range(G)),id)>=wins[q] for q in range(Q)):
                        chosen=gs;break
                if chosen is not None:break
            if chosen is None:raise ArithmeticError('full observation must certify')
        blocks.extend((id,g) for g in chosen)
    return {'winners':wins,'blocks':blocks,'count':len(blocks),'subsets_checked':checked,'scope':'RETROSPECTIVE_MINIMUM_IN_DECLARED_BOUND_CERTIFICATE_CLASS'}
