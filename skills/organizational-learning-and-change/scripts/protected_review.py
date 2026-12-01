"""Review a fixed, explicitly paired challenge-case family with missing results."""
import json,sys
from pathlib import Path

def require(ok,msg):
    if not ok:raise ValueError(msg)
def ident(x):
    require(isinstance(x,str) and 0<len(x.strip())<=160,'identifier required');return x

def run(d):
    base=ident(d['baseline']);cand=ident(d['candidate']);require(base!=cand,'distinct revisions');reviewer=ident(d['reviewer']);raw=d['cases'];require(isinstance(raw,list) and 1<=len(raw)<=10000,'case universe');cases={};seen=set();obs={}
    for c in raw:
        k=ident(c['id']);require(k not in cases,'duplicate case');cases[k]=ident(c['group'])
    protected=d['protected_groups'];require(isinstance(protected,list) and len(protected)==len(set(protected)) and set(protected)<=set(cases.values()),'protected groups');threshold=d['min_total_gain'];require(type(threshold) is int and 0<=threshold<=len(cases),'target gain');require(isinstance(d['observations'],list) and len(d['observations'])<=2*len(cases),'observation list')
    for o in d['observations']:
        k=(o['case'],o['revision']);e=ident(o['evidence']);require(k[0] in cases and k[1] in (base,cand) and k not in obs,'unknown/duplicate observation or revision');require(e not in seen,'duplicate evidence');require(o['observer']==reviewer,'reviewer mismatch');require(o['completed'] is None or type(o['completed']) is bool,'completion must be Boolean or null');require(o['guard'] in ('pass','fail','unknown'),'guard state');obs[k]=o;seen.add(e)
    def count(keys,v):
        vals=[obs.get((k,v),{}).get('completed') for k in keys];lo=sum(x is True for x in vals);return [lo,lo+sum(x is None for x in vals)]
    def summary(keys):
        a=count(keys,base);b=count(keys,cand);return {'denominator':len(keys),'baseline_completed':a,'candidate_completed':b,'gain':[b[0]-a[1],b[1]-a[0]]}
    total=summary(list(cases));groups={g:summary([k for k in cases if cases[k]==g]) for g in sorted(set(cases.values()))}
    protected_cases=d.get('protected_cases',[]);require(isinstance(protected_cases,list) and all(isinstance(k,str) for k in protected_cases) and len(protected_cases)==len(set(protected_cases)) and set(protected_cases)<=set(cases),'protected cases')
    case_gains={k:summary([k])['gain'] for k in sorted(protected_cases)}
    case_regressions=[k for k,g in case_gains.items() if g[1]<0];case_possible=[k for k,g in case_gains.items() if g[0]<0<=g[1]]
    failed=[k for k in cases if obs.get((k,cand),{}).get('guard')=='fail'];unknown=[k for k in cases if obs.get((k,cand),{}).get('guard','unknown')=='unknown'];regressions=[g for g in protected if groups[g]['gain'][1]<0];possible=[g for g in protected if groups[g]['gain'][0]<0<=groups[g]['gain'][1]]
    if failed or regressions or case_regressions:status='PROTECTED_REGRESSION'
    elif total['gain'][1]<threshold:status='TARGET_NOT_MET'
    elif possible or case_possible or unknown or total['gain'][0]<threshold:status='UNRESOLVED'
    else:status='MEETS_DECLARED_REVIEW'
    return {'status':status,'denominator':total['denominator'],'baseline_completed':total['baseline_completed'],'candidate_completed':total['candidate_completed'],'total_gain':total['gain'],'groups':groups,'definite_protected_regressions':regressions,'possible_protected_regressions':possible,'protected_case_gains':case_gains,'definite_protected_case_regressions':case_regressions,'possible_protected_case_regressions':case_possible,'guard_failures':failed,'guard_unknown':unknown,'missing_outcomes':[[k,v] for k in cases for v in (base,cand) if obs.get((k,v),{}).get('completed') is None],'limits':'Sharp count/difference ranges over unconstrained missing binary values in the fixed declared case family. No causal attribution, sampling inference, actual observation authentication, institutional adoption or authorization.'}
if __name__=='__main__':
    try:
        def pairs(p):
            d=dict(p);require(len(d)==len(p),'duplicate JSON key');return d
        with Path(sys.argv[1]).open('rb') as f:b=f.read(4_000_001)
        require(len(b)<=4_000_000,'input too large');print(json.dumps(run(json.loads(b,object_pairs_hook=pairs)),indent=2))
    except (ValueError,KeyError,TypeError,IndexError,OSError) as e:print(json.dumps({'status':'INVALID_INPUT','reason':str(e)}));sys.exit(2)
