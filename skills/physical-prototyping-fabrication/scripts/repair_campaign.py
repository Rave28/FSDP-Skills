#!/usr/bin/env python3
"""Bounded tabletop repair/reinspection policy over declared finite worlds.
One crew, serialized indivisible access recipes, observed spare arrivals, static
serial condition, deterministic declared inspection reports. Never executes repair.
"""
from functools import lru_cache
import re
from exact_io import require, cli
from build_packet import compile_plan, sha
from assembly import run as assembly_run

class SearchLimit(Exception):
    pass

def fields(d, required, optional=()):
    require(type(d) is dict and set(required)<=set(d)<=set(required)|set(optional),'missing or unexpected fields')

def ident(x):
    require(type(x) is str and re.fullmatch(r'[A-Za-z0-9_-]{1,64}',x) is not None,'invalid identifier')
    return x

def integer(x,lo,hi):
    require(type(x) is int and lo<=x<=hi,'invalid integer bound')
    return x

def rows(x,lo,hi):
    require(type(x) is list and lo<=len(x)<=hi,'invalid array bound')
    return x

def unique(x,allowed):
    require(type(x) is list and all(type(i) is str for i in x) and len(set(x))==len(x) and set(x)<=set(allowed),'invalid or repeated reference')
    return tuple(sorted(x))

def keyed(xs,k,lo,hi):
    r={}
    for x in rows(xs,lo,hi):
        v=ident(x[k]);require(v not in r,'duplicate '+k);r[v]=x
    return dict(sorted(r.items()))

def solve(d):
    fields(d,('mode','design','kits','access','spares','worlds','initial_evidence','inspection_ticks','horizon','history','received_now'),('max_states','explore_opportunity'))
    require(type(d.get('explore_opportunity',False)) is bool,'explore_opportunity must be boolean')
    require(d['mode']=='SYNTHETIC_TABLETOP','only declared benign synthetic tabletop scope')
    H=integer(d['horizon'],0,12);inspect_time=integer(d['inspection_ticks'],1,12)
    cap=integer(d.get('max_states',150000),1,250000)
    manifest=compile_plan(d['design']);parts=tuple(sorted(manifest['part_signatures']));checks=manifest['checks']
    require(1<=len(parts)<=8 and 1<=len(checks)<=8,'bounded part/check count')
    require(set(d['design']['goal'])==set(parts),'campaign requires every declared part installed in the common kit')
    kits=keyed(d['kits'],'id',1,3);slots=tuple((k,p) for k in kits for p in parts)
    cids=tuple(k+'/'+c for k in kits for c in sorted(checks));ci={c:i for i,c in enumerate(cids)};si={s:i for i,s in enumerate(slots)}
    installed=[];protected=set();retain={}
    for k,v in kits.items():
        fields(v,('id','installed','protect'));fields(v['installed'],parts)
        installed.extend(ident(v['installed'][p]) for p in parts)
        pc=unique(v['protect'],checks);protected.update(k+'/'+c for c in pc)
        retain[k]=set(p for c in pc for p in checks[c]['depends_on'])
    installed=tuple(installed);require(len(set(installed))==len(installed),'duplicate installed serial')
    spares=keyed(d['spares'],'serial',0,4)
    for s,v in spares.items():
        fields(v,('serial','part','part_signature','kits'));p=v['part'];require(p in parts and v['part_signature']==manifest['part_signatures'][p],'spare incompatible with design part')
        require(bool(unique(v['kits'],kits)),'spare must have offered destinations')
        require(s not in installed,'spare already installed')
    all_serials=set(installed)|set(spares)
    worlds=keyed(d['worlds'],'id',1,16)
    for w,v in worlds.items():
        fields(v,('id','bad_serials','arrivals','inconclusive_checks'))
        unique(v['bad_serials'],all_serials);unique(v['inconclusive_checks'],cids);fields(v['arrivals'],spares)
        for a in v['arrivals'].values():
            if a is not None:integer(a,0,1000)
    access=d['access'];fields(access,('tools','operations','step_ticks'));step_time=integer(access['step_ticks'],1,12)
    ops=keyed(access['operations'],'id',1,120)
    for op in ops.values():
        fields(op,('id','part','kind','present','absent','tools'));require(op['part'] in parts and op['kind'] in ('install','remove'),'invalid access operation')
        a=unique(op['present'],parts);b=unique(op['absent'],parts);require(not set(a)&set(b),'contradictory access guards')
        require(type(op['tools']) is list and len(set(map(ident,op['tools'])))==len(op['tools']),'invalid tool guard')
    tools=rows(access['tools'],0,16);require(len(set(map(ident,tools)))==len(tools),'duplicate tool')
    recipes={}
    # Construct one existing minimum-operation roundtrip per eligible slot.
    # The campaign is exact over these offered recipes, not every conceivable disassembly.
    for k,p in slots:
        if p in retain[k] or not any(v['part']==p and k in v['kits'] for v in spares.values()):continue
        model={'parts':list(parts),'tools':tools,'initial':list(parts),'goal':list(parts),'service':{'remove':p,'retain':sorted(retain[k])},'operations':list(ops.values())}
        r=assembly_run(model)['service_roundtrip']
        if r['status']!='FEASIBLE':continue
        seq=r['operations']; touched=sorted({ops[o]['part'] for o in seq})
        # Only one target removal/install can consume a single spare in this atomic recipe.
        if sum(ops[o]['part']==p and ops[o]['kind']=='remove' for o in seq)!=1 or sum(ops[o]['part']==p and ops[o]['kind']=='install' for o in seq)!=1:continue
        recipes[k+'/'+p]={'operations':seq,'touched_parts':touched,'duration':len(seq)*step_time,'invalidates':[k+'/'+c for c in sorted(checks) if set(touched)&set(checks[c]['depends_on'])]}
        require(not protected.intersection(recipes[k+'/'+p]['invalidates']),'protected check disturbed')
    def binding(ins,epochs,k,c):
        deps=checks[c]['depends_on']
        return sha({'signature':checks[c]['signature'],'serials':{p:ins[si[k,p]] for p in deps},'epochs':{p:epochs[si[k,p]] for p in deps}})
    def report(s,cid,w):
        _,ins,_,_,_=s;k,c=cid.split('/')
        if cid in worlds[w]['inconclusive_checks']:return 'INCONCLUSIVE'
        return 'FAIL' if any(ins[si[k,p]] in worlds[w]['bad_serials'] for p in checks[c]['depends_on']) else 'PASS'
    epochs=(0,)*len(slots);status=['UNTESTED']*len(cids);ws=tuple(worlds);eids=set();seen=set()
    for e in rows(d['initial_evidence'],0,len(cids)):
        fields(e,('id','kit','check','binding','result','source'));eid=ident(e['id']);cid=e['kit']+'/'+e['check']
        require(eid not in eids and cid in ci and cid not in seen,'duplicate or unknown initial evidence')
        require(type(e['source']) is str and bool(e['source'].strip()) and e['result'] in ('PASS','FAIL'),'initial evidence status/provenance')
        require(e['binding']==binding(installed,epochs,e['kit'],e['check']),'initial configuration mismatch')
        status[ci[cid]]=e['result'];eids.add(eid);seen.add(cid)
        # An observed, supplied initial result constrains compatible worlds.
        ws=tuple(w for w in ws if report((0,installed,frozenset(),tuple(status),epochs),cid,w)==e['result'])
    require(bool(ws),'initial evidence inconsistent with all offered worlds')
    require(all(status[ci[c]]=='PASS' for c in protected),'protected check lacks admitted initial pass')
    state=(0,installed,frozenset(),tuple(status),epochs)
    def received(t,w):return tuple(s for s in spares if worlds[w]['arrivals'][s] is not None and worlds[w]['arrivals'][s]<=t)
    def groups(t,ws):
        g={}
        for w in ws:g.setdefault(received(t,w),[]).append(w)
        return [(k,tuple(g[k])) for k in sorted(g)]
    def ready(s):return [k for k in kits if all(s[3][ci[k+'/'+c]]=='PASS' for c in checks)]
    def snapshot(s,rec):
        t,ins,used,st,epochs=s
        return {'tick':t,'installed':{k:{p:ins[si[k,p]] for p in parts} for k in kits},'disturbance_epochs':{k:{p:epochs[si[k,p]] for p in parts} for k in kits},'checks':dict(zip(cids,st)),'check_bindings':{cid:binding(ins,epochs,*cid.split('/')) for cid in cids},'ready_kits':ready(s),'consumed_spares':sorted(used),'received_spares':None if rec is None else list(rec),'available_spares':None if rec is None else sorted(set(rec)-used)}
    def choices(s,ws,rec,deadline):
        t,ins,used,st,epochs=s
        if t+inspect_time<=deadline:
            for cid in cids:
                if st[ci[cid]]!='UNTESTED':continue
                by={}
                for w in ws:by.setdefault(report(s,cid,w),[]).append(w)
                branches=[]
                for result,subset in sorted(by.items()):
                    v=list(st);v[ci[cid]]=result;branches.append((result,(t+inspect_time,ins,used,tuple(v),epochs),tuple(subset)))
                yield 'inspect/'+cid,branches
        for slot,r in recipes.items():
            if t+r['duration']>deadline:continue
            k,p=slot.split('/')
            for spare in sorted(set(rec)-used):
                v=spares[spare]
                if v['part']!=p or k not in v['kits']:continue
                new=list(ins);new[si[k,p]]=spare;ev=list(st);ep=list(epochs)
                for part in r['touched_parts']:ep[si[k,part]]+=1
                for cid in r['invalidates']:ev[ci[cid]]='UNTESTED'
                yield 'replace/'+slot+'/'+spare,[(None,(t+r['duration'],tuple(new),used|{spare},tuple(ev),tuple(ep)),ws)]
        if t<deadline:yield 'wait',[(None,(t+1,ins,used,st,epochs),ws)]
    # Replay a supplied completed prefix; do not plan from old proposals.
    hist=rows(d['history'],0,12);history_records=[]
    for event in hist:
        fields(event,('received','action','report'));rec=unique(event['received'],spares)
        ws=tuple(w for w in ws if received(state[0],w)==rec);require(bool(ws),'stock history inconsistent with all offered worlds')
        require(type(event['action']) is str,'invalid action')
        match=next((b for a,b in choices(state,ws,rec,H) if a==event['action']),None)
        require(match is not None,'history action not feasible at observed state')
        found=next(((s,ww) for res,s,ww in match if res==event['report']),None)
        require(found is not None,'history report inconsistent with all offered worlds')
        history_records.append({'before':snapshot(state,rec),'event':event});state,ws=found
    current=d['received_now'];require(not hist or current is not None,'replan requires current received stock observation')
    if current is not None:
        current=unique(current,spares);ws=tuple(w for w in ws if received(state[0],w)==current);require(bool(ws),'current stock inconsistent with all offered worlds')
    else:
        gs=groups(state[0],ws);current=gs[0][0] if len(gs)==1 else None
    explored=0
    @lru_cache(None)
    def can(k,deadline,s,ww):
        nonlocal explored
        explored+=1
        if explored>cap:raise SearchLimit
        if len(ready(s))>=k:return True
        if s[0]>=deadline:return False
        gs=groups(s[0],ww)
        if len(gs)>1:return all(can(k,deadline,s,w) for _,w in gs)
        return any(all(can(k,deadline,n,w) for _,n,w in branches) for _,branches in choices(s,ww,gs[0][0],deadline))
    def tree(k,deadline,s,ww):
        gs=groups(s[0],ww)
        if len(gs)>1:
            return {'tick':s[0],'action':'observe-stock','branches':[{'received':list(rec),'next':tree(k,deadline,s,w)} for rec,w in gs]}
        rec=gs[0][0];v=snapshot(s,rec)
        if len(ready(s))>=k:return dict(v,action='stop',compatible_worlds=list(ww))
        for a,br in choices(s,ww,rec,deadline):
            if all(can(k,deadline,n,w) for _,n,w in br):
                return dict(v,action=a,branches=[{'report':res,'next':tree(k,deadline,n,w)} for res,n,w in br])
        raise AssertionError('policy reconstruction failed')
    base={'input_sha256':sha(d),'design_sha256':manifest['design_sha256'],'state_now':snapshot(state,current),'compatible_worlds':list(ws),'recipes':recipes,'completed_history':history_records,'scope':'Exact finite offered repair recipes and declared stationary report/arrival worlds only; no physical validation or action authorization. Future policy is conditional, not executed.','authority':'NOT_GRANTED'}
    try:
        k=next(k for k in range(len(kits),-1,-1) if can(k,H,state,ws))
        finish=next(t for t in range(state[0],H+1) if can(k,t,state,ws))
        p=tree(k,finish,state,ws)
    except SearchLimit:return dict(base,status='SEARCH_LIMIT',states_examined=explored-1)
    result=dict(base,status='EXACT_DECLARED_MENU',guaranteed_ready=k,earliest_finish_tick=finish,policy=p,states_examined=explored)
    if not d.get('explore_opportunity',False):return result
    # Secondary, separately offered objective: maximize the best realized
    # verified readiness while respecting the same terminal floor in EVERY world.
    # Do not treat a world count as a probability or sacrifice the guaranteed floor.
    extra=0
    @lru_cache(None)
    def potential(s,ww):
        nonlocal extra
        extra+=1
        if extra>cap:raise SearchLimit
        if not can(k,H,s,ww):return -1
        gs=groups(s[0],ww)
        if len(gs)>1:return max(potential(s,w) for _,w in gs)
        n=len(ready(s));best=n if n>=k else -1
        if best==len(kits):return best
        for _,branches in choices(s,ww,gs[0][0],H):
            if all(can(k,H,v,w) for _,v,w in branches):
                best=max(best,max(potential(v,w) for _,v,w in branches))
                if best==len(kits):break
        return best
    def alternate(s,ww):
        gs=groups(s[0],ww)
        if len(gs)>1:return {'tick':s[0],'action':'observe-stock','branches':[{'received':list(rec),'next':alternate(s,w)} for rec,w in gs]}
        rec=gs[0][0];v=snapshot(s,rec);best=potential(s,ww)
        if len(ready(s))>=k and len(ready(s))==best:return dict(v,action='stop',compatible_worlds=list(ww))
        for a,br in choices(s,ww,rec,H):
            if all(can(k,H,n,w) for _,n,w in br) and max(potential(n,w) for _,n,w in br)==best:
                return dict(v,action=a,branches=[{'report':rep,'next':alternate(n,w)} for rep,n,w in br])
        raise AssertionError('opportunity reconstruction failed')
    def best_leaf(t):
        if t['action']=='stop':return len(t['ready_kits'])
        return max(best_leaf(b['next']) for b in t['branches'])
    try:
        attainable=potential(state,ws)
        if attainable>best_leaf(p):
            result['opportunity']={'status':'EXACT_ALTERNATIVE','guaranteed_ready':k,'possible_ready':attainable,'deadline':H,'policy':alternate(state,ws),'scope':'Same guaranteed terminal floor; maximum achievable best-world readiness. Not an expected-value or earliest-completion claim.'}
        else:result['opportunity']={'status':'NO_ADDITIONAL_READINESS_FOUND','possible_ready':attainable}
    except SearchLimit:result['opportunity']={'status':'SEARCH_LIMIT','scope':'Secondary objective unresolved; original guarantee retained.'}
    result['opportunity']['states_examined']=extra
    return result

if __name__=='__main__':cli(solve)
