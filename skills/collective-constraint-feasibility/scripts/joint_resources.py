"""Exact finite simultaneous-resource assignment and authorized additive repair menu."""
from functools import lru_cache
from itertools import combinations
from pathlib import Path
import json,sys
from repair_cuts import fingerprint,require,integer,identifier,distinct_ids,unique_pairs

class Limit(Exception):pass

def prepare(d):
    required={'resources','tasks','actions'}; optional={'requires','forbidden_pairs','max_transitions'}
    require(type(d) is dict and required<=set(d)<=required|optional,'model fields')
    res=d['resources'];require(type(res) is dict and 1<=len(res)<=12 and all(identifier(k) and integer(v) for k,v in res.items()),'resources')
    names=tuple(sorted(res));base=tuple(res[k] for k in names)
    def vec(v):
        require(type(v) is dict and set(v)<=set(names) and all(integer(x) for x in v.values()),'resource vector')
        return tuple(v.get(k,0) for k in names)
    ts=d['tasks'];require(type(ts) is list and 1<=len(ts)<=24,'task count')
    tasks=[]
    for t in ts:
        require(type(t) is dict and set(t)=={'id','options'} and identifier(t['id']),'task fields')
        opts=t['options'];require(type(opts) is list and 1<=len(opts)<=16,'options')
        parsed=[]
        for o in opts:
            require(type(o) is dict and set(o)=={'id','use'} and identifier(o['id']),'option fields');parsed.append((o['id'],vec(o['use'])))
        require(distinct_ids([a for a,_ in parsed]),'duplicate option IDs');tasks.append((t['id'],parsed))
    require(distinct_ids([t for t,_ in tasks]),'duplicate tasks')
    ac=d['actions'];require(type(ac) is list and len(ac)<=12,'action count');actions=[]
    for a in ac:
        require(type(a) is dict and set(a)=={'id','weight','increments'} and identifier(a['id']) and integer(a['weight'],1),'action fields');actions.append((a['id'],a['weight'],vec(a['increments'])))
    ids=[a[0] for a in actions];require(distinct_ids(ids),'duplicate action IDs')
    for k in ('requires','forbidden_pairs'):
        p=d.get(k,[]);require(type(p) is list and len(p)<=144 and all(distinct_ids(x) and len(x)==2 and set(x)<=set(ids) for x in p),'invalid '+k)
    limit=d.get('max_transitions',250000);require(integer(limit,1) and limit<=1000000,'transition limit')
    return names,base,tasks,actions,limit

def solve(d):
    names,base,tasks,actions,limit=prepare(d);n=len(names);evaluated=0;failed=[];baseline=None
    choices=[]
    for k in range(len(actions)+1):
        for sel in combinations(actions,k):
            ids={a[0] for a in sel}
            if any(set(p)<=ids for p in d.get('forbidden_pairs',[])) or any(a in ids and b not in ids for a,b in d.get('requires',[])):continue
            choices.append((sum(a[1] for a in sel),tuple(sorted(ids)),sel))
    choices.sort(key=lambda a:a[:2])
    @lru_cache(None)
    def assign(i,remaining):
        nonlocal evaluated
        if i==len(tasks):return ()
        for oid,use in tasks[i][1]:
            if evaluated>=limit:raise Limit
            evaluated+=1
            if any(a>b for a,b in zip(use,remaining)):continue
            child=assign(i+1,tuple(b-a for a,b in zip(use,remaining)))
            if child is not None:return (oid,)+child
        return None
    scope='Finite tasks; exactly one option each, simultaneous nonnegative integer resource use, additive permitted capacity actions; no unmodeled sequencing or physical authorization.'
    try:
        for cost,ids,sel in choices:
            caps=tuple(base[i]+sum(a[2][i] for a in sel) for i in range(n)); witness=assign(0,caps)
            if not ids:baseline=witness is not None
            if witness is None:failed.append({'selected':ids,'weight':cost,'capacities':dict(zip(names,caps))});continue
            used=[sum(next(u for o,u in task[1] if o==oid)[i] for task,oid in zip(tasks,witness)) for i in range(n)]
            assert all(u<=c for u,c in zip(used,caps))
            return {'status':'OPTIMAL_IN_MENU','model_sha256':fingerprint(d),'objective':cost,'selected':list(ids),'assignment':dict(zip((t[0] for t in tasks),witness)),'capacities':dict(zip(names,caps)),'resource_use':dict(zip(names,used)),'baseline_feasible':baseline,'excluded_lower_weight_or_earlier_plans':failed,'evaluated_transitions':evaluated,'scope':scope}
    except Limit:return {'status':'SEARCH_LIMIT','evaluated_transitions':evaluated,'scope':'Unresolved, not infeasibility.'}
    return {'status':'INFEASIBLE_IN_MENU','model_sha256':fingerprint(d),'baseline_feasible':baseline,'failed_plans':failed,'evaluated_transitions':evaluated,'scope':scope}

if __name__=='__main__':
    try:
        require(len(sys.argv)==2,'usage: joint_resources.py MODEL.json');p=Path(sys.argv[1]);require(p.stat().st_size<=1000000,'size limit');d=json.loads(p.read_text(),object_pairs_hook=unique_pairs,parse_constant=lambda _:(_ for _ in ()).throw(ValueError('nonfinite JSON')));print(json.dumps(solve(d),indent=2,sort_keys=True))
    except (ValueError,TypeError,KeyError,OSError) as e:print(json.dumps({'status':'INVALID_INPUT','reason':str(e)}),file=sys.stderr);sys.exit(2)
