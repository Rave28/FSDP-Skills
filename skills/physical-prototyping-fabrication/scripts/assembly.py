from collections import deque
from exact_io import *

def run(d):
    parts=d['parts']; tools=d['tools']; ops=d['operations']; initial=d['initial']; goal=d['goal']; service=d['service']
    require(isinstance(parts,list) and 1<=len(parts)<=14 and len(set(parts))==len(parts) and all(isinstance(p,str) and p for p in parts),'parts')
    require(isinstance(tools,list) and len(set(tools))==len(tools) and all(isinstance(t,str) for t in tools),'tools'); P=set(parts); T=set(tools)
    def pset(v):
        require(isinstance(v,list) and len(set(v))==len(v) and set(v)<=P,'part list'); return frozenset(v)
    start=pset(initial); target=pset(goal); retained=pset(service['retain']); remove=service['remove']; require(remove in target and remove not in retained and retained<=target,'service contract')
    require(isinstance(ops,list) and 1<=len(ops)<=120,'operation count'); seen=set(); parsed=[]
    for o in ops:
        i=o['id']; p=o['part']; kind=o['kind']; require(isinstance(i,str) and i and i not in seen and p in P and kind in ['install','remove'],'operation'); seen.add(i)
        present=pset(o.get('present',[])); absent=pset(o.get('absent',[])); require(not present&absent,'contradictory guards')
        need=o.get('tools',[]); require(isinstance(need,list) and all(isinstance(t,str) for t in need),'tool list'); parsed.append((i,p,kind,present,absent,set(need)))
    def neighbors(s):
        for i,p,k,yes,no,need in parsed:
            if yes<=s and not (no&s) and need<=T:
                if k=='install' and p not in s: yield i,s|{p}
                if k=='remove' and p in s: yield i,s-{p}
    def search(start,accept,keep=frozenset()):
        require(keep<=start,'initial retained parts'); q=deque([start]); path={start:[]}
        while q:
            s=q.popleft()
            if accept(s): return {'status':'FEASIBLE','steps':len(path[s]),'operations':path[s],'final':sorted(s),'states_examined':len(path)}
            for i,t in neighbors(s):
                if keep<=t and t not in path: path[t]=path[s]+[i]; q.append(t)
        return {'status':'INFEASIBLE_IN_OFFERED_MENU','reachable_states':len(path)}
    built=search(start,lambda s:s==target)
    access=search(target,lambda s:remove not in s,retained)
    # Repair is a single consistent trajectory with a phase flag: removed at least once, then restored to target.
    q=deque([(target,False)]); paths={(target,False):[]}; repair=None
    while q:
        s,done=q.popleft()
        if done and s==target: repair={'status':'FEASIBLE','steps':len(paths[(s,done)]),'operations':paths[(s,done)]}; break
        for i,t in neighbors(s):
            if not retained<=t: continue
            ns=(t,done or remove not in t)
            if ns not in paths: paths[ns]=paths[(s,done)]+[i];q.append(ns)
    return {'assembly':built,'service_access':access,'service_roundtrip':repair or {'status':'INFEASIBLE_IN_OFFERED_MENU','reachable_augmented_states':len(paths)},'model_scope':'Minimum operation count in discrete declared access/tool model, not physical clearance or safety.'}
if __name__=='__main__': cli(run)
