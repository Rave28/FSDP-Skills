"""Exact one-common-scalar deterministic affine winner frontier.
Trusted, complete fixed-menu inputs only; no authentication, acquisition,
provider registration, or general joint uncertainty solver. Standard library.
"""
from bisect import bisect_left, bisect_right
from fractions import Fraction as F
import hashlib, json, re


def rat(x):
    if type(x) not in (int, str, F):
        raise ValueError('exact rational required, not float or bool')
    try:
        return F(x)
    except (ValueError, ZeroDivisionError) as e:
        raise ValueError('invalid rational') from e


def normalized(rows):
    out = []
    for r in rows:
        if len(r) != 4:
            raise ValueError('row: id, slope, intercept, property')
        i,a,b,label = r
        if type(i) != int or type(label) != str or not label:
            raise ValueError('integer ID and nonempty string property required')
        out.append((i,rat(a),rat(b),label))
    if not out or len({r[0] for r in out}) != len(out):
        raise ValueError('complete nonempty unique candidate menu required')
    return sorted(out)


def scope(lo,hi,source_pin,evaluator):
    l,u=rat(lo),rat(hi)
    if l>u or not isinstance(source_pin,str) or not re.fullmatch('[0-9a-f]{64}',source_pin) or not isinstance(evaluator,str) or not evaluator:
        raise ValueError('invalid domain/source/evaluator')
    return l,u


def contract_digest(rows,lo,hi,source_pin,evaluator):
    l,u=scope(lo,hi,source_pin,evaluator)
    payload={'schema':'COMMON_SCALAR_AFFINE_MIN_ID_V1','source_pin':source_pin,'evaluator':evaluator,
             'domain':[str(l),str(u)],'rows':[[i,str(a),str(b),label] for i,a,b,label in normalized(rows)]}
    return hashlib.sha256(json.dumps(payload,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def compile_frontier(rows,lo,hi,source_pin,evaluator):
    """Build point/open-interval cells, preserving point-only deterministic winners.
    O(n log n) rational comparisons/arithmetic (not unit bit cost).
    """
    l,u=scope(lo,hi,source_pin,evaluator); rows=normalized(rows)
    # For equal slope retain smallest intercept, then smallest ID.
    order=sorted(rows,key=lambda r:(-r[1],r[2],r[0]))
    hull=[]; starts=[]; prev_slope=None
    for line in order:
        if line[1]==prev_slope: continue
        prev_slope=line[1]
        while hull:
            p=hull[-1]; t=(line[2]-p[2])/(p[1]-line[1])
            # STRICT: a line supported only at a tie may be the deterministic winner.
            if starts and t<starts[-1]:
                hull.pop();starts.pop()
            else:break
        if hull:starts.append(t)
        hull.append(line)
    cuts=sorted({l,u}|{x for x in starts if l<x<u})
    points=[];opens=[]
    for x in cuts:
        i,j=bisect_left(starts,x),bisect_right(starts,x)
        points.append(min(r[0] for r in hull[i:j+1]))
    for a,b in zip(cuts,cuts[1:]):
        opens.append(hull[bisect_right(starts,(a+b)/2)][0])
    kept=set(points)|set(opens)
    return {'schema':'COMMON_SCALAR_AFFINE_MIN_ID_V1','source_pin':source_pin,'evaluator':evaluator,
            'domain':(l,u),'contract_digest':contract_digest(rows,l,u,source_pin,evaluator),
            'cuts':cuts,'points':points,'opens':opens,'labels':{i:label for i,a,b,label in rows if i in kept}}


def query(frontier,lo,hi,source_pin,evaluator,expected_contract_digest):
    """Use only a trusted previously compiled/verified object and current independent pins."""
    l,u=scope(lo,hi,source_pin,evaluator)
    if (source_pin,evaluator,expected_contract_digest)!=(frontier['source_pin'],frontier['evaluator'],frontier['contract_digest']):
        raise ValueError('HOLD_CURRENT_CONTRACT_MISMATCH')
    a,b=frontier['domain']
    if l<a or u>b:raise ValueError('HOLD_OUTSIDE_COMPILED_DOMAIN')
    cuts,points,opens=frontier['cuts'],frontier['points'],frontier['opens']; found={}
    for x,i in zip(cuts,points):
        if l<=x<=u:found.setdefault(i,x)
    for a,b,i in zip(cuts,cuts[1:],opens):
        if u>a and l<b:
            x,y=max(a,l),min(b,u)
            found.setdefault(i,(x+y)/2)
    if not found:raise ValueError('inconsistent frontier')
    props=sorted({frontier['labels'][i] for i in found})
    return {'ids':sorted(found),'properties':props,'identified_property':props[0] if len(props)==1 else None,
            'witnesses':{i:str(found[i]) for i in sorted(found)}}


def _direct_at_normalized(rows,x):
    return min(rows,key=lambda r:(r[1]*x+r[2],r[0]))[0]


def direct_at(rows,x):
    """Single-point direct comparator with the same exact row contract."""
    return _direct_at_normalized(normalized(rows),rat(x))


def direct_intervals(rows,lo,hi):
    """Strong independent pairwise inequality baseline, early infeasibility stop.
    Output intervals with endpoint inclusion flags, exact for the same menu.
    """
    rows=normalized(rows);lo,hi=rat(lo),rat(hi)
    if lo>hi:raise ValueError('empty interval')
    result={}
    for i,a,b,_ in rows:
        l,u,lc,uc=lo,hi,True,True
        for j,c,d,_ in rows:
            if i==j:continue
            coef=a-c;rhs=d-b;strict=i>j
            if coef==0:
                if rhs<0 or (rhs==0 and strict):break
            else:
                t=rhs/coef; closed=not strict
                if coef>0:
                    if t<u:u,uc=t,closed
                    elif t==u:uc=uc and closed
                else:
                    if t>l:l,lc=t,closed
                    elif t==l:lc=lc and closed
            if l>u or (l==u and not(lc and uc)):break
        else:result[i]=(l,u,lc,uc)
    return result


def verify_cells(f,rows):
    """Independent full-menu point/midpoint scan plus endpoint affine inequalities.
    Verification is not an authenticity or model-completeness certificate.
    """
    try:
        rows=normalized(rows);l,u=f['domain'];cuts=f['cuts'];ps=f['points'];ops=f['opens']
        if f['schema']!='COMMON_SCALAR_AFFINE_MIN_ID_V1' or f['contract_digest']!=contract_digest(rows,l,u,f['source_pin'],f['evaluator']):return False
        if not cuts or cuts[0]!=l or cuts[-1]!=u or any(a>=b for a,b in zip(cuts,cuts[1:])) or len(ps)!=len(cuts) or len(ops)!=len(cuts)-1:return False
        rmap={i:(a,b,label) for i,a,b,label in rows}
        if f['labels']!={i:rmap[i][2] for i in set(ps)|set(ops)}:return False
        def cost(i,x):a,b,_=rmap[i];return a*x+b
        for x,p in zip(cuts,ps):
            if _direct_at_normalized(rows,x)!=p:return False
        for a,b,p in zip(cuts,cuts[1:],ops):
            if _direct_at_normalized(rows,(a+b)/2)!=p:return False
            for x in (a,b):
                if cost(p,x)>min(c*x+d for _,c,d,_ in rows):return False
        return True
    except (ValueError,KeyError,TypeError,IndexError):return False
