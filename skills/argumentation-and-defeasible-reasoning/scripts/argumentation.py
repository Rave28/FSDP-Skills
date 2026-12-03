"""Exact small finite Dung argumentation and restricted additive defense design."""
from itertools import combinations
from exact_io import arr, keys, integer, cli


def names(xs,lo,hi):
    xs=arr(xs);integer(len(xs),lo,hi)
    if any(type(x) is not str or not x or len(x)>100 for x in xs) or len(set(xs))!=len(xs):raise ValueError('invalid or duplicate argument names')
    return xs


def analyse(nodes,attacks):
    n=len(nodes); ids={x:i for i,x in enumerate(nodes)}; allbits=(1<<n)-1;out=[0]*n;incoming=[0]*n
    for a,b in attacks:
        if a in ids and b in ids:
            i,j=ids[a],ids[b];out[i]|=1<<j;incoming[j]|=1<<i
    def defense(attackmask):return sum(1<<j for j in range(n) if incoming[j]&~attackmask==0)
    fired=[0]*(1<<n);adm=[];comp=[];stable=[]
    for s in range(1<<n):
        if s:
            bit=s&-s;fired[s]=fired[s^bit]|out[bit.bit_length()-1]
        if s&fired[s]:continue
        de=defense(fired[s])
        if s&~de==0:adm.append(s)
        if s==de:comp.append(s)
        if s|fired[s]==allbits:stable.append(s)
    g=0;grounded_iterations=[0]
    while True:
        t=defense(fired[g])
        if t==g:break
        g=t;grounded_iterations.append(g)
    # Superset-existence dynamic program, avoiding a pairwise antichain scan.
    sup=bytearray(1<<n)
    for s in adm:sup[s]=1
    for i in range(n):
        bit=1<<i
        for s in range(1<<n):
            if not s&bit and sup[s|bit]:sup[s]=1
    pref=[s for s in adm if not any(sup[s|(1<<i)] for i in range(n) if not s&(1<<i))]
    assert g in comp and pref and all(g&s==g for s in comp) and all(s in pref for s in stable)
    return ids,{'grounded':[g],'complete':comp,'preferred':pref,'stable':stable},adm,grounded_iterations


def as_names(nodes,s):return [v for i,v in enumerate(nodes) if s&(1<<i)]


def acceptance(nodes,sets):
    if not sets:return {'extension_count':0,'skeptical':None,'credulous':None,'status':'NO_EXTENSIONS'}
    inter=(1<<len(nodes))-1; union=0
    for s in sets:inter&=s;union|=s
    return {'extension_count':len(sets),'skeptical':as_names(nodes,inter),'credulous':as_names(nodes,union),'status':'DEFINED'}


def parse(d):
    keys(d,['mode','arguments','attacks','target'],['optional','protected','semantics'])
    base=names(d['arguments'],1,14); optional=names(d.get('optional',[]),0,6)
    if set(base)&set(optional) or len(base)+len(optional)>14:raise ValueError('argument cap or overlapping optional arguments')
    allnodes=base+optional; a=[]
    for p in arr(d['attacks']):
        x,y=arr(p,2)
        if x not in allnodes or y not in allnodes:raise ValueError('unknown attack endpoint')
        a.append((x,y))
    if len(set(a))!=len(a):raise ValueError('duplicate attack')
    target=d['target']; protected=names(d.get('protected',[]),0,len(base));sem=d.get('semantics','preferred')
    if target not in base or not set(protected)<=set(base) or sem not in ('grounded','preferred','complete','stable'):raise ValueError('invalid target, protected set or semantics')
    return base,optional,a,target,protected,sem


def inspect(d):
    base,opt,attacks,target,protected,sem=parse(d)
    if opt or protected:raise ValueError('use repair mode for optional arguments and protected conclusions')
    ids,ext,adm,steps=analyse(base,attacks); t=1<<ids[target]; summaries={}
    for name,sets in ext.items():
        info=acceptance(base,sets)
        info['extensions']=[as_names(base,s) for s in sets]
        if sets:
            accept=next((s for s in sets if s&t),None); reject=next((s for s in sets if not s&t),None)
            info.update({'accepting_witness':as_names(base,accept) if accept is not None else None,'omitting_witness':as_names(base,reject) if reject is not None else None})
        summaries[name]=info
    supporters=[s for s in adm if s&t]; smallest=min((s.bit_count() for s in supporters),default=None)
    return {'status':'EXACT_ARGUMENT_GRAPH','target':target,'semantics':summaries,'grounded_iterations':[as_names(base,s) for s in steps],'minimum_admissible_defenses':[as_names(base,s) for s in supporters if s.bit_count()==smallest]}


def repair(d):
    base,opt,attacks,target,protected,sem=parse(d); need=set([target]+protected);evaluated=0; records=[]; solutions=[]
    # All allowed additions at minimum cardinality; never remove a baseline node/edge.
    for k in range(len(opt)+1):
        for sub in combinations(opt,k):
            nodes=base+list(sub);ids,ext,adm,steps=analyse(nodes,attacks);info=acceptance(nodes,ext[sem]);evaluated+=1
            ok=info['skeptical'] is not None and need<=set(info['skeptical'])
            records.append({'added':list(sub),'success':ok,'extension_count':info['extension_count'],'skeptical':info['skeptical']})
            if ok:solutions.append({'added':list(sub),'skeptical':info['skeptical'],'extensions':[as_names(nodes,s) for s in ext[sem]]})
        if solutions:break
    return {'status':'MINIMUM_ADDITIVE_DEFENSE' if solutions else 'NO_ADMITTED_ADDITIVE_DEFENSE','semantics':sem,'required_skeptical':sorted(need),'minimum_additions':k if solutions else None,'solutions':solutions,'evaluated_subsets':evaluated,'search_ledger':records,'scope':'fixed attacks on induced graph; optional arguments must be independently justified; no real-world truth or permission inferred'}


def run(d):
    if d.get('mode')=='analyse':return inspect(d)
    if d.get('mode')=='repair':return repair(d)
    raise ValueError('unknown mode')

if __name__=='__main__':cli(run)
