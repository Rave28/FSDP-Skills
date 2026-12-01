"""Synthetic composition across the selected W04E owners; no external effects."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
for name in ('data-quality-and-integration', 'human-factors-and-usability-engineering',
             'recurring-workflow-design'):
    sys.path.insert(0, str(ROOT / 'skills' / name / 'scripts'))
from revision_projection import snapshot
from integrate import integrate
from interaction import audit
from commit_guard import solve
from replay import replay
from batch_projection import project
from attempt_recovery import Journal, sha


def record(oid, rid, rev, known, operation='UPSERT'):
    return dict(observation_id=oid, record_id=rid, revision=rev, known_at=known,
                event_at=5 if operation == 'UPSERT' else None, operation=operation,
                values={'outcome':'DONE'} if operation == 'UPSERT' else {})


def ledger():
    return dict(stream_id='desk', time_basis='integer minutes', fields=['outcome'],
                expected_ids=['001','002','003'], window=[0,10],
                observations=[record('a','001',1,10),record('b','002',1,10),
                              record('c','001',2,15),record('d','002',2,15,'RETRACT')])


def projection(at):
    return snapshot(ledger(),at)


def binding(s):
    r=s['records']['001']
    return {'stream_id':s['query']['stream_id'],'record_id':'001','revision':str(r['revision'])}


def event(key,revision,kind,**kw):
    return dict(key=key,revision=revision,event=kind,**kw)


def contract(s):
    return sha(json.dumps(binding(s),sort_keys=True).encode())


class RevisionComposition(unittest.TestCase):
    def test_equal_value_does_not_transfer_revision_specific_receipt(self):
        old,new=projection(10),projection(20)
        self.assertEqual(old['records']['001']['values'],new['records']['001']['values'])
        cfg=dict(left=[binding(new)],right=[dict(binding(old),receipt='accepted-r1')],
                 keys=['stream_id','record_id','revision'],cardinality='1:1',
                 left_unmatched='retain',right_unmatched='report')
        self.assertIsNone(integrate(cfg)['output_rows'][0]['right'])
        self.assertEqual(integrate(cfg)['right_unmatched_rows'],[1])
        cfg['keys']=['record_id']
        self.assertEqual(integrate(cfg)['output_rows'][0]['right_row'],1)
        self.assertEqual({k:r['state'] for k,r in new['records'].items()},
                         {'001':'ACTIVE','002':'RETRACTED','003':'NOT_OBSERVED'})

    def test_visible_value_without_revision_can_hide_action_collision(self):
        old,new=projection(10),projection(20)
        contexts=[dict(id='old',views={'visual':['DONE']},goals={'accept':['accept-r'+binding(old)['revision']]}),
                  dict(id='new',views={'visual':['DONE']},goals={'accept':['accept-r'+binding(new)['revision']]})]
        self.assertEqual(audit(dict(mode='audit',contexts=contexts))['status'],'AMBIGUOUS')
        for c,s in zip(contexts,(old,new)):
            c['views']['visual']=['DONE:r'+binding(s)['revision']]
        self.assertEqual(audit(dict(mode='audit',contexts=contexts))['status'],'SUFFICIENT')

    def test_selective_atomic_guard_keeps_benign_update(self):
        fields=['record_revision','permission','global']
        def state(i,rev,permission,global_,outcome):
            return dict(id=i,snapshot=dict(record_revision=rev,permission=permission,**{'global':global_}),outcomes={'accept':outcome})
        old,new=projection(10),projection(20)
        r1,r2=binding(old)['revision'],binding(new)['revision']
        states=[state('preview',r1,'yes','0','success'),state('benign',r1,'yes','1','success'),
                state('corrected',r2,'yes','2','prohibited'),state('revoked',r1,'no','3','prohibited')]
        model=dict(fields=fields,states=states,atomic_check_and_effect=True,
                   traces=[dict(id=s['id'],preview='preview',commit=s['id'],command='accept',
                                required_success=s['id'] in ('preview','benign')) for s in states])
        result=solve(model)
        self.assertEqual(set(result['selected_fields']),{'record_revision','permission'})
        self.assertEqual(set(result['accepted_success']),{'preview','benign'})
        self.assertEqual(set(result['blocked_prohibited']),{'corrected','revoked'})
        model['atomic_check_and_effect']=False
        self.assertEqual(solve(model)['status'],'ATOMICITY_UNESTABLISHED')

    def test_uncertain_old_effect_blocks_revision_but_not_independent_draft(self):
        old,new=projection(10),projection(20)
        r1,r2=binding(old)['revision'],binding(new)['revision']
        events=[event('notify',r1,'prepare',payload=contract(old)),event('notify',r1,'attempt'),event('notify',r1,'timeout')]
        desired=[dict(key='notify',revision=r2,payload=contract(new),after=[]),
                 dict(key='close',revision=r2,payload='close',after=['notify']),
                 dict(key='draft',revision=r2,payload='draft',after=[])]
        result={e['key']:e['status'] for e in project(dict(events=events,desired=desired))['effects']}
        self.assertEqual(result,{'notify':'RECONCILE','close':'WAIT_DEPENDENCY','draft':'READY_FOR_PREFLIGHT'})
        # Missing receipt without quiescence is not proof of absence.
        refused=replay(dict(events=events+[event('notify',r1,'observed_absent',quiescent=False),event('notify',r2,'revise',payload=contract(new))]))
        self.assertEqual(refused['final']['notify']['state'],'UNCERTAIN')
        self.assertEqual([e['disposition'] for e in refused['events'][-2:]],['REFUSED','REFUSED'])

    def test_contract_revision_fences_captured_but_unpublished_result(self):
        old,new=projection(10),projection(20)
        def request(s):
            return dict(slot='report',revision=binding(s)['revision'],producer='synthetic-report-v1',
                        input_sha256=sha(json.dumps(s,sort_keys=True).encode()),contract_sha256=contract(s),pure_replay_safe=True)
        a,b=request(old),request(new)
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'attempts.sqlite'
            with Journal(p) as j:
                j.admit(a);g=j.claim('report',a['revision']);j.capture('report',a['revision'],g,b'DONE')
            with Journal(p) as j:
                j.admit(b,previous=a['revision'])
                with self.assertRaises(ValueError): j.publish('report',a['revision'],g,a['contract_sha256'],lambda raw:raw==b'DONE')
                self.assertIsNone(j.result('report',a['revision']))
                g2=j.claim('report',b['revision']);j.capture('report',b['revision'],g2,b'DONE')
                with self.assertRaises(ValueError): j.publish('report',b['revision'],g2,a['contract_sha256'],lambda raw:True)
                self.assertEqual(j.publish('report',b['revision'],g2,b['contract_sha256'],lambda raw:raw==b'DONE'),'PUBLISHED')
                self.assertEqual(j.result('report',b['revision']),b'DONE')
                self.assertEqual(j.publish('report',b['revision'],g2,b['contract_sha256'],lambda raw:False),'ALREADY_PUBLISHED')

if __name__=='__main__':unittest.main()
