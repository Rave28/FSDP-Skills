"""Finite deterministic target-to-source trace transport and observation-based policy lift."""
from w15_io import cli,keys,arr,obj

def label(x):
    if type(x) is not str or not x or len(x)>100:raise ValueError('invalid label')
    return x

def model(d):
    keys(d,['states','initial']);S=obj(d['states']);I=arr(d['initial'])
    if not 1<=len(S)<=64 or not I or len(set(I))!=len(I) or not set(I)<=S.keys():raise ValueError('states or initial')
    for s,r in S.items():
        label(s);keys(r,['observation','property','actions']);label(r['observation']);label(r['property']);A=obj(r['actions'])
        if len(A)>64:raise ValueError('action count')
        for a,t in A.items():
            label(a)
            if t not in S:raise ValueError('unknown successor')
    return S,I

def solve(d):
    keys(d,['source','target','state_map','action_map']);S,I=model(d['source']);T,J=model(d['target']);m=keys(d['state_map'],T);A=set(a for r in T.values() for a in r['actions']);am=keys(d['action_map'],A)
    if any(s not in S for s in m.values()):raise ValueError('state map codomain')
    if any(a not in {a for r in S.values() for a in r['actions']} for a in am.values()):raise ValueError('action map codomain')
    violations=[];info=[];lifts=[];fail=[]
    for t in J:
        if m[t] not in I:violations.append({'kind':'initial','target':t,'mapped':m[t]})
    for t,r in T.items():
        s=m[t];sr=S[s]
        if r['property']!=sr['property']:violations.append({'kind':'property','target':t,'source':s})
        for a,u in r['actions'].items():
            b=am[a];v=sr['actions'].get(b)
            if v!=m[u]:violations.append({'kind':'transition','target':t,'action':a,'source_next':v,'mapped_target_next':m[u]})
    tg={};sg={}
    for t,r in T.items():tg.setdefault(r['observation'],[]).append(t)
    for s,r in S.items():sg.setdefault(r['observation'],[]).append(s)
    for o,ts in sorted(tg.items()):
        so={S[m[t]]['observation'] for t in ts}
        if len(so)!=1:
            info.append({'target_observation':o,'source_observations':sorted(so),'states':ts});continue
        so=next(iter(so));common=set.intersection(*(set(T[t]['actions']) for t in ts));smenu=set.intersection(*(set(S[s]['actions']) for s in sg[so]))
        for b in sorted(smenu):
            opts=sorted(a for a in common if am[a]==b)
            if opts:lifts.append({'target_observation':o,'source_observation':so,'source_action':b,'target_action':opts[0]})
            else:fail.append({'target_observation':o,'source_action':b,'states':ts,'menus':{t:sorted(T[t]['actions']) for t in ts}})
    exists=all(set.intersection(*(set(S[s]['actions']) for s in ss)) for ss in sg.values())
    return {'trace_transfer':not violations,'source_total_policy_exists':exists,'uniform_lift_certificate':('NO_SOURCE_TOTAL_POLICY' if not exists else 'NOT_CERTIFIED' if violations or info or fail else 'CERTIFIED'),'trace_violations':violations,'observation_collisions':info,'missing_lifts':fail,'lift_table':lifts,'scope':'all declared states; target-to-source deterministic step and property preservation; sufficient uniform action lift for source observation-based memoryless policies legal on entire source observation cell; no liveness, real-world authority or empirical claim'}

if __name__=='__main__':cli(solve)
