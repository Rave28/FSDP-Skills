"""Replay explicit case-correction and scoped learning-trial protocols.
Synthetic events are inputs, not independently authenticated evidence.
"""
import json,sys
from copy import deepcopy
from pathlib import Path

OPS={'signal','repair','verify','propose','approve','enact','review','adopt','rollback'}
def text(x):
    if not isinstance(x,str) or not x.strip() or len(x)>160:raise ValueError('nonempty identifier/text required')
    return x

def boolean(x):
    if type(x) is not bool:raise ValueError('explicit Boolean observation required')
    return x

class Loop:
    def __init__(self,d):
        self.version=text(d['baseline']);self.roles=d['roles'];self.cases={};self.trials={};self.evidence=set();self.time=-1;self.active=None
        if not isinstance(self.roles,dict) or not self.roles or len(self.roles)>20:raise ValueError('declared role menus')
        for role,ops in self.roles.items():
            text(role)
            if not isinstance(ops,list) or not set(ops)<=OPS:raise ValueError('unknown role operation')
    def evidence_id(self,e):
        k=text(e['evidence'])
        if k in self.evidence:raise ValueError('evidence identifier already used; not a fresh observation')
        return k
    def apply(self,e):
        op=e['op'];actor=text(e['actor']);k=text(e['id']);t=e['time']
        if type(t) is not int or not self.time<=t<=1000000 or t<0:raise ValueError('monotone nonnegative time')
        if actor not in self.roles or op not in self.roles[actor]:raise ValueError('actor not admitted for operation')
        if op=='signal':
            if k in self.cases:raise ValueError('duplicate case')
            ev=self.evidence_id(e);problem=text(e['problem'])
            self.cases[k]=dict(problem=problem,status='REPORTED',version=self.version,reported=t,signal=ev);self.evidence.add(ev)
        elif op in ('repair','verify'):
            if k not in self.cases:raise ValueError('unknown case')
            c=self.cases[k]
            if op=='repair':
                if c['status'] not in ('REPORTED','REPAIR_FAILED'):raise ValueError('no pending case repair')
                c.update(status='REPAIR_REPORTED',repair_actor=actor,repair_time=t)
            else:
                if c['status']!='REPAIR_REPORTED' or actor==c['repair_actor'] or t<=c['repair_time']:raise ValueError('fresh later check by distinct role required by this model')
                ev=self.evidence_id(e);ok=boolean(e['target_met']);c.update(status='CORRECTED_IN_SCOPE' if ok else 'REPAIR_FAILED',last_check=ev);self.evidence.add(ev)
        elif op=='propose':
            if k in self.trials:raise ValueError('duplicate trial')
            refs=e['case_ids'];target=text(e['target']);guard=text(e['guard']);candidate=text(e['candidate'])
            if not isinstance(refs,list) or not refs or len(set(refs))!=len(refs) or any(x not in self.cases for x in refs):raise ValueError('distinct admitted case references required')
            problem=text(e['problem'])
            if any(self.cases[x]['problem']!=problem for x in refs):raise ValueError('incompatible problem reference')
            if candidate==self.version or any(x['candidate']==candidate for x in self.trials.values()):raise ValueError('new candidate version required')
            self.trials[k]=dict(status='PROPOSED',base=self.version,candidate=candidate,problem=problem,case_ids=refs[:],target=target,guard=guard,proposed=t)
        elif op in ('approve','enact','review','adopt','rollback'):
            if k not in self.trials:raise ValueError('unknown trial')
            a=self.trials[k]
            if op=='approve':
                if a['status']!='PROPOSED' or self.version!=a['base'] or self.active is not None:raise ValueError('stale or competing proposal')
                a.update(status='APPROVED',approver=actor)
            elif op=='enact':
                if a['status']!='APPROVED' or self.active is not None or self.version!=a['base']:raise ValueError('no valid enactment authority')
                self.active=k;self.version=a['candidate'];a.update(status='ENACTED_UNREVIEWED',enactor=actor,enacted=t)
            elif op=='review':
                if self.active!=k or a['status']!='ENACTED_UNREVIEWED' or self.version!=a['candidate'] or actor==a['enactor'] or t<=a['enacted']:raise ValueError('fresh later scoped review required')
                if e['version']!=a['candidate'] or e['target']!=a['target'] or e['guard']!=a['guard']:raise ValueError('review does not match admitted trial')
                ev=self.evidence_id(e);ok=boolean(e['target_met']);safe=boolean(e['guard_met']);self.evidence.add(ev)
                a.update(status='REVIEW_PASSED_IN_SCOPE' if ok and safe else 'ROLLBACK_REQUIRED',review_evidence=ev,target_met=ok,guard_met=safe,review_time=t)
            elif op=='adopt':
                if self.active!=k or a['status']!='REVIEW_PASSED_IN_SCOPE' or actor!=a['approver']:raise ValueError('no in-scope passing review/adoption authority')
                a['status']='ADOPTED_IN_MODEL';self.active=None
            else:
                if self.active!=k or a['status'] not in ('ENACTED_UNREVIEWED','ROLLBACK_REQUIRED','REVIEW_PASSED_IN_SCOPE') or self.version!=a['candidate']:raise ValueError('no active rollback target')
                self.version=a['base'];self.active=None;a['status']='ROLLED_BACK_IN_MODEL'
        else:raise ValueError('unknown operation')
        self.time=t
        return deepcopy(self.cases[k] if op in ('signal','repair','verify') else self.trials[k])
    def snapshot(self):
        return deepcopy(dict(current_version=self.version,active_trial=self.active,cases=self.cases,trials=self.trials))

def run(d):
    loop=Loop(d);events=d['events']
    if not isinstance(events,list) or len(events)>500:raise ValueError('bounded event list')
    trace=[]
    for e in events:trace.append({'event':e,'result':loop.apply(e)})
    return {'trace':trace,'final':loop.snapshot(),'scope':'Declared synthetic protocol, supplied event/evidence assertions; not actual organizational learning, authorization or causal evidence.'}
if __name__=='__main__':print(json.dumps(run(json.loads(Path(sys.argv[1]).read_text())),indent=2))
