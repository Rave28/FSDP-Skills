"""Bounded, synthetic patch/season restoration model. No ecological field inference."""
import itertools,json,sys
from pathlib import Path
from fractions import Fraction as F

def integer(x,lo,hi):
 if type(x) is not int or not lo<=x<=hi:raise ValueError('integer outside declared bounds')
 return x

def q(x):
 if type(x) not in (int,str):raise ValueError('exact nonnegative rational required')
 y=F(x)
 if y<0:raise ValueError('negative habitat or resource amount')
 return y

def parse(d):
 H=integer(d['horizon'],1,12);groups=d['groups'];patches=d['patches'];sc=d['scenarios']
 if not isinstance(groups,list) or not 1<=len(groups)<=5 or any(not isinstance(x,str) or not x for x in groups) or len(set(groups))!=len(groups):raise ValueError('group identity')
 if not isinstance(patches,list) or not 1<=len(patches)<=9 or not isinstance(sc,list) or not 1<=len(sc)<=10:raise ValueError('model size')
 names=[p['id'] for p in patches]
 if any(not isinstance(n,str) or not n for n in names) or len(set(names))!=len(names):raise ValueError('patch identity')
 n=len(patches);idx={p:i for i,p in enumerate(names)};adj=[set() for _ in names]
 for a,b in d['adjacency']:
  if a==b or a not in idx or b not in idx:raise ValueError('invalid patch adjacency')
  adj[idx[a]].add(idx[b]);adj[idx[b]].add(idx[a])
 def vec(v):
  if not isinstance(v,list) or len(v)!=len(groups):raise ValueError('group vector dimension')
  return tuple(q(x) for x in v)
 opts=[];base=[];end=[];work=[]
 for p in patches:
  base.append(vec(p['baseline']));end.append(vec(p['restored']));work.append(q(p.get('work',0)))
  o=p['starts']
  if not isinstance(o,list) or not o:raise ValueError('empty offered schedule')
  for x in o:
   if x is not None:integer(x,0,H-1)
  if len(set(o))!=len(o):raise ValueError('duplicate offered start')
  if type(p.get('protected',False)) is not bool:raise ValueError('protected is Boolean')
  if p.get('protected',False) and o!=[None]:raise ValueError('protected patch must remain unmodified')
  opts.append(o)
 size=1
 for o in opts:size*=len(o)
 if size>100000:raise ValueError('bounded offered design family exceeded')
 scenarios=[];sn=set()
 for s in sc:
  k=s['id'];dur=s['durations']
  if not isinstance(k,str) or not k or k in sn or set(dur)!=set(names):raise ValueError('scenario identity/duration coverage')
  sn.add(k);ds=tuple(integer(dur[p],1,H) for p in names)
  # Optional scenario-specific restored functional levels; absent entries inherit declared plan.
  overrides=s.get('restored',{})
  if not set(overrides)<=set(names):raise ValueError('unknown restoration override')
  levels=tuple(vec(overrides[p]) if p in overrides else end[i] for i,p in enumerate(names))
  scenarios.append((k,ds,levels))
 budgets=d['season_budget']
 if not isinstance(budgets,list) or len(budgets)!=H:raise ValueError('one resource cap per season')
 return dict(H=H,groups=groups,names=names,adj=adj,base=base,work=work,opts=opts,scenarios=scenarios,budgets=list(map(q,budgets)),total_min=vec(d['total_min']),component_min=vec(d['component_min']),size=size)

def largest(vals,adj):
 unseen={i for i,v in enumerate(vals) if v>0};best=F(0)
 while unseen:
  u=unseen.pop();stack=[u];s=vals[u]
  while stack:
   i=stack.pop()
   for j in adj[i]&unseen:unseen.remove(j);stack.append(j);s+=vals[j]
  best=max(best,s)
 return best

def replay(m,starts,scenario):
 k,ds,levels=scenario;H=m['H'];g=len(m['groups']);n=len(starts);rows=[];violations=[]
 for i,a in enumerate(starts):
  if a is not None and a+ds[i]>H:violations.append({'scenario':k,'patch':m['names'][i],'reason':'unfinished by terminal season'})
 for t in range(H+1):
  active=[i for i,a in enumerate(starts) if a is not None and a<=t<a+ds[i]]
  done=[i for i,a in enumerate(starts) if a is not None and a+ds[i]<=t]
  v=[(F(0),)*g if i in active else levels[i] if i in done else m['base'][i] for i in range(n)]
  total=[sum(z[j] for z in v) for j in range(g)];comp=[largest([z[j] for z in v],m['adj']) for j in range(g)];resource=sum(m['work'][i] for i in active)
  row=dict(season=t,active=[m['names'][i] for i in active],total=list(map(str,total)),largest_connected=list(map(str,comp)),work=str(resource));rows.append(row)
  if t<H and resource>m['budgets'][t]:violations.append(dict(scenario=k,season=t,reason='resource',value=str(resource),limit=str(m['budgets'][t])))
  for j in range(g):
   for typ,val,limit in [('total',total[j],m['total_min'][j]),('connected',comp[j],m['component_min'][j])]:
    if val<limit:violations.append(dict(scenario=k,season=t,group=m['groups'][j],reason=typ,value=str(val),limit=str(limit)))
 return rows,violations

def evaluate(m,starts):
 if len(starts)!=len(m['names']) or any((a is not None and type(a) is not int) or a not in o for a,o in zip(starts,m['opts'])):raise ValueError('schedule not in offered menu')
 paths={};bad=[]
 for s in m['scenarios']:
  rows,viol=replay(m,starts,s);paths[s[0]]=rows;bad+=viol
 v=tuple(min(F(rows[-1]['total'][j]) for rows in paths.values()) for j in range(len(m['groups'])))
 return dict(starts=dict(zip(m['names'],starts)),feasible=not bad,terminal_worst_totals=list(map(str,v)),violations=bad,paths=paths)

def solve(d):
 m=parse(d);front={};counts=0;example_bad=None;both=None
 for x in itertools.product(*m['opts']):
  r=evaluate(m,x)
  if not r['feasible']:
   if example_bad is None:example_bad={k:r[k] for k in ('starts','violations')}
   continue
  counts+=1;v=tuple(map(F,r['terminal_worst_totals']))
  if any(all(a>=b for a,b in zip(w,v)) and w!=v for w in front):continue
  for w in list(front):
   if all(a>=b for a,b in zip(v,w)) and v!=w:del front[w]
  if v not in front:front[v]={'witness':r,'equal_vector_count':1}
  else:front[v]['equal_vector_count']+=1
 out=dict(offered_designs=m['size'],robust_feasible=counts,pareto_front=[front[v] for v in sorted(front)],example_infeasible=example_bad,scope='Finite offered fixed schedules; scenario-specific functional weights and binary availability; no demographic, field, regulatory or ecological performance assurance.')
 if 'check_starts' in d:
  if set(d['check_starts'])!=set(m['names']):raise ValueError('check schedule must specify all patches')
  out['checked_schedule']=evaluate(m,[d['check_starts'][n] for n in m['names']])
 return out
if __name__=='__main__':print(json.dumps(solve(json.loads(Path(sys.argv[1]).read_text())),indent=2))
