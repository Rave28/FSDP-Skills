"""Exact static common-flow design under an explicit outage observation partition."""
from copy import deepcopy
from network import solve as full_solve
from exact_io import cli,keys,obj

def solve(d):
    keys(d,['nodes','source','sink','edges','scenarios','upgrades','max_upgrades','target','observation'])
    observation=obj(d['observation']);scenarios=obj(d['scenarios'])
    if set(observation)!=set(scenarios) or any(type(v) is not str or not v or len(v)>128 for v in observation.values()):raise ValueError('observation must assign one declared label to every scenario')
    base={k:v for k,v in d.items() if k!='observation'}
    full=full_solve(base) # validate original scenarios, even when partitioning might hide duplicates
    if full['status']=='SEARCH_LIMIT':return {'status':'SEARCH_LIMIT','full':full,'scope':'full-information comparator unresolved'}
    classes={}
    for s,label in sorted(observation.items()):classes.setdefault(label,[]).append(s)
    union={lab:sorted(set().union(*(set(scenarios[s]) for s in members))) for lab,members in classes.items()}
    coarse=deepcopy(base);coarse['scenarios']=union;partial=full_solve(coarse)
    if partial['status']=='SEARCH_LIMIT':return {'status':'SEARCH_LIMIT','full':full,'partial':partial}
    assert partial['best']['worst_flow']<=full['best']['worst_flow']
    return {'status':'INFORMATION_CONDITIONED_DESIGN','observation_classes':classes,'class_failed_edge_unions':union,'partial':partial,'full':full,'maximum_service_information_gap':full['best']['worst_flow']-partial['best']['worst_flow'],'scope':'One fixed edge-flow vector for each observed label, common pre-failure upgrades; every member shares edgewise minimum capacity. Exact static single commodity; no probabilities or real outage forecasts.'}

if __name__=='__main__':cli(solve)
