"""Exact equivalence and bounded minimal rewrite in a declared bitvector DSL.
This is NOT Python/C/LLVM semantics; division by zero and oversized shifts are undefined.
"""
from itertools import product
from exact import need,arr,count,main

ARITY={'add':2,'sub':2,'mul':2,'and':2,'or':2,'xor':2,'not':1,'shl':2,'lshr':2,'udiv':2,'eq':2,'ite':3}
COMM={'add','mul','and','or','xor','eq'}

def validate(e,names,mod,depth=0):
    need(depth<=32,'expression nesting limit')
    if type(e) is int:need(0<=e<mod,'constant outside width');return 1
    if type(e) is str:need(e in names,'unknown variable');return 1
    need(isinstance(e,list) and len(e)>0 and type(e[0]) is str and e[0] in ARITY,'invalid expression')
    need(len(e)==ARITY[e[0]]+1,'wrong arity')
    n=1+sum(validate(x,names,mod,depth+1) for x in e[1:]);need(n<=512,'expression size limit');return n

def apply(op,x,w):
    mask=(1<<w)-1
    if op=='ite':return None if x[0] is None else x[1] if x[0]!=0 else x[2]
    if None in x:return None
    a=x[0];b=x[1] if len(x)>1 else 0
    if op=='add':return (a+b)&mask
    if op=='sub':return (a-b)&mask
    if op=='mul':return (a*b)&mask
    if op=='and':return a&b
    if op=='or':return a|b
    if op=='xor':return a^b
    if op=='not':return a^mask
    if op=='shl':return (a<<b)&mask if b<w else None
    if op=='lshr':return a>>b if b<w else None
    if op=='udiv':return a//b if b else None
    if op=='eq':return int(a==b)
    raise ValueError('operator')

def evaluate(e,env,w):
    if type(e) is int:return e
    if type(e) is str:return env[e]
    if e[0]=='ite':
        c=evaluate(e[1],env,w)
        return None if c is None else evaluate(e[2] if c else e[3],env,w)
    return apply(e[0],[evaluate(a,env,w) for a in e[1:]],w)

def cost(e):return 0 if type(e) in (str,int) else 1+sum(cost(x) for x in e[1:])

def solve(d):
    w=count(d['width'],1,8,'width');mod=1<<w
    names=arr(d['variables'],1,4,'variables');need(all(type(x) is str and 1<=len(x)<=40 for x in names) and len(set(names))==len(names),'bad variable names');need(mod**len(names)<=4096,'valuation limit')
    source=d['source'];validate(source,names,mod)
    pre=d.get('precondition',1);validate(pre,names,mod)
    envs=[]
    for z in product(range(mod),repeat=len(names)):
        env=dict(zip(names,z));p=evaluate(pre,env,w);need(p is not None,'undefined precondition')
        if p:envs.append(env)
    need(bool(envs),'empty admitted domain')
    sig=lambda e:tuple(evaluate(e,env,w) for env in envs)
    target=sig(source);mode=d['mode']
    if mode=='verify':
        candidate=d['candidate'];validate(candidate,names,mod);trial=sig(candidate)
        for i,(s,t) in enumerate(zip(target,trial)):
            if s!=t:return {'status':'NOT_EQUIVALENT','witness':envs[i],'source_value':s,'candidate_value':t,'domain_size':len(envs)}
        return {'status':'EQUIVALENT','domain_size':len(envs),'undefined_inputs':target.count(None),'source_cost':cost(source),'candidate_cost':cost(candidate)}
    need(mode=='synthesize','unknown mode')
    ops=arr(d['operators'],1,12,'operators');need(all(type(x) is str and x in ARITY and ARITY[x]<=2 for x in ops) and len(set(ops))==len(ops),'invalid synthesis operators')
    const=arr(d.get('constants',[0,1]),0,mod,'constants');need(all(type(x) is int and 0<=x<mod for x in const),'invalid constants')
    maxcost=count(d.get('max_cost',4),0,8,'max_cost');limit=count(d.get('max_attempts',100000),1,500000,'max_attempts')
    limit=min(limit,max(1,8_000_000//len(envs))); state_limit=max(32,2_000_000//len(envs))
    levels=[{} for _ in range(maxcost+1)];seen=set();attempts=0
    def store(k,s,e):
        if s not in seen:seen.add(s);levels[k][s]=e
        return s==target
    def found(k):
        e=levels[k][target];assert sig(e)==target and cost(e)==k
        return {'status':'MINIMUM_IN_GRAMMAR','candidate':e,'cost':k,'source_cost':cost(source),'domain_size':len(envs),'undefined_inputs':target.count(None),'attempts':attempts,'distinct_signatures':len(seen)}
    for e in names+const:
        if store(0,sig(e),e):return found(0)
    for k in range(1,maxcost+1):
        for op in ops:
            partitions=[(k-1,)] if ARITY[op]==1 else [(i,k-1-i) for i in range(k) if op not in COMM or i<=k-1-i]
            for parts in partitions:
                for entries in product(*(levels[i].items() for i in parts)):
                    attempts+=1
                    if attempts>limit or len(seen)>=state_limit:return {'status':'SEARCH_LIMIT','fully_exhausted_cost':k-1,'attempts':attempts-1,'domain_size':len(envs),'signature_limit':state_limit}
                    s=tuple(apply(op,vals,w) for vals in zip(*(x[0] for x in entries)))
                    if store(k,s,[op]+[x[1] for x in entries]):return found(k)
    return {'status':'EXHAUSTED_BOUNDED_GRAMMAR','max_cost':maxcost,'attempts':attempts,'distinct_signatures':len(seen),'domain_size':len(envs)}
if __name__=='__main__':main(solve)
