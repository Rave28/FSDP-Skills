"""Exact single-entity accrual ledger, cash bridge and dated liquidity."""
from fractions import Fraction as F
import sys,json

def q(x):
    if type(x) not in (int,str):raise ValueError('integer or rational string required')
    return F(x)
def run(d):
    accounts=d['accounts'];opening=d['opening'];tx=d['transactions'];kinds={'asset','liability','equity','revenue','expense'}
    if not isinstance(accounts,dict) or not 1<=len(accounts)<=100 or not set(opening)<=set(accounts) or len(tx)>1000:raise ValueError('account or transaction bounds')
    for a,v in accounts.items():
        if not isinstance(v,dict) or v['kind'] not in kinds or type(v.get('cash',False))!=bool or (v.get('cash') and v['kind']!='asset'):raise ValueError('account kind or cash designation')
    cash={a for a,v in accounts.items() if v.get('cash',False)}
    if not cash:raise ValueError('explicit cash account required')
    bal={a:q(opening.get(a,0)) for a in accounts}
    if sum(bal.values())!=0 or any(bal[a]!=0 for a,v in accounts.items() if v['kind'] in {'revenue','expense'}):raise ValueError('opening balanced and temporary accounts zero required')
    def group(b,k):return sum(b[a] for a,v in accounts.items() if v['kind']==k)
    def bs(b):
        assets=group(b,'asset');liab=-group(b,'liability');eq=-group(b,'equity');profit=-group(b,'revenue')-group(b,'expense')
        return {'assets':assets,'liabilities':liab,'equity_including_period_profit':eq+profit,'cash':sum(b[a] for a in cash),'balance_verified':assets==liab+eq+profit}
    start=bs(bal);flow={k:F(0) for k in ('operating','investing','financing')};seen=set();events=[];prev=None;minimum=start['cash'];min_at=None
    for t in tx:
        ident=t['id'];day=t['day'];posts=t['postings']
        if not isinstance(ident,str) or not ident or ident in seen or type(day)!=int or day<0 or (prev is not None and day<prev):raise ValueError('unique transaction ID and nondecreasing integer day required')
        seen.add(ident);prev=day
        if not isinstance(posts,dict) or len(posts)<2 or not set(posts)<=set(accounts):raise ValueError('postings need distinct declared accounts')
        p={a:q(v) for a,v in posts.items()}
        if sum(p.values())!=0 or not any(v>0 for v in p.values()):raise ValueError('unbalanced or empty transaction: '+ident)
        cash_posts=[p[a] for a in cash if a in p and p[a]]
        if any(v>0 for v in cash_posts) and any(v<0 for v in cash_posts) and any(p[a]!=0 for a in p if a not in cash):raise ValueError('split mixed internal and external cash movements: '+ident)
        cf=sum(cash_posts);cls=t.get('cash_class','none')
        if cf!=0 and cls not in flow:raise ValueError('explicit classification for nonzero net cash movement: '+ident)
        if cf==0 and cls!='none':raise ValueError('zero net cash must be none: '+ident)
        if cf:flow[cls]+=cf
        for a,x in p.items():bal[a]+=x
        c=sum(bal[a] for a in cash)
        if c<minimum:minimum=c;min_at=ident
        events.append({'id':ident,'day':day,'net_cash':cf,'cash_after':c})
    end=bs(bal);rev=-group(bal,'revenue');exp=group(bal,'expense');profit=rev-exp
    owner_other=-group(bal,'equity')-start['equity_including_period_profit']
    cash_delta=end['cash']-start['cash'];equity_delta=end['equity_including_period_profit']-start['equity_including_period_profit']
    assert end['balance_verified'] and cash_delta==sum(flow.values()) and equity_delta==profit+owner_other
    return {'opening':start,'closing':end,'revenue':rev,'expense':exp,'profit':profit,'cash_flows':flow,'cash_change':cash_delta,'profit_minus_cash_change':profit-cash_delta,'direct_equity_movement':owner_other,'equity_change':equity_delta,'minimum_cash':minimum,'minimum_cash_after_transaction':min_at,'additional_opening_cash_to_avoid_negative':max(F(0),-minimum),'events':events,'closing_debit_positive_balances':bal,'cash_and_equity_bridges_verified':True,'scope':'declared classifications and chronological single-entity model; negative modeled cash indicates an unfunded obligation, not an authorized overdraft; no statutory accounting or actual financing'}

def main():
    try:print(json.dumps(run(json.load(open(sys.argv[1]))),default=str,indent=2))
    except (ValueError,TypeError,KeyError,IndexError,ZeroDivisionError) as e:print(json.dumps({'error':str(e)}));sys.exit(2)
if __name__=='__main__':main()
