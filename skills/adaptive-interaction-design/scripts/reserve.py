"""Two-stage prospective evidence-role planner. Exact finite menu; no acquisition or authority."""
import argparse, hashlib, json
from pathlib import Path

def digest(x):
    return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()).hexdigest()
def need(cond,msg):
    if not cond:raise ValueError(msg)
def text(x):return isinstance(x,str) and bool(x.strip())
def names(v,nonempty=False):
    need(isinstance(v,list) and (not nonempty or bool(v)) and all(map(text,v)) and len(v)==len(set(v)), 'invalid list of unique names')
    return set(v)
def cost(v):need(type(v) is int and v>=0,'invalid cost');return v

def validate(m):
    need(isinstance(m,dict) and type(m.get('schema')) is int and m['schema']==1,'schema')
    need(text(m.get('case_id')) and text(m.get('scope')),'case identity/scope')
    need(m.get('lineage_complete_for_claim') is True and m.get('menus_complete_for_model') is True,'undeclared completeness: hold')
    groups=names(m.get('groups'),True);need(len(groups)<=256,'group limit, not infeasibility')
    need(names(m.get('exposed_groups'))<=groups,'unknown exposed group')
    names(m.get('current_goals'),True)
    p=m.get('panels');need(isinstance(p,dict) and len(p)<=64 and all(text(k) and ':' not in k for k in p),'panel menu or limit')
    for x in p.values():
        need(isinstance(x,dict) and set(x)=={'cost','groups','goals'},'panel contract')
        cost(x['cost']);need(names(x['groups'],True)<=groups,'unknown panel group');names(x['goals'],True)
    need(names(m.get('current_menu'))<=set(p),'unknown current panel')
    worlds=m.get('worlds');need(isinstance(worlds,list) and 0<len(worlds)<=32,'empty worlds or search limit')
    ids=[]
    for w in worlds:
        need(isinstance(w,dict) and set(w)=={'id','observation','development_groups','revision_cost','goals','menu'},'world contract')
        need(text(w['id']) and ':' not in w['id'] and text(w['observation']),'world/observation identity');ids.append(w['id']);cost(w['revision_cost'])
        need(names(w['development_groups'])<=groups,'unknown development group');names(w['goals']);need(names(w['menu'])<=set(p),'unknown future panel')
    need(len(ids)==len(set(ids)),'duplicate world')
    digest(m)

def solve(m,mode):
    p=m['panels']; seen=set(m['exposed_groups']); targets=set(m['current_goals']); cells={}
    for w in m['worlds']:
        key=w['observation'] if mode=='observed' else w['id'] if mode=='revealed' else '*'
        cells.setdefault(key,[]).append(w)
    result={}; blocked={}
    for a in m['current_menu']:
        q=p[a];spent=seen|set(q['groups']);overlap=seen.intersection(q['groups']);missing=targets-set(q['goals'])
        if overlap or missing:
            blocked[a]={'overlap':sorted(overlap),'missing_goals':sorted(missing)};continue
        sub={}
        for key,ws in sorted(cells.items()):
            allowed=set(p); rejects={}
            for w in ws:
                for b in p:
                    e=p[b];common=(spent|set(w['development_groups'])).intersection(e['groups']); absent=set(w['goals'])-set(e['goals'])
                    if b not in w['menu'] or common or absent:
                        allowed.discard(b);rejects[w['id']+':'+b]={'overlap':sorted(common),'missing_goals':sorted(absent),'not_in_menu':b not in w['menu']}
            options=sorted(allowed,key=lambda x:(p[x]['cost'],x));rc=max(w['revision_cost'] for w in ws)
            skip=not any(w['goals'] for w in ws)
            if skip: chosen=None; worst=rc
            elif options:chosen=options[0];worst=rc+p[chosen]['cost']
            else:chosen=None;worst=None
            sub[key]={'worlds':sorted(w['id'] for w in ws),'chosen':chosen,'common_panels':options,'skip_eligible':skip,'worst_remaining_cost':worst,'rejected':rejects}
        future=[v['worst_remaining_cost'] for v in sub.values()];worst=None if any(v is None for v in future) else q['cost']+max(future)
        result[a]={'current_cost':q['cost'],'exposed_after_current':sorted(spent),'worst_cost':worst,'cells':sub}
    best=min((x['worst_cost'] for x in result.values() if x['worst_cost'] is not None),default=None)
    opt=sorted(a for a,x in result.items() if best is not None and x['worst_cost']==best)
    frontier=[]
    for a,x in result.items():
        v=(x['current_cost'],x['worst_cost'])
        if v[1] is None:continue
        if not any(y['worst_cost'] is not None and (y['current_cost'],y['worst_cost'])!=v and y['current_cost']<=v[0] and y['worst_cost']<=v[1] for y in result.values()):frontier.append(a)
    return {'minimum_worst_cost':best,'optimal_first':opt,'pareto_first':sorted(frontier),'first':result,'blocked_current':blocked}

def analyse(m):
    validate(m);obs=solve(m,'observed');now=min((v['current_cost'] for v in obs['first'].values()),default=None)
    return {'schema':1,'case_id':m['case_id'],'model_sha256':digest(m),'scope':m['scope'],'admission':'PLAN_ONLY','external_effects':'NONE','current_only':{'cost':now,'optimal_first':sorted(k for k,v in obs['first'].items() if v['current_cost']==now)},'observed':obs,'blind':solve(m,'blind'),'revealed':solve(m,'revealed')}

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('model',type=Path);p=a.parse_args();print(json.dumps(analyse(json.loads(p.model.read_text())),ensure_ascii=False,indent=2,sort_keys=True))
