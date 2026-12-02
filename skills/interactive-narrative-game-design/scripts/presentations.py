"""Compile authored Boolean story plus monotone disclosed facts into reachable views."""
import hashlib,json
from collections import deque
from exact_io import require,cli
from story import parse,nexts

def digest(d):return hashlib.sha256(json.dumps(d,sort_keys=True,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode()).hexdigest()
def names(xs,universe=None):
    require(isinstance(xs,list) and all(isinstance(x,str) and x.strip() for x in xs) and len(xs)==len(set(xs)),'invalid ID set')
    r=set(xs);require(universe is None or r<=universe,'unknown ID');return r

def compile_views(d):
    require(isinstance(d,dict) and set(d)=={'story','facts','initial_known','variants','choice_requires'},'invalid contract keys')
    flags,nodes,start=parse(d['story']);facts=names(d['facts']);require(len(facts)<=12,'fact count')
    initial=names(d['initial_known'],facts);vs=d['variants'];req=d['choice_requires'];require(isinstance(vs,dict) and set(vs)==set(nodes),'variant scene coverage')
    choices={c['id'] for n in nodes.values() for c in n.get('choices',[])};require(isinstance(req,dict) and set(req)==choices,'choice requirement coverage')
    req={c:names(v,facts) for c,v in req.items()};vids=set()
    for scene,variants in vs.items():
        require(isinstance(variants,list) and 1<=len(variants)<=32,'variant count')
        for v in variants:
            require(isinstance(v,dict) and set(v)=={'id','when','known','unknown','requires','reveals'},'variant fields');i=v['id'];require(isinstance(i,str) and i.strip() and i not in vids,'variant ID');vids.add(i)
            require(isinstance(v['when'],dict) and set(v['when'])<=set(flags) and all(type(x) is bool for x in v['when'].values()),'world guard')
            for k in ['known','unknown','requires','reveals']:names(v[k],facts)
            require(not set(v['known'])&set(v['unknown']),'contradictory knowledge guard')
    revision=digest(d);s0=(start[0],start[1],tuple(sorted(initial)));ids={s0:'v0'};paths={s0:[]};q=deque([s0]);out={}
    def conflict(s,why,**extra):return dict(status='PRESENTATION_CONFLICT',revision=revision,reason=why,scene=s[0],flags=dict(zip(flags,s[1])),known_before=list(s[2]),history=paths[s],**extra)
    while q:
        s=q.popleft();scene,bits,kt=s;k=set(kt);env=dict(zip(flags,bits));matches=[v for v in vs[scene] if all(env[f]==b for f,b in v['when'].items()) and set(v['known'])<=k and not set(v['unknown'])&k]
        if not matches:return conflict(s,'MISSING_VARIANT')
        if len(matches)>1:return conflict(s,'AMBIGUOUS_VARIANT',variants=[v['id'] for v in matches])
        v=matches[0];missing=set(v['requires'])-k
        if missing:return conflict(s,'UNKNOWN_REQUIRED_FACT',missing=sorted(missing),variant=v['id'])
        after=k|set(v['reveals']);ending=nodes[scene].get('ending');links={}
        for c,t in nexts(flags,nodes,(scene,bits)):
            if not req[c['id']]<=after:continue
            ns=(t[0],t[1],tuple(sorted(after)))
            if ns not in ids:
                require(len(ids)<10000,'reachable view limit exceeded');ids[ns]='v'+str(len(ids));paths[ns]=paths[s]+[c['id']];q.append(ns)
            links[c['id']]=ids[ns]
        if ending is None and not links:return conflict(s,'NO_AVAILABLE_CHOICE',variant=v['id'])
        out[ids[s]]=dict(scene=scene,flags=env,variant=v['id'],known_before=list(kt),known_after=sorted(after),reveals=sorted(v['reveals']),choices=links,choice_order=list(links),ending=ending,witness=paths[s])
    indeg={i:0 for i in out}
    for v in out.values():
        for j in v['choices'].values():indeg[j]+=1
    z=deque(i for i,n in indeg.items() if n==0);count=0
    while z:
        i=z.popleft();count+=1
        for j in out[i]['choices'].values():
            indeg[j]-=1
            if indeg[j]==0:z.append(j)
    return dict(status='COMPILED',revision=revision,start='v0',views=out,all_maximal_traces_end=count==len(out),unused_variants=sorted(vids-{v['variant'] for v in out.values()}),limits='Declared monotone disclosure and finite Boolean world only; not prose truth, perception, secrecy or actual playtest.')

def replay(graph,revision,history):
    require(graph['status']=='COMPILED' and graph['revision']==revision,'incompatible story revision');require(isinstance(history,list) and len(history)<=10000 and all(isinstance(i,str) for i in history),'invalid history')
    i=graph['start']
    for c in history:
        require(c in graph['views'][i]['choices'],'unavailable historical choice');i=graph['views'][i]['choices'][c]
    return graph['views'][i]
if __name__=='__main__':cli(compile_views)
