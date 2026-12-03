"""Joint counterfactual choice profiles consistent with one Afriat rationalizer."""
from itertools import product
from math import prod
from common import fields, matrix, vector, q, cli
from revealed_choice import solve, dot

def run(d):
    fields(d,['prices','bundles','menus'],['budgets']);base={k:v for k,v in d.items() if k!='menus'};base['mode']='rationalize'
    old=solve(base)
    if old['status']!='GARP_RATIONALIZED':return {'status':'BASELINE_GARP_VIOLATION','witness':old}
    menus=d['menus'];dim=len(d['prices'][0]);n=len(d['prices'])
    if type(menus)!=list or not 1<=len(menus)<=5 or n+len(menus)>32:raise ValueError('1..5 menus, 32 total observations')
    prices=[];offers=[];budgets=[]
    for m in menus:
        fields(m,['price','budget','offers']);p=vector(m['price'],dim);b=q(m['budget']);o=matrix(m['offers'],cols=dim,cap=16)
        if min(p)<=0 or b<0 or any(min(x)<0 or dot(p,x)!=b for x in o) or len(set(map(tuple,o)))!=len(o):raise ValueError('positive prices, distinct nonnegative exactly exhausted offers')
        prices.append(m['price']);offers.append(m['offers']);budgets.append(m['budget'])
    if prod(map(len,offers))>256:raise ValueError('at most 256 profiles')
    good=[];bad=[];witnesses=[]
    for profile in product(*(range(len(o)) for o in offers)):
        p=list(profile);model={'mode':'rationalize','prices':d['prices']+prices,'bundles':d['bundles']+[o[i] for i,o in zip(p,offers)]}
        if 'budgets' in d:model['budgets']=d['budgets']+budgets
        z=solve(model)
        if z['status']=='GARP_RATIONALIZED':
            good.append(p);witnesses.append({'profile':p,'utility':[str(t) for t in z['utility']],'slopes':[str(t) for t in z['slopes']]})
        else:bad.append({'profile':p,'revealed_cycle':z['revealed_cycle'],'cost_differences':[str(t) for t in z['cost_differences']]})
    return {'status':'JOINT_OFFER_PROFILES' if good else 'NO_COMPATIBLE_OFFER_PROFILE','compatible_count':len(good),'compatible_profiles':good,'marginally_possible':[sorted({p[i] for p in good}) for i in range(len(offers))],'witnesses':witnesses,'rejected':bad,'scope':'One stable LNS preference over full linear budgets; finite offered exhausted bundles only, no exhaustive continuous demand or identified cardinal welfare.'}

if __name__=='__main__':cli(run)
