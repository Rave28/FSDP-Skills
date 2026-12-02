from collections import deque
from exact_io import *

def parse(d):
    flags=d['flags']; nodes=d['nodes']; start=d['start']
    require(isinstance(flags,list) and len(flags)<=10 and all(isinstance(x,str) and x for x in flags) and len(set(flags))==len(flags),'flags')
    require(isinstance(nodes,dict) and 1<=len(nodes)<=80 and start in nodes,'nodes/start')
    ids=set(); f=set(flags)
    def vals(m):
        require(isinstance(m,dict) and set(m)<=f and all(type(v) is bool for v in m.values()),'boolean flag map')
    vals(d.get('initial',{}))
    for k,node in nodes.items():
        require(isinstance(node['text'],str) and node['text'].strip(),'scene text')
        choices=node.get('choices',[]); end=node.get('ending')
        require(isinstance(choices,list) and len(choices)<=12,'choice count')
        require(end is None or (isinstance(end,str) and end and not choices),'ending with choices')
        for c in choices:
            require(isinstance(c['id'],str) and c['id'] and c['id'] not in ids,'unique choice id'); ids.add(c['id'])
            require(isinstance(c['label'],str) and c['label'].strip() and c['to'] in nodes,'choice label/target')
            vals(c.get('when',{})); vals(c.get('set',{}))
    return flags,nodes,(start,tuple(d.get('initial',{}).get(f,False) for f in flags))

def nexts(flags,nodes,state):
    k,v=state; env=dict(zip(flags,v)); out=[]
    for c in nodes[k].get('choices',[]):
        if all(env[f]==b for f,b in c.get('when',{}).items()):
            nv=env|c.get('set',{}); out.append((c,(c['to'],tuple(nv[f] for f in flags))))
    return out

def audit(d):
    flags,nodes,start=parse(d); q=deque([start]); paths={start:[]}; adj={}; ends={}; dead=[]
    while q:
        s=q.popleft(); ns=nexts(flags,nodes,s); adj[s]=ns
        if 'ending' in nodes[s[0]] and nodes[s[0]]['ending'] is not None:
            ends[s]=nodes[s[0]]['ending']
        elif not ns: dead.append(s)
        for c,t in ns:
            if t not in paths:
                paths[t]=paths[s]+[c['id']]; q.append(t)
        require(len(paths)<=10000,'reachable state limit exceeded')
    # Fixed point: terminal signatures reachable from each state; cycles retain existential semantics.
    reach={s:({ends[s]} if s in ends else set()) for s in paths}
    change=True
    while change:
        change=False
        for s,ns in adj.items():
            before=len(reach[s]); reach[s].update(*(reach[t] for _,t in ns)); change |= len(reach[s])!=before
    influence=[]
    for s,ns in adj.items():
        for i,(c,t) in enumerate(ns):
            for e,u in ns[i+1:]:
                if reach[t]!=reach[u]: influence.append({'scene':s[0],'history':paths[s],'choices':[c['id'],e['id']],'reachable_endings':[sorted(reach[t]),sorted(reach[u])]})
    # Kahn's algorithm: any cycle in reachable graph permits an infinite choice trace.
    indeg={s:0 for s in adj}
    for ns in adj.values():
        for _,t in ns: indeg[t]+=1
    z=deque(s for s,v in indeg.items() if v==0); removed=0
    while z:
        s=z.popleft(); removed+=1
        for _,t in adj[s]:
            indeg[t]-=1
            if indeg[t]==0: z.append(t)
    return {'reachable_states':len(paths),'ending_witnesses':{e:min((paths[s] for s,v in ends.items() if v==e),key=lambda x:(len(x),x)) for e in sorted(set(ends.values()))},'unreachable_scenes':sorted(set(nodes)-{s[0] for s in paths}),'nonterminal_dead_ends':[{'scene':s[0],'history':paths[s]} for s in dead],'states_without_ending_route':sum(not v for v in reach.values()),'reachable_cycle':removed<len(adj),'all_maximal_traces_end':not dead and removed==len(adj),'choice_ending_contrasts':influence}

def play(d):
    f,n,s=parse(d)
    for _ in range(200):
        print('\n'+n[s[0]]['text'])
        if n[s[0]].get('ending') is not None: print('Ending: '+n[s[0]]['ending']); return
        ns=nexts(f,n,s)
        if not ns: print('No available choices.'); return
        for i,(c,_) in enumerate(ns,1): print(f'{i}. {c["label"]}')
        while True:
            try: choice=input('Choose (q to quit): ').strip()
            except EOFError: return
            if choice=='q': return
            if choice.isdigit() and 1<=int(choice)<=len(ns): s=ns[int(choice)-1][1]; break
    print('Play session step limit reached; story may continue.')
if __name__=='__main__':
    if len(sys.argv)==3 and sys.argv[2]=='--play': play(load(sys.argv[1]))
    else: cli(audit)
