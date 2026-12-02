"""Synthetic signed-actuation example; exact interface composition, not plant evidence."""
from pathlib import Path
import sys, json, unittest
import sympy as s
HERE=Path(__file__).resolve();ROOT=HERE.parents[2]/'skills' if (HERE.parents[2]/'skills').is_dir() else HERE.parents[1]/'selected'
for n in ['active-behavior-model-learning','dynamical-stability-and-reachability','feedback-control-synthesis','discrete-event-supervisory-synthesis']:
    sys.path.insert(0,str(ROOT/n/'scripts'))
from adaptive_diagnosis import solve as diagnose
from control import run as control
from stability import solve as stability
from supervisor import run as supervise


def composition():
    # Scalar plant x+=x+b*u with b=+1 or -1. A perfect, non-actuating
    # mode probe is an explicit synthetic premise, not a hardware design.
    gains={}
    for b in (1,-1):
        r=control(dict(A=[[1]],B=[b],C=[1],poles=['1/2'],observer_poles=['1/4']))
        gains[b]=r['state_feedback'][0]
        assert gains[b]==s.Rational(b,2)
    maps={(b,k):1-b*gains[k] for b in gains for k in gains}
    checks={}
    for (b,k),a in maps.items():
        r=stability(dict(mode='periodic',matrices=[[[str(a)]]],word=[0]))
        assert r['status']==('STRICTLY_STABLE' if b==k else 'SPECTRAL_RADIUS_GT_ONE')
        checks[f'{b}:{k}']={'closed_loop':str(a),'status':r['status']}
    # Full observation supervisor: choose gain sign conditional on hidden mode.
    plant=dict(mode='nonblocking',states=['start','plus','minus','done','bad'],initial='start',marked=['done'],forbidden=['bad'],events=['arrive+','arrive-','gain+','gain-','retry'],uncontrollable=['arrive+','arrive-','retry'],transitions=[['start','arrive+','plus'],['start','arrive-','minus'],['plus','gain+','done'],['plus','gain-','bad'],['minus','gain+','bad'],['minus','gain-','done'],['plus','retry','plus'],['minus','retry','minus']],observations={'start':'start','plus':'unknown','minus':'unknown','done':'done','bad':'bad'})
    r=supervise(plant);assert r['status']=='MAXIMAL_NONBLOCKING'
    assert set(r['enabled']['plus'])=={'gain+','retry'} and set(r['enabled']['minus'])=={'gain-','retry'}
    assert not r['observation_audit']['implementable_as_memoryless_observation_map']
    plant['mode']='termination';t=supervise(plant);assert t['status']=='NO_SURE_TERMINATING_POLICY'
    # Probe output supplies the missing mode distinction. Gain commands are
    # not admitted during diagnosis; the synthetic probe leaves mode unchanged.
    problem=dict(model=dict(alphabet=['probe'],initial=0,transitions=[[[0,'plus']],[[1,'minus']]]),initial_states=[0,1],allowed_actions=[['probe'],['probe']],target='initial_state')
    q=diagnose(problem);assert q['status']=='EXACT_MINIMUM_ADAPTIVE_DEPTH' and q['minimum_worst_case_steps']==1
    assert {y:q['nodes'][j]['target_value'] for y,j in q['nodes'][0]['successors'].items()}=={'plus':0,'minus':1}
    problem['allowed_actions']=[[],[]];n=diagnose(problem);assert n['status']=='NO_FINITE_ADAPTIVE_POLICY'
    # Each sampled closed-loop is stable only for the correct action sign.
    # The retry obstruction remains even when observation is repaired.
    return {'scope':'Synthetic complete finite mode model and exact scalar plant; perfect non-actuating probe and exact state for gain-law interpretation are explicit premises; no physical sensor, timing or safety claim.', 'gains':{str(k):str(v) for k,v in gains.items()},'changed_action_maps':checks,'supervisory_status':r['status'],'memoryless_observation_audit':r['observation_audit'],'termination_with_uncontrollable_retry':t['status'],'probe':{'status':q['status'],'depth':q['minimum_worst_case_steps'],'witness':q['nodes']},'without_probe':n['status']}


if __name__=='__main__':
    print(json.dumps(composition(),indent=2,sort_keys=True))
