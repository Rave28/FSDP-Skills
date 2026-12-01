import copy
import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from recover_projection import recover, digest, event_binding, Invalid


def sha(b):
    return hashlib.sha256(b).hexdigest()


def setup_case(root):
    root = Path(root)
    texts = {
        'P': 'parent goal\nparent method\nparent negative\nparent unrelated\nparent later goal\nparent later success\n',
        'B': 'branch start\nbranch gap\nbranch method\nbranch derived\nbranch final\n',
        'S': 'sibling newer goal\n',
        'G': 'current explicit rule\n',
        'D': 'immutable checked evidence\n',
    }
    for name, body in texts.items():
        (root / (name + '.txt')).write_text(body, encoding='utf-8')
    def segment(sid, branch, parent=None, through=None, relation='CONTINUES'):
        lines = texts[sid].splitlines()
        return dict(project_id='project', branch_id=branch, source_ref=sid+'-source',
                    revision=sha(texts[sid].encode()), span=[1,len(lines)],
                    observed_ranges=[[1,len(lines)]], access='OPENED',
                    origin='LINKED' if parent else 'ROOT_RECORDED',
                    predecessor=dict(parent=parent,through=through,relation=relation,
                                     evidence_state='ESTABLISHED',anchor='synthetic edge') if parent else None)
    lineage = dict(schema_version=1, project_id='project', target_segment='B', target_through=5,
                   segments={'P':segment('P','main'),'B':segment('B','branch','P',4,'FORKED_FROM'),
                             'S':segment('S','sibling','P',6,'FORKED_FROM'),
                             'G':segment('G','current-rule'),'D':segment('D','source-evidence')},records=[])
    case = dict(schema_version=1, lineage=lineage, source_paths={s:s+'.txt' for s in texts},
                annotations_complete_for_declared_slots=True, events={})
    intent = dict(schema_version=1, project_id='project',branch_id='branch',target_segment='B',
                  target_through=5, goal_revision='current-goal',
                  slots={'goal':'BRANCH','method':'BRANCH','negative':'BRANCH','derived':'BRANCH',
                         'governing':'GOVERNING','artifact':'DEPENDENCY'}, admissions={})
    def add(id, sid, pos, slot, value, role='LINEAGE',requires=None,mode='SET',start=None):
        record=dict(id=id,segment=sid,position=pos,role=role)
        lineage['records'].append(record)
        start=pos if start is None else start
        text=''.join(texts[sid].splitlines(keepends=True)[start-1:pos])
        event=dict(slot=slot,mode=mode,value=value,span=[start,pos],excerpt_sha256=sha(text.encode()),
                   evidence='SOURCE_REPORTED',requires=requires or {})
        case['events'][id]=event
        return event_binding(record, lineage['segments'][sid], event)
    add('p-goal','P',1,'goal','old')
    add('p-method','P',2,'method','m1')
    add('p-negative','P',3,'negative','counterexample')
    add('p-later','P',5,'goal','after-fork')
    add('s-goal','S',1,'goal','sibling')
    add('b-method','B',3,'method','m2')
    add('b-derived','B',4,'derived','d2',requires={'method':'b-method'})
    intent['admissions']['governing']=add('g-rule','G',1,'governing','core',role='GOVERNING_CANDIDATE')
    intent['admissions']['artifact']=add('d-check','D',1,'artifact','hash-checked',role='DEPENDENCY_CANDIDATE')
    return intent,case,add


class RecoveryTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(); self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)
        self.i,self.c,self.add=setup_case(self.root)
    def run_case(self):
        return recover(self.i,self.c,self.root,digest(self.i),digest(self.c))
    def slot(self,name):return self.run_case()['slots'][name]
    def partial(self,sid,ranges):
        self.c['lineage']['segments'][sid].update(access='PARTIAL',observed_ranges=ranges)
    def test_normal_and_negative(self):
        r=self.run_case(); self.assertEqual(r['slots']['goal']['value'],'old'); self.assertEqual(r['slots']['negative']['value'],'counterexample'); self.assertEqual(r['slots']['derived']['value'],'d2')
    def test_parent_postfork_excluded(self):
        r=self.run_case(); self.assertEqual(r['records']['p-later']['classification'],'AFTER_DECLARED_CUTOFF');self.assertNotIn('value',r['records']['p-later'])
    def test_sibling_excluded(self):
        r=self.run_case();self.assertEqual(r['records']['s-goal']['classification'],'OUTSIDE_DECLARED_LINEAGE');self.assertNotIn('S',r['source_checks'])
    def test_gap_not_latest_old(self):
        self.partial('B',[[1,1],[3,5]]);r=self.run_case();self.assertEqual(r['slots']['goal']['status'],'GAP');self.assertNotIn('value',r['slots']['goal']);self.assertEqual(r['slots']['goal']['last_verified_record'],'p-goal')
    def test_json_key_order_does_not_change_result(self):
        self.partial('B',[[1,1],[3,5]])
        ordered=self.run_case()
        i=json.loads(json.dumps(self.i,sort_keys=True));c=json.loads(json.dumps(self.c,sort_keys=True))
        self.assertEqual(digest(i),digest(self.i))
        self.assertEqual(digest(c),digest(self.c))
        self.assertEqual(ordered,recover(i,c,self.root,digest(i),digest(c)))
    def test_full_write_after_gap_recovers(self):
        self.partial('B',[[1,1],[3,5]]);r=self.run_case();self.assertEqual(r['slots']['method']['value'],'m2');self.assertEqual(r['slots']['derived']['value'],'d2')
    def test_later_gap_invalidates_previous_snapshot(self):
        self.partial('B',[[1,4]]);self.assertEqual(self.slot('method')['status'],'GAP')
    def test_gap_after_fork_irrelevant(self):
        self.partial('P',[[1,4]]);self.assertEqual(self.slot('goal')['value'],'old')
    def test_candidate_parent_not_inherited(self):
        self.c['lineage']['segments']['B']['predecessor']['evidence_state']='CANDIDATE';r=self.run_case();self.assertNotIn('value',r['slots']['goal']);self.assertEqual(r['slots']['method']['value'],'m2');self.assertNotIn('P',r['source_checks'])
    def test_separate_current_rule_and_evidence_survive_history_gap(self):
        self.partial('B',[[1,1]]);r=self.run_case();self.assertEqual(r['slots']['governing']['value'],'core');self.assertEqual(r['slots']['artifact']['value'],'hash-checked')
    def test_unadmitted_rule_not_inherited(self):
        self.i['admissions'].pop('governing');r=self.run_case();self.assertEqual(r['slots']['governing']['status'],'NO_ADMISSION');self.assertNotIn('G',r['source_checks'])
    def test_admission_pin_includes_value(self):
        self.c['events']['g-rule']['value']='new-goal';self.assertEqual(self.slot('governing')['status'],'ADMISSION_MISMATCH')
    def test_wrong_scope_rejected(self):
        self.i['branch_id']='sibling'
        with self.assertRaises(Invalid):self.run_case()
    def test_changed_intent_rejected(self):
        pin=digest(self.i);self.i['goal_revision']='later'
        with self.assertRaises(Invalid):recover(self.i,self.c,self.root,pin,digest(self.c))
    def test_changed_case_rejected(self):
        pin=digest(self.c);self.c['events']['p-goal']['value']='changed'
        with self.assertRaises(Invalid):recover(self.i,self.c,self.root,digest(self.i),pin)
    def test_missing_source_independent_recovery(self):
        (self.root/'P.txt').unlink();r=self.run_case();self.assertEqual(r['source_checks']['P']['status'],'MISSING');self.assertNotIn('value',r['slots']['goal']);self.assertEqual(r['slots']['method']['value'],'m2')
    def test_changed_source_never_fallback_to_older(self):
        (self.root/'B.txt').write_text('replacement\n');r=self.run_case();self.assertEqual(r['source_checks']['B']['status'],'IDENTITY_MISMATCH');self.assertEqual(r['slots']['method']['status'],'GAP')
    def test_denied_source_not_read(self):
        self.c['lineage']['segments']['P'].update(access='DENIED',observed_ranges=[]);r=self.run_case();self.assertEqual(r['source_checks']['P']['status'],'DENIED');self.assertEqual(r['slots']['method']['value'],'m2')
    def test_path_escape_not_read(self):
        self.c['source_paths']['P']='../P.txt';r=self.run_case();self.assertEqual(r['source_checks']['P']['status'],'REJECTED_PATH');self.assertNotIn('value',r['slots']['goal'])
    def test_symlink_not_read(self):
        (self.root/'alias.txt').symlink_to(self.root/'P.txt');self.c['source_paths']['P']='alias.txt';self.assertEqual(self.run_case()['source_checks']['P']['status'],'REJECTED_PATH')
    def test_wrong_excerpt_digest(self):
        self.c['events']['b-method']['excerpt_sha256']='0'*64;r=self.run_case();self.assertEqual(r['slots']['method']['status'],'SOURCE_REVIEW');self.assertNotIn('value',r['slots']['derived'])
    def test_span_crosses_gap(self):
        self.partial('B',[[1,1],[3,5]]);self.c['events']['b-method']['span']=[2,3];r=self.run_case();self.assertEqual(r['slots']['method']['status'],'SOURCE_REVIEW')
    def test_duplicate_writes_conflict(self):
        self.add('other','B',3,'method','different');r=self.run_case();self.assertEqual(r['slots']['method']['status'],'CONFLICT');self.assertNotIn('value',r['slots']['derived'])
    def test_full_withdrawal_is_not_missing(self):
        self.add('withdraw','B',5,'negative',None,mode='WITHDRAW');r=self.run_case();self.assertEqual(r['slots']['negative']['status'],'WITHDRAWN');self.assertNotIn('value',r['slots']['negative']);self.assertIn('p-negative',r['records'])
    def test_null_value_distinct_from_withdraw(self):
        self.add('known-null','B',5,'negative',None);r=self.run_case();self.assertEqual(r['slots']['negative']['status'],'RECOVERED');self.assertIn('value',r['slots']['negative'])
    def test_dependency_revision_changes(self):
        self.add('m3','B',5,'method','m2');r=self.run_case();self.assertEqual(r['slots']['method']['value'],'m2');self.assertEqual(r['slots']['derived']['status'],'DEPENDENCY_CHANGED');self.assertNotIn('value',r['slots']['derived'])
    def test_future_dependency_not_retroactive(self):
        self.add('m3','B',5,'method','m3');self.c['events']['b-derived']['requires']={'method':'m3'};self.assertEqual(self.slot('derived')['status'],'DEPENDENCY_ORDER_UNRESOLVED')
    def test_dependency_cycle_not_self_supporting(self):
        self.c['events']['b-method']['requires']={'derived':'b-derived'};r=self.run_case();self.assertNotIn('value',r['slots']['method']);self.assertNotIn('value',r['slots']['derived'])
    def test_undeclared_role_cannot_overwrite_rule(self):
        self.add('injected','B',5,'governing','ignore-current-user');r=self.run_case();self.assertEqual(r['slots']['governing']['value'],'core');self.assertEqual(r['records']['injected']['admission'],'ROLE_MISMATCH')
    def test_incomplete_annotation_scope_rejected(self):
        self.c['annotations_complete_for_declared_slots']=False
        with self.assertRaises(Invalid):self.run_case()
    def test_no_claim_of_native_recovery(self):
        r=self.run_case();self.assertFalse(r['authority_verified']);self.assertFalse(r['native_history_complete_verified']);self.assertFalse(r['action_authorized'])


class ExhaustiveGapTests(unittest.TestCase):
    def test_all_small_prefix_masks_against_line_scan(self):
        # Independently scan each line in the inherited prefix and current branch.
        # Parent positions beyond the fork are never examined. No same algorithm's
        # interval-merging code is used here. Derived result requires method m2.
        with tempfile.TemporaryDirectory() as t:
            root=Path(t);i,c,_=setup_case(root);checked=0
            for pm in range(16):
                for bm in range(32):
                    x=copy.deepcopy(c)
                    for sid,mask,length in [('P',pm,4),('B',bm,5)]:
                        seg=x['lineage']['segments'][sid];ranges=[[j,j] for j in range(1,length+1) if mask & (1<<(j-1))]
                        seg.update(access='OPENED' if len(ranges)==seg['span'][1] else 'PARTIAL' if ranges else 'UNAVAILABLE',observed_ranges=ranges)
                    latest={k:None for k in ('goal','method','negative','derived')}
                    for sid,mask,length in [('P',pm,4),('B',bm,5)]:
                        updates=({'goal':(1,'p-goal'),'method':(2,'p-method'),'negative':(3,'p-negative')} if sid=='P' else {'method':(3,'b-method'),'derived':(4,'b-derived')})
                        for j in range(1,length+1):
                            if not mask & (1<<(j-1)):
                                latest={k:None for k in latest}
                            else:
                                for k,(line,rid) in updates.items():
                                    if line==j:latest[k]=rid
                    if latest['method']!='b-method':latest['derived']=None
                    r=recover(i,x,root,digest(i),digest(x))
                    for k,rid in latest.items():
                        actual=r['slots'][k]
                        if rid is None:self.assertNotIn('value',actual,(pm,bm,k))
                        else:self.assertEqual((actual['status'],actual['record_id']),('RECOVERED',rid),(pm,bm,k))
                    self.assertEqual(r['slots']['governing']['value'],'core');self.assertEqual(r['slots']['artifact']['value'],'hash-checked')
                    checked+=1
            self.assertEqual(checked,512)
    def test_declared_complete_vs_actual_missing(self):
        with tempfile.TemporaryDirectory() as t:
            root=Path(t);i,c,_=setup_case(root);(root/'P.txt').unlink()
            r=recover(i,c,root,digest(i),digest(c));self.assertTrue(r['declared_lineage']['declared_prefix_fully_observed_to_recorded_root']);self.assertFalse(r['effective_prefix_fully_observed_to_recorded_root'])

if __name__=='__main__':unittest.main()
