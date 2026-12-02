"""Exact additional opening free cash extrema over admitted transaction orders."""
import argparse,json,re
from functools import lru_cache
from fractions import Fraction as F
from pathlib import Path
from statements import run as ledger


def require(ok,msg):
    if not ok:raise ValueError(msg)
def q(v):
    require(type(v) is int and abs(v)<=10**30 or type(v) is str and len(v)<=64 and re.fullmatch(r'-?\d+(?:/\d+|\.\d+)?',v) is not None,'bounded exact amount required');return F(v)
def ident(v):require(type(v) is str and 0<len(v)<=128 and bool(v.strip()),'invalid id');return v
def fields(d,required,optional=()):require(type(d) is dict and set(required)<=set(d)<=set(required)|set(optional),'invalid fields')
def unique(pairs):
    d={}
    for k,v in pairs:require(k not in d,'duplicate JSON key');d[k]=v
    return d

def solve(d):
    fields(d,['accounts','opening','free_cash_account','events','precedence']);accounts=d['accounts'];opening=d['opening'];free=ident(d['free_cash_account']);events=d['events'];edges=d['precedence']
    require(type(accounts) is dict and 1<=len(accounts)<=100 and type(opening) is dict and set(opening)<=set(accounts),'invalid accounts/opening');cash=[]
    for k,v in accounts.items():
        ident(k);fields(v,['kind'],['cash']);require(v['kind'] in ('asset','liability','equity','revenue','expense') and type(v.get('cash',False)) is bool,'invalid account');
        if v.get('cash',False):require(v['kind']=='asset','cash must be asset');cash.append(k)
    require(free in cash,'designate one free cash account');cash=[free]+sorted(k for k in cash if k!=free);opening_q={k:q(v) for k,v in opening.items()};start=tuple(opening_q.get(k,F(0)) for k in cash);require(all(x>=0 for x in start),'opening cash pools nonnegative required')
    require(type(events) is list and 1<=len(events)<=16,'1..16 events supported');ids=[];posts=[];tx=[]
    for e in events:
        fields(e,['id','postings'],['cash_class']);k=ident(e['id']);require(k not in ids,'duplicate event');ids.append(k);require(type(e['postings']) is dict and set(e['postings'])<=set(accounts),'invalid postings');p={a:q(v) for a,v in e['postings'].items()};posts.append(tuple(p.get(a,F(0)) for a in cash));tx.append({'id':k,'day':len(ids)-1,'postings':e['postings'],'cash_class':e.get('cash_class','none')})
    # Reuse existing exact ledger for admissible postings and invariant end totals.
    invariant=ledger({'accounts':accounts,'opening':opening,'transactions':tx})
    n=len(ids);index={k:i for i,k in enumerate(ids)};pred=[0]*n;seen=set();require(type(edges) is list and len(edges)<=n*n,'invalid precedence')
    for edge in edges:
        require(type(edge) is list and len(edge)==2 and all(type(k) is str and k in index for k in edge),'unknown precedence endpoint');a,b=map(index.get,edge);require((a,b) not in seen,'duplicate precedence');seen.add((a,b));pred[b]|=1<<a
    @lru_cache(maxsize=None)
    def balance(mask):
        if not mask:return start
        bit=mask&-mask;i=bit.bit_length()-1;return tuple(x+y for x,y in zip(balance(mask^bit),posts[i]))
    # Two extremal prefix funding requirements per reachable ideal. Each transition
    # uses the same state-dependent deficit; min/max commute with max(cost, deficit).
    lo={0:F(0)};hi={0:F(0)};pl={};ph={};full=(1<<n)-1
    for mask in range(full+1):
        if mask not in lo:continue
        for i in range(n):
            bit=1<<i
            if mask&bit or pred[i]&mask!=pred[i]:continue
            nxt=mask|bit;b=balance(nxt)
            if any(v<0 for v in b[1:]):continue
            deficit=max(F(0),-b[0]);l=max(lo[mask],deficit);h=max(hi[mask],deficit)
            if nxt not in lo or l<lo[nxt]:lo[nxt]=l;pl[nxt]=(mask,i)
            if nxt not in hi or h>hi[nxt]:hi[nxt]=h;ph[nxt]=(mask,i)
    if full not in lo:return {'status':'NO_ADMISSIBLE_ORDER','reachable_prefixes':len(lo),'scope':'No complete precedence order with nonnegative restricted cash pools. Free-cash topup cannot repair this obstruction in the declared model.'}
    def witness(par,expected):
        order=[];m=full
        while m:m,i=par[m];order.append(i)
        order.reverse();journal=[{**tx[i],'day':t} for t,i in enumerate(order)];r=ledger({'accounts':accounts,'opening':opening,'transactions':journal});assert r['closing_debit_positive_balances']==invariant['closing_debit_positive_balances'] and r['profit']==invariant['profit'] and r['cash_flows']==invariant['cash_flows']
        prefix=0;path=[];minimum=start[0]
        for i in order:
            assert pred[i]&prefix==pred[i];prefix|=1<<i;b=balance(prefix);assert all(v>=0 for v in b[1:]);minimum=min(minimum,b[0]);path.append({'event':ids[i],'free_cash_before_topup':b[0],'restricted_cash':dict(zip(cash[1:],b[1:])),'free_cash_with_topup':b[0]+expected})
        assert max(F(0),-minimum)==expected
        return {'order':[ids[i] for i in order],'required_topup':expected,'cash_path':path,'ledger_reconciled':True}
    return {'status':'EXACT_ORDER_EXTREMA','additional_opening_cash_extrema':[lo[full],hi[full]],'minimum_witness':witness(pl,lo[full]),'maximum_witness':witness(ph,hi[full]),'reachable_prefixes':len(lo),'profit':invariant['profit'],'cash_flows':invariant['cash_flows'],'closing_free_cash_before_topup':balance(full)[0],'closing_cash_before_topup':invariant['closing']['cash'],
            'scope':'Complete fixed balanced postings, declared precedence, single fungible free account, other cash accounts nonnegative at every event, topup to free cash only. Extrema over complete orders, not probabilities or a continuous set of attainable funding values. No financing or settlement authority.'}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('input',type=Path);a=p.parse_args()
    try:
        require(a.input.stat().st_size<=2000000,'input size limit');print(json.dumps(solve(json.loads(a.input.read_text(),object_pairs_hook=unique)),default=str,indent=2,sort_keys=True,allow_nan=False));return 0
    except (ValueError,KeyError,TypeError,ZeroDivisionError,OSError,AttributeError) as e:print(json.dumps({'status':'INVALID_INPUT','reason':str(e)}));return 2
if __name__=='__main__':raise SystemExit(main())
