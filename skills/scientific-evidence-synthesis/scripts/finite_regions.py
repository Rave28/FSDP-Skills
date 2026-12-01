"""Project jointly admitted finite stratum-total sets; conditional union-bound coverage.
No validation of the underlying design, source authenticity or transport premise.
"""
from fractions import Fraction as F
from itertools import product
from math import prod
import hashlib,json,re,sys
from pathlib import Path

SCOPE_FIELDS={'population_id','intervention_id','comparator_id','outcome_id','horizon_id'}


def need(ok,message):
    if not ok:raise ValueError(message)


def fields(x,k):need(type(x) is dict and set(x)==set(k),'unexpected/missing fields')
def ident(x):return type(x) is str and 0<len(x)<=256 and bool(x.strip())
def q(x):
    need(type(x) in (int,str) and len(str(x))<=40 and re.fullmatch(r'-?[0-9]+(?:/[0-9]+|\.[0-9]+)?',str(x)) is not None,'bounded exact rational required');v=F(x);need(v.denominator<=10**9 and abs(v)<=10**9,'rational limit');return v


def groups(gs):
    need(type(gs) is list and 1<=len(gs)<=8,'1..8 strata');out={};used=set()
    for g in gs:
        fields(g,{'id','units'});i=g['id'];us=g['units'];need(ident(i) and i not in out and type(us) is list and 1<=len(us)<=64 and all(ident(u) for u in us) and len(set(us))==len(us) and not used.intersection(us),'invalid/disjoint stratum identity');used.update(us);out[i]=set(us)
    return out



def producer_probability(x):
    # The producer sums exact probabilities: its reduced denominator may exceed
    # the per-input denominator cap. Preserve the admitted output precision.
    need(type(x) is str and len(x)<=2500 and re.fullmatch(r'[0-9]+(?:/[0-9]+)?',x) is not None,'invalid producer probability')
    p=F(x);need(0<=p<=1 and p.denominator.bit_length()<=4096,'producer probability outside contract');return p

def from_design_result(result, expected_sha256, source_id, basis):
    """Map an already admitted producer result without re-entering its risk or target.
    Hash identifies supplied content, not authentic execution. Does not rerun inference.
    """
    need(type(result) is dict and hashlib.sha256(json.dumps(result,sort_keys=True,separators=(',',':'),ensure_ascii=True,allow_nan=False).encode()).hexdigest()==expected_sha256,'producer result pin mismatch')
    need(result.get('status') in ('FINITE_DESIGN_CONFIDENCE_SET','EMPTY_CONFIDENCE_SET'),'not a completed finite-design result')
    g=groups(result['strata']);ns=list(map(len,g.values()));a=q(result['risk']);need(0<a<1,'invalid producer risk')
    rs=result['rows'];need(type(rs) is list and len(rs)<=100000,'bounded producer rows');seen=set();accepted=[]
    for row in rs:
        v=row['totals'];need(type(v) is list and len(v)==len(ns) and all(type(x) is int and -n<=x<=n for x,n in zip(v,ns)) and tuple(v) not in seen,'invalid producer totals');seen.add(tuple(v));p=producer_probability(row['p_max'])
        if p>a:accepted.append(v)
    need(accepted==result['accepted_total_vectors'] and bool(accepted)==(result['status']=='FINITE_DESIGN_CONFIDENCE_SET'),'producer acceptance projection mismatch')
    need([str(v) for v in sorted({F(sum(x),sum(ns)) for x in accepted})]==result['ate_values'],'producer ATE projection mismatch')
    return {'source_id':source_id,'source_sha256':expected_sha256,'basis':basis,'scope':result['scope'],'strata':result['strata'],'total_vectors':accepted,'kind':'DESIGN_CONFIDENCE','risk':result['risk']}


def project(d):
    fields(d,{'scope','strata','target_coefficients','regions'});fields(d['scope'],SCOPE_FIELDS);need(all(ident(v) for v in d['scope'].values()),'scope identities');g=groups(d['strata']);ids=list(g);ns=[len(g[i]) for i in ids]
    co=d['target_coefficients'];need(type(co) is list and len(co)==len(g),'coefficient dimension');co=list(map(q,co))
    sources=d['regions'];need(type(sources) is list and 1<=len(sources)<=16,'bounded nonempty region family');seen=set();hashes=set();risk=F(0);constraints=[];statistical=False
    for r in sources:
        fields(r,{'source_id','source_sha256','basis','scope','strata','total_vectors','kind','risk'});i=r['source_id'];h=r['source_sha256'];need(ident(i) and i not in seen and type(h) is str and re.fullmatch(r'[a-f0-9]{64}',h) is not None and h not in hashes and ident(r['basis']),'source identity/basis required');seen.add(i);hashes.add(h)
        need(r['scope']==d['scope'],'target scope mismatch; explicit bridge required outside helper');rg=groups(r['strata']);need(all(k in g and v==g[k] for k,v in rg.items()),'stratum membership mismatch');ix=[ids.index(k) for k in rg];raw=r['total_vectors'];need(type(raw) is list and len(raw)<=100000,'bounded region list');v=set()
        for t in raw:
            need(type(t) is list and len(t)==len(ix) and all(type(x) is int and -ns[j]<=x<=ns[j] for x,j in zip(t,ix)),'invalid total vector');need(tuple(t) not in v,'duplicate vector');v.add(tuple(t))
        a=q(r['risk']);kind=r['kind'];need((kind=='HARD_CONDITIONAL' and a==0) or (kind=='DESIGN_CONFIDENCE' and 0<a<1),'risk/evidence kind mismatch');statistical|=kind=='DESIGN_CONFIDENCE';risk+=a;constraints.append((ix,v))
    common={'coverage_lower':str(max(F(0),1-risk)) if statistical else None,'source_ids':[r['source_id'] for r in sources],'scope':'Projection of supplied joint finite sets with exact common target and membership. Confidence bound uses the union bound for a fixed admitted evidence family; dependence allowed. Hard premises assumed valid. No statistical or causal validation of source sets; no transport or post-selection guarantee.'}
    if prod(2*n+1 for n in ns)>100000:return {'status':'SEARCH_LIMIT',**common,'reason':'finite grid cap; no conclusion'}
    worlds=[list(v) for v in product(*(range(-n,n+1) for n in ns)) if all(tuple(v[j] for j in ix) in s for ix,s in constraints)]
    vals=sorted({sum(a*v for a,v in zip(co,w)) for w in worlds})
    return {'status':('CONFIDENCE_PROJECTION' if statistical else 'EXACT_CONDITIONAL_SUPPORT') if worlds else ('EMPTY_CONFIDENCE_SET' if statistical else 'INCONSISTENT_HARD_MODEL'),**common,'compatible_total_vectors':worlds,'target_values':list(map(str,vals)),'target_hull':[str(vals[0]),str(vals[-1])] if vals else None}


def unique(pairs):
    d={}
    for k,v in pairs:need(k not in d,'duplicate JSON key');d[k]=v
    return d


def main():
    try:
        with Path(sys.argv[1]).open('rb') as f:b=f.read(2*1024*1024+1)
        need(len(b)<=2*1024*1024,'input size limit');print(json.dumps(project(json.loads(b,object_pairs_hook=unique)),indent=2,allow_nan=False))
    except (ValueError,TypeError,KeyError,ZeroDivisionError,OSError,IndexError) as e:print('INPUT_ERROR: '+str(e),file=sys.stderr);return 2
    return 0

if __name__=='__main__':sys.exit(main())
