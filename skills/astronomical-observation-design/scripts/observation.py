"""Finite exposure-integrated periodic-template discrimination with zero-point nuisance."""
from input_util import *
from fractions import Fraction as F
from itertools import combinations

def fields(obj, allowed, where):
    extra=set(mapping(obj))-set(allowed.split())
    need(not extra,'unsupported ' + where + ' fields: ' + ', '.join(sorted(extra)))

def prepare(h):
    fields(h,'id segments phase_offset','hypothesis')
    seg=[(q(r[0]),q(r[1])) for r in (items(x,2,2) for x in items(h['segments'],1,32))]
    need(all(t>0 and v>=0 for t,v in seg),'positive duration and nonnegative flux required')
    return seg,sum(t for t,v in seg),sum(t*v for t,v in seg),q(h.get('phase_offset',0))

def integral(t,h):
    seg,period,area,phase=h
    t+=phase;k=t//period;left=t-k*period;out=k*area
    for dt,y in seg:
        used=min(left,dt);out+=used*y;left-=used
        if not left:break
    return out

def solve(d):
    fields(d,'mode hypotheses zero_points windows exposure_budget check_schedule','root')
    need(d['mode']=='schedule','unknown mode')
    H={k:prepare(v) for k,v in distinct(d['hypotheses'],lo=2,hi=8).items()}
    groups=distinct(d['zero_points'],lo=1,hi=8)
    for g in groups.values():fields(g,'id calibrated','zero_point')
    known={k:boolean(v['calibrated']) for k,v in groups.items()}
    W={}
    for k,w in distinct(d['windows'],lo=1,hi=16).items():
        fields(w,'id start duration error zero_point resource overhead eligible','window')
        t=q(w['start']);dur=q(w['duration']);eps=q(w['error']);gap=q(w.get('overhead',0));g=text(w['zero_point']);r=text(w['resource'])
        need(dur>0 and eps>=0 and gap>=0 and g in known,'bad window or group')
        if not boolean(w.get('eligible',True)):continue
        W[k]={'t':t,'dur':dur,'eps':eps,'gap':gap,'g':g,'r':r}
    budget=q(d['exposure_budget']);need(budget>=0,'negative budget')
    pred={h:{i:(integral(w['t']+w['dur'],v)-integral(w['t'],v))/w['dur'] for i,w in W.items()} for h,v in H.items()}
    def allowed(S):
        if sum(W[i]['dur'] for i in S)>budget:return False
        for a,b in combinations(S,2):
            x,y=W[a],W[b]
            if x['r']==y['r'] and max(x['t'],y['t'])<min(x['t']+x['dur']+x['gap'],y['t']+y['dur']+y['gap']):return False
        return True
    def pair(S,a,b):
        offsets={};cert=[];ys={};errors={a:{},b:{}}
        for g in known:
            I=[i for i in S if W[i]['g']==g]
            if not I:continue
            intervals={i:(pred[a][i]-pred[b][i]-2*W[i]['eps'],pred[a][i]-pred[b][i]+2*W[i]['eps']) for i in I}
            if known[g]:
                bad=next((i for i,(lo,hi) in intervals.items() if not lo<=0<=hi),None)
                if bad is not None:return {'pair':[a,b],'separated':True,'group':g,'window':bad,'difference_interval':intervals[bad],'required_offset_difference':0}
                delta=F(0)
            else:
                il=max(I,key=lambda i:intervals[i][0]);iu=min(I,key=lambda i:intervals[i][1]);lo=intervals[il][0];hi=intervals[iu][1]
                if lo>hi:return {'pair':[a,b],'separated':True,'group':g,'lower_window':il,'upper_window':iu,'lower':lo,'upper':hi,'separation_margin':lo-hi}
                delta=lo
            offsets[g]={a:F(0),b:delta}
            for i in I:
                diff=pred[a][i]-pred[b][i];ea=(delta-diff)/2;eb=-ea
                assert abs(ea)<=W[i]['eps'] and abs(eb)<=W[i]['eps']
                ya=pred[a][i]+ea;yb=pred[b][i]+delta+eb;assert ya==yb
                ys[i]=ya;errors[a][i]=ea;errors[b][i]=eb
        return {'pair':[a,b],'separated':False,'offsets':offsets,'common_observations':ys,'errors':errors}
    pairs=list(combinations(H,2));examined=0;rejected_counts={};example_alias=None;first=None;sols=0
    for k in range(len(W)+1):
        for S in combinations(W,k):
            if not allowed(S):continue
            examined+=1
            if examined>20000:return {'status':'SEARCH_LIMIT','predictions':pred,'selected':first,'minimum_cardinality_certified':first is not None,'count_complete':False,'feasible_subsets_examined':examined-1}
            checks=[pair(S,a,b) for a,b in pairs]
            if all(c['separated'] for c in checks):
                sols+=1
                if first is None:first={'windows':S,'exposure':sum((W[i]['dur'] for i in S),F(0)),'pair_certificates':checks}
            else:
                rejected_counts[k]=rejected_counts.get(k,0)+1
                example_alias={'windows':S,'witness':next(c for c in checks if not c['separated'])}
        if first is not None:break
    probe=d.get('check_schedule');checked=None
    if probe is not None:
        probe=unique_text(probe,0,16);need(set(probe)<=set(W),'unknown or ineligible window')
        need(allowed(probe),'check_schedule conflicts or exceeds budget');checked=[pair(probe,a,b) for a,b in pairs]
    return {'status':'MINIMUM_CARDINALITY_FOUND' if first else 'NO_DISCRIMINATING_OFFERED_SCHEDULE','predictions':pred,'selected':first,'minimum_schedule_count':sols,'feasible_subsets_examined':examined,'ambiguous_counts_by_size':rejected_counts,'last_alias':example_alias,'checked_schedule':checked,'scope':'finite periodic templates, exact exposure averages, independent bounded errors and shared within-group offset; no real observation claim'}

if __name__=='__main__':cli(solve)
