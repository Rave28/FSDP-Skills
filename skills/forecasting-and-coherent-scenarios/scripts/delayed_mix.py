#!/usr/bin/env python3
"""Exact finite-law mixture replay with delayed feedback; no forecast fitting."""
import json, re, sys
from fractions import Fraction as F

def keys(d, names):
    if type(d) is not dict or set(d)!=set(names): raise ValueError('unexpected/missing fields')
    return d

def names(x,cap):
    if type(x) is not list or not 1<=len(x)<=cap or any(type(v) is not str or not 1<=len(v)<=100 for v in x) or len(set(x))!=len(x): raise ValueError('invalid distinct labels')
    return x

def q(x):
    if type(x) is int and abs(x)<=10**15:return F(x)
    if type(x) is not str or not re.fullmatch(r'-?[0-9]{1,15}(?:/[1-9][0-9]{0,14}|\.[0-9]{1,15})?',x):raise ValueError('use bounded exact rational literals')
    return F(x)

def time(x):
    if type(x) is not int or abs(x)>10**12:raise ValueError('invalid ordered time tick')
    return x

def half_brier(p,index):return sum((v-int(i==index))**2 for i,v in enumerate(p))/2

def solve(d):
    keys(d,['outcomes','eta','evaluation_vintage','cutoff','origins'])
    outcomes=names(d['outcomes'],32); vintage=names([d['evaluation_vintage']],1)[0];eta=q(d['eta']);cutoff=time(d['cutoff'])
    if not 0<eta<1:raise ValueError('eta must lie strictly between 0 and 1')
    rows=d['origins'];
    if type(rows) is not list or not 1<=len(rows)<=128:raise ValueError('origin count')
    experts=None; prev=None; records=[]
    for row in rows:
        keys(row,['origin','target_at','forecasts','label']);o=time(row['origin']);target=time(row['target_at'])
        if (prev is not None and o<=prev) or not o<target or o>cutoff:raise ValueError('origins must be increasing, before target, and no later than cutoff')
        prev=o;fs=row['forecasts']
        if type(fs) is not dict:raise ValueError('forecast object')
        es=sorted(names(list(fs),16))
        if experts is None:experts=es
        if es!=experts:raise ValueError('same expert menu required')
        laws={}
        for e in experts:
            raw=fs[e]
            if type(raw) is not list or len(raw)!=len(outcomes):raise ValueError('forecast law size')
            p=list(map(q,raw))
            if min(p)<0 or sum(p)!=1:raise ValueError('forecast must be a nonnegative normalized law')
            laws[e]=p
        label=row['label']
        if label is not None:
            keys(label,['available_at','outcome','vintage']);available=time(label['available_at'])
            if available<target or label['outcome'] not in outcomes or label['vintage']!=vintage:raise ValueError('invalid pinned label timing/outcome/vintage')
            label=(available,outcomes.index(label['outcome']))
        records.append((o,target,laws,label))
    lanes=[];issued=[];feedback=[];totals={e:F(0) for e in experts};squares=dict(totals);mixloss=F(0);scored=0
    def mature(now):
        nonlocal mixloss,scored
        # At most one outstanding label per lane; replay in actual maturity order.
        due=sorted((records[l['pending']][3][0],i,l['pending']) for i,l in enumerate(lanes) if l['pending'] is not None and records[l['pending']][3] is not None and records[l['pending']][3][0]<=now)
        for available,i,k in due:
            l=lanes[i];o,_,laws,label=records[k];idx=label[1];loss={e:half_brier(laws[e],idx) for e in experts};m=half_brier(list(map(F,issued[k]['mixture'])),idx)
            for e,v in loss.items():l['w'][e]*=1-eta*v;totals[e]+=v;squares[e]+=v*v
            l['pending']=None;mixloss+=m;scored+=1
            feedback.append({'origin':o,'available_at':available,'lane':i,'expert_losses':{e:str(v) for e,v in loss.items()},'mixture_loss':str(m)})
    for k,(o,target,laws,label) in enumerate(records):
        mature(o);i=next((i for i,l in enumerate(lanes) if l['pending'] is None),len(lanes))
        if i==len(lanes):lanes.append({'w':{e:F(1) for e in experts},'pending':None})
        l=lanes[i];den=sum(l['w'].values());weights={e:l['w'][e]/den for e in experts};p=[sum(weights[e]*laws[e][j] for e in experts) for j in range(len(outcomes))]
        issued.append({'origin':o,'target_at':target,'lane':i,'weights':{e:str(v) for e,v in weights.items()},'mixture':list(map(str,p))});l['pending']=k
    mature(cutoff);cert=None
    if scored==len(records):
        # From log(1-x)>=-x-x^2/(2(1-eta)) for x<=eta, and log K<=K-1.
        cert={'log_coefficient':str(F(len(lanes))/eta),'log_argument':len(experts),'experts':{}}
        for e in experts:
            second=eta*squares[e]/(2*(1-eta));upper=F(len(lanes)*(len(experts)-1))/eta+second;regret=mixloss-totals[e]
            if regret>upper:raise RuntimeError('potential certificate contradiction')
            cert['experts'][e]={'observed_regret':str(regret),'quadratic_term':str(second),'rational_upper':str(upper)}
    return {'status':'COMPLETE_LABELS' if cert is not None else 'PARTIAL_LABELS','lanes':len(lanes),'issued':issued,'feedback':feedback,'scored_origins':scored,'unscored_origins':[records[l['pending']][0] for l in lanes if l['pending'] is not None],'total_scored_mixture_loss':str(mixloss),'total_scored_expert_losses':{e:str(v) for e,v in totals.items()},'regret_certificate':cert,'scope':'declared joint outcome laws, pinned label vintage and inclusive delivery ticks; no empirical calibration or source authentication'}

def unique(pairs):
    d=dict(pairs)
    if len(d)!=len(pairs):raise ValueError('duplicate JSON key')
    return d

if __name__=='__main__':
    try:
        if len(sys.argv)!=2:raise ValueError('usage: delayed_mix.py input.json')
        with open(sys.argv[1],'rb') as f:raw=f.read(1000001)
        if len(raw)>1000000:raise ValueError('input size limit')
        print(json.dumps(solve(json.loads(raw,object_pairs_hook=unique)),indent=2,sort_keys=True))
    except (ValueError,TypeError,KeyError,ArithmeticError,OSError) as e:
        print(json.dumps({'status':'INVALID_INPUT','reason':str(e)}),file=sys.stderr);sys.exit(2)
