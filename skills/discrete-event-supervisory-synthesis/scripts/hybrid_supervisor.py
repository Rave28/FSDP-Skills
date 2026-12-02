"""Sound finite-horizon reach-avoid synthesis on scalar hybrid interval cells."""
from exact_io import arr,keys,integer,obj,vec,q,cli

def interval(t):
    a,b=vec(t,2)
    if a>b:raise ValueError('reversed interval')
    return a,b
def within(a,b):return b[0]<=a[0]<=a[1]<=b[1]
def intersect(a,b):return a[0]<=b[1] and b[0]<=a[1]
def run(d):
    keys(d,['modes','actions','initial','horizon']);H=integer(d['horizon'],0,100);raw=obj(d['modes']);integer(len(raw),1,12)
    modes={};cells={};terminal=set()
    for mode,m in raw.items():
        if not mode or ':' in mode or len(mode)>40:raise ValueError('invalid mode name')
        keys(m,['breakpoints','safe'],['goal']);p=vec(m['breakpoints']);integer(len(p),2,65)
        if any(a>=b for a,b in zip(p,p[1:])):raise ValueError('strictly increasing breakpoints required')
        safe=interval(m['safe']);domain=(p[0],p[-1]);goal=interval(m['goal']) if 'goal' in m else None
        if not within(safe,domain) or goal is not None and not within(goal,safe):raise ValueError('safe/goal domain mismatch')
        ms=[]
        for i,(a,b) in enumerate(zip(p,p[1:])):
            id=f'{mode}:{i}';C=(a,b);cells[id]=(mode,C);ms.append(id)
            if goal is not None and within(C,goal):terminal.add(id)
        modes[mode]=(domain,safe,ms)
    actions={m:[] for m in modes};seen=set()
    integer(len(arr(d['actions'])),0,128)
    for a in arr(d['actions']):
        keys(a,['name','mode','guard','outcomes']);name=a['name'];m=a['mode']
        if type(name)!=str or not name or len(name)>80 or name in seen or m not in modes:raise ValueError('invalid action')
        seen.add(name);guard=interval(a['guard']);out=[]
        if not within(guard,modes[m][0]):raise ValueError('guard outside mode domain')
        for t in arr(a['outcomes']):
            keys(t,['kind','to','a','b','disturbance']);k=t['kind'];dest=t['to'];s=q(t['a']);b=q(t['b']);w=interval(t['disturbance'])
            if dest not in modes or k not in ('flow','jump') or k=='flow' and (dest!=m or s!=1):raise ValueError('flow must be constant-rate unit step in same mode')
            out.append((k,dest,s,b,w))
        integer(len(out),1,16);actions[m].append((name,guard,out))
    safe_cells={id for id,(m,C) in cells.items() if within(C,modes[m][1])};trans={};rejected={}
    for id in sorted(safe_cells):
        m,C=cells[id];trans[id]={}
        for name,g,out in actions[m]:
            if not within(C,g):continue
            targets=set();witness=[];reason=None
            for k,dest,a,b,w in out:
                ends=[a*C[0],a*C[1]];image=(min(ends)+b+w[0],max(ends)+b+w[1])
                # For a unit-time constant rate flow, segment endpoints suffice for convex safe interval.
                if not within(image,modes[dest][1]):reason='unsafe image';break
                ids=[s for s in modes[dest][2] if intersect(image,cells[s][1])]
                if not ids or not set(ids)<=safe_cells:reason='image touches non-certified cell';break
                targets.update(ids);witness.append({'kind':k,'to':dest,'image':image,'successors':ids})
            if reason:rejected.setdefault(id,{})[name]=reason
            else:trans[id][name]={'successors':sorted(targets),'outcomes':witness}
    rank={s:0 for s in terminal};policy={}
    for t in range(1,H+1):
        add={}
        for s in sorted(safe_cells-set(rank)):
            opts=[(a,v) for a,v in sorted(trans[s].items()) if set(v['successors'])<=rank.keys()]
            if opts:add[s]=opts[0]
        if not add:break
        for s,(a,v) in add.items():rank[s]=t;policy[s]={'action':a,**v}
    init=d['initial'];keys(init,['mode','interval']);m=init['mode'];I=interval(init['interval'])
    if m not in modes or not within(I,modes[m][0]):raise ValueError('initial outside domain')
    initial=[s for s in modes[m][2] if intersect(I,cells[s][1])];ok=all(s in rank for s in initial)
    return {'status':'CERTIFIED_REACH_AVOID' if ok else 'NOT_CERTIFIED_ON_PARTITION','initial_cells':initial,'initial_worst_steps':max(rank[s] for s in initial) if ok else None,'ranks':rank,'policy':policy,'terminal_cells':sorted(terminal),'cells':{s:{'mode':m,'interval':C} for s,(m,C) in cells.items()},'rejected_actions':rejected,'scope':'full cell observation; all listed nondeterministic outcomes and independent bounded disturbances; jumps at decision epochs; constant-rate flows over unit duration; touching cells conservatively included; negative not impossibility of concrete policy'}
if __name__=='__main__':cli(run)
