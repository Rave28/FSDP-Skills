"""Evidence-level separation for bounded research-to-practice review records."""
from fractions import Fraction as F
from input_util import *

def tri(x):
    need(x is None or type(x) is bool,'expected true, false, or null');return x

def rate(values):
    n=len(values);yes=sum(x is True for x in values);unknown=sum(x is None for x in values)
    return {'opportunities':n,'known_yes':yes,'known_no':n-yes-unknown,'unknown':unknown,'range':[F(yes,n),F(yes+unknown,n)]}

def solve(d):
    need(d['mode']=='practice_review','unknown mode')
    context=d['context'];need(context in ('synthetic','supplied_local_records'),'invalid evidence context')
    revision=text(d['revision']);approved=boolean(d['declared_trial_approval'])
    need(text(d['site']),'site missing')
    evidence_kinds={'local_observation','model_only','reported','unknown'}
    premises=unique_text(d['required_premises'],1,64);roles=unique_text(d['required_roles'],1,32)
    known_p={};known_t={};premise_details={}
    for pid,r in distinct(d['premise_records'],key='premise',lo=0,hi=64).items():
        need(pid in premises,'unknown premise');st=r['status'];need(st in ('met','not_met','unknown'),'invalid premise state');kind=r['evidence_kind'];need(kind in evidence_kinds,'invalid evidence kind');text(r['locator'])
        current=r['revision']==revision
        known_p[pid]=st=='met' and kind=='local_observation' and current
        premise_details[pid]={'reported_status':st,'evidence_kind':kind,'revision_matches':current,'supports_current_local_premise':known_p[pid]}
    for role,r in distinct(d['training_records'],key='role',lo=0,hi=32).items():
        need(role in roles,'unknown role');practice=unique_text(r['practice_families'],0,64);family=text(r['assessment_family']);kind=r['evidence_kind'];need(kind in evidence_kinds,'invalid training evidence');text(r['locator'])
        independent=boolean(r['independent']);passed=boolean(r['passed']);known_t[role]=r['revision']==revision and kind=='local_observation' and independent and passed and bool(practice) and family not in practice
    ids=unique_text(d['eligible_opportunities'],1,10000);rows=distinct(d['opportunity_records'],key='opportunity',lo=0,hi=10000)
    need(set(rows)<=set(ids),'record outside declared opportunity cohort')
    applied=[];outcomes=[];guards=[];adverse=[];model_adverse=[]
    for k in ids:
        r=rows.get(k)
        if r is None:applied.append(None);outcomes.append(None);guards.append(None);continue
        a,b,c=(tri(r[f]) for f in ('applied','target_success','protected_guard_preserved'));kind=r['evidence_kind'];need(kind in evidence_kinds,'invalid outcome evidence');text(r['locator'])
        valid=r['revision']==revision and kind=='local_observation'
        if valid and c is False:adverse.append(k)
        if r['revision']==revision and kind=='model_only' and c is False:model_adverse.append(k)
        applied.append(a if valid else None);outcomes.append(b if valid else None);guards.append(c if valid else None)
    A=rate(applied);B=rate(outcomes);G=rate(guards)
    ma,mb=q(d['minimum_adoption']),q(d['minimum_outcome']);need(0<=ma<=1 and 0<=mb<=1,'invalid rate threshold')
    p_missing=[k for k in premises if not known_p.get(k,False)];t_missing=[k for k in roles if not known_t.get(k,False)]
    if adverse:status='RECOMMEND_PAUSE_AND_REPAIR_GUARD'
    elif model_adverse:status='MODEL_GUARD_OBSTRUCTION_REVIEW'
    elif not approved:status='NO_DECLARED_TRIAL_APPROVAL'
    elif p_missing:status='HOLD_LOCAL_PREMISES'
    elif t_missing:status='HOLD_INDEPENDENT_TRANSFER'
    elif A['range'][1]<ma or B['range'][1]<mb:status='TARGET_NOT_MET_IN_COHORT'
    elif G['unknown'] or A['range'][0]<ma or B['range'][0]<mb:status='HOLD_INCONCLUSIVE_COHORT'
    else:status='ELIGIBLE_FOR_SCOPED_HUMAN_REVIEW'
    return {'status':status,'context':context,'site':d['site'],'revision':revision,'missing_local_premises':p_missing,'premise_details':premise_details,'missing_independent_role_transfer':t_missing,'adoption':A,'target_success':B,'protected_guard':G,'observed_guard_failures_in_supplied_records':adverse,'modeled_guard_failures':model_adverse,'declared_approval':approved,'claim_boundary':'Arithmetic over supplied cohort, not independent evidence authentication, statistical coverage, causal effect, sustained adoption or authority to deploy.'}

if __name__=='__main__':cli(solve)
