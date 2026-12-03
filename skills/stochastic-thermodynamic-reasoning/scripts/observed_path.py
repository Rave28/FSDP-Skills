"""Finite observed path-law KL without a Markov assumption on the observation sequence."""
from common import F,fields,vector,integer,cli
from stochastic import probability,transition,vm,term_result

class Limit(Exception):pass

def compare(a,b):
    if sum(a.values())!=1 or sum(b.values())!=1:raise ArithmeticError('not normalized path laws')
    missing=[list(x) for x,p in sorted(a.items()) if p and not b.get(x,0)]
    if missing:return {'status':'INFINITE','support_witnesses':missing[:16],'missing_count':len(missing),'value_nats_approx':None}
    terms={};unequal=a!=b
    for x,p in a.items():
        q=b[x]
        if p!=q:terms[p/q]=terms.get(p/q,F(0))+p
    return term_result(terms,'POSITIVE_FINITE' if unequal else 'ZERO')

def solve(d):
    fields(d,['initial','forward_stages','reverse_kernels_by_forward_stage','groups'],['path_limit'])
    p=probability(vector(d['initial'],cap=12));n=len(p);g=d['groups'];limit=integer(d.get('path_limit',100000),1,300000)
    if type(g) is not list or len(g)!=n or any(type(x) is not str or not 1<=len(x)<=64 for x in g):raise ValueError('invalid groups')
    A=d['forward_stages'];B=d['reverse_kernels_by_forward_stage']
    if type(A) is not list or type(B) is not list or not 1<=len(A)<=8 or len(A)!=len(B):raise ValueError('stage count')
    P=[transition(x,n) for x in A];Q=[transition(x,n) for x in B];last=p[:]
    for K in P:last=vm(last,K)
    used=0
    def paths(init,kernels):
        nonlocal used
        out={(i,):m for i,m in enumerate(init) if m};used+=len(out)
        if used>limit:raise Limit()
        for K in kernels:
            nxt={}
            for x,m in out.items():
                for j,v in enumerate(K[x[-1]]):
                    if not v:continue
                    used+=1
                    if used>limit:raise Limit()
                    nxt[x+(j,)]=m*v
            out=nxt
        return out
    try:
        f=paths(p,P);r={x[::-1]:m for x,m in paths(last,Q[::-1]).items()}
    except Limit:return {'status':'SEARCH_LIMIT','limit':limit,'scope':'no exact path comparison claimed'}
    def project(a,k):
        z={}
        for x,m in a.items():
            y=tuple(g[i] for i in x[:k]);z[y]=z.get(y,F(0))+m
        return z
    k=len(P)+1;a=project(f,k);b=project(r,k);fine=compare(f,r);obs=compare(a,b)
    prefixes=[]
    for i in range(1,k+1):
        c=compare(project(f,i),project(r,i));prefixes.append({'length':i,**c})
    first=next((z['length'] for z in prefixes if z['status']!='ZERO'),None)
    if obs['status']=='INFINITE':
        if fine['status']!='INFINITE':raise ArithmeticError('coarse support inconsistent')
        hidden={'status':'NOT_RESOLVED_BOTH_INFINITE','value_nats_approx':None,'scope':'do not subtract infinities'}
    elif fine['status']=='INFINITE':
        x=next(x for x in sorted(f) if not r.get(x));hidden={'status':'INFINITE','fine_path_support_witness':list(x),'observed_word':list(g[i] for i in x),'value_nats_approx':None}
    else:
        # Conditional KL summed with forward path masses: log [(p(x)/P(y))/(q(x)/Q(y))].
        # Equality is exact iff all positive forward path ratios equal the fiber ratio.
        terms={};witness=None
        for x,pv in sorted(f.items()):
            y=tuple(g[i] for i in x);ratio=pv*b[y]/(r[x]*a[y])
            if ratio!=1:
                terms[ratio]=terms.get(ratio,F(0))+pv
                if witness is None:witness={'fine_path':list(x),'observed_word':list(y),'conditional_likelihood_ratio':ratio}
        hidden=term_result(terms,'POSITIVE_FINITE' if witness else 'ZERO')
        if witness:hidden['witness']=witness
    # Prefixes all belong to the same pulled-back reverse experiment, not reinitialized reverse subprotocols.
    return {'status':'EXACT_OBSERVED_PATH_COMPARISON','fine_path_relative_entropy':fine,'observed_path_relative_entropy':obs,'conditional_hidden_relative_entropy':hidden,'prefixes':prefixes,'first_nonzero_prefix_length':first,'forward_observed_word_count':len(a),'reverse_observed_word_count':len(b),'examined_path_prefixes':used,'scope':'declared finite path laws; identity reversal; deterministic time-even observation map; reverse starts at forward final distribution; prefixes are marginals of the same full reversed path law; no observed Markov assumption or heat/work inference'}

if __name__=='__main__':cli(solve)
