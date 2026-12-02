"""Synthetic ecology evidence obligations; no actual field evidence or intervention authority."""
from pathlib import Path
import sys,json
from fractions import Fraction as F
HERE=Path(__file__).resolve();ROOT=HERE.parents[2]/'skills' if (HERE.parents[2]/'skills').is_dir() else HERE.parents[1]/'selected'
for n in ['ecological-intervention-design','biological-population-mechanisms','geospatial-spatiotemporal-reasoning','reaction-network-reasoning']:
    sys.path.insert(0,str(ROOT/n/'scripts'))
from monitoring_alternatives import evaluate
from field_coverage import audit
from constrained_menu import solve as census
from timed_response import solve as transport
from bounded_flux import solve as flux


def composition():
    # The original synthetic garden fixture has two distinct obligations: fixed-point target and direct visit.
    x=json.loads((ROOT/'ecological-intervention-design/examples/monitoring-alternatives.json').read_text())
    spatial=audit(x['plan'],x['records'],x['cutoff']);assert spatial==x['coverage_receipt']
    x['coverage_receipt']=spatial;eco=evaluate(x)
    assert eco['authority']=='NOT_GRANTED' and eco['review']=='FURTHER_EVIDENCE_REQUIRED'
    assert eco['plans'][0]['options']==['measure-C'] and 'visit:visit-B' in eco['plans'][0]['uncovered']
    assert eco['targets'][1]['guard_status']=='NO_ADMITTED_EVIDENCE' and 'target:B' not in eco['satisfied_obligations']
    # Independent modeled mechanisms for prospective ecological monitoring. The stock target is extensive,
    # not the point-level mm target above; no transfer between supports is asserted.
    d=dict(mode='census',fertility_max=0,observations=[],target=[1,0,0,0],menu=[dict(id='mixed-juvenile',initial=[1,1],channel='juvenile')])
    c=census(d);assert c['selected']==['mixed-juvenile'] and c['future_weights']==[1] and c['known_offset']==0
    d['fertility_max']=1;bad=census(d);assert bad['status']=='NO_SUFFICIENT_OFFERED_MENU'
    q=dict(model=dict(retention=[['1/2',0],['1/2','1/2']],export=[0,'1/2'],loss=[0,0],steps=3,sources=[dict(step=0,node=0),dict(step=0,node=1)],nominal=[4,4],target=dict(kind='stock',step=2,node=0)),cutoff_slot=1,menu=[dict(id='export0',readout=dict(kind='export',step=0),available_slot=1),dict(id='export1',readout=dict(kind='export',step=1),available_slot=2),dict(id='local-late',readout=dict(kind='stock',step=2,node=0),available_slot=3)])
    early=transport(q);assert early['status']=='NO_TIMELY_SUFFICIENT_MENU'
    assert min(early['rival_targets'])<1<max(early['rival_targets'])
    q['cutoff_slot']=2;later=transport(q);assert later['selected']==['export0','export1'] and later['decoder']==[F(-1,2),1]
    assert later['nominal_target']==1
    f=dict(S=[[-1,1],[1,-1]],balance=[0,0],upper=[5,3],target=[1,1]);gross=flux(f)
    assert gross['range']==['0','6'];f.update(measurements=[[1,0]],values=[2]);measured=flux(f);assert measured['range']==['4','4']
    return {'scope':'Synthetic conditional evidence architecture; original garden fixture and three distinct modeled channels. No equivalence between stock and point support, actual observations, biological preparation, field kinetics, or intervention authority.', 'ecological':{'recomputed_spatial_receipt_exact':True,'review':eco['review'],'offered_replacement':eco['plans'][0]['options'],'uncovered':eco['plans'][0]['uncovered'],'target_B_actual_guard':eco['targets'][1]['guard_status'],'authority':eco['authority']},'population':{'with_fertility_cap':c['selected'],'without_cap':bad['status'],'rival_rates':bad['rival_rates']},'transport':{'cutoff_1':early['status'],'rival_targets':early['rival_targets'],'cutoff_2':later['selected'],'decoder':later['decoder'],'nominal_target':later['nominal_target']},'reaction':{'net_zero_gross_range':gross['range'],'additional_forward_readout_range':measured['range']}}

if __name__=='__main__':print(json.dumps(composition(),default=str,indent=2,sort_keys=True))
