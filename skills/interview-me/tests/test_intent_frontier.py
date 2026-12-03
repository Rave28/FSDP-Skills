import copy
import itertools
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from intent_frontier import evaluate, digest


def fixture():
    return {'schema_version':1,'scope':{'project':'example','branch':'main','goal_revision':'r2','request_sha256':'a'*64},
        'coverage':'DECLARED_MENU','readings':[
        {'id':'one','basis':'actual wording and current next step','target':'finish this subtask','outcomes':{'local':'COMPLETE','whole':'CONFLICT','install':'CONFLICT','retain':'ADVANCES'}},
        {'id':'all','basis':'earlier phase instruction','target':'finish whole phase','outcomes':{'local':'ADVANCES','whole':'COMPLETE','install':'COMPLETE','retain':'ADVANCES'}}],
        'actions':[{'id':i,'description':i,'admission':a,'availability':'READY'} for i,a in [('local','LOCAL_ALLOWED'),('whole','LOCAL_ALLOWED'),('install','EXTERNAL_PREFLIGHT'),('retain','LOCAL_ALLOWED')]],
        'probes':[{'id':'source','kind':'RECOVER_SOURCE','description':'recover current phase boundary','availability':'READY','answers':{'one':['one'],'all':['all'],'ambiguous':['one','all']}},
                  {'id':'ask','kind':'CLARIFY_USER','description':'which completion target?','availability':'READY','answers':{'one':['one'],'all':['all']}},
                  {'id':'yes','kind':'CLARIFY_USER','description':'continue?','availability':'READY','answers':{'yes':['one','all'],'no':['one','all']}}]}

def run(m=None,obs=None,pin=None):
    m=fixture() if m is None else m
    return evaluate(m,{'model_sha256':digest(m),'answers':obs or []},pin or digest(m))

class IntentTests(unittest.TestCase):
    def test_common_prefix_not_completion(self):
        r=run();self.assertEqual(r['decision'],'COMMON_PROGRESS');self.assertEqual(r['common_complete'],[]);self.assertEqual(r['common_progress'],['local','retain'])
    def test_answer_does_not_grant_installation(self):
        r=run(obs=[{'probe':'ask','answer':'all','evidence_ref':'observed reply'}]);self.assertEqual(r['common_complete'],['whole']);self.assertNotIn('install',r['common_complete']);self.assertEqual(r['blocked_actions']['install'],'EXTERNAL_PREFLIGHT')
    def test_ambiguous_reply_keeps_both(self):
        r=run(obs=[{'probe':'yes','answer':'yes','evidence_ref':'observed reply'}]);self.assertEqual(r['compatible_readings'],['all','one']);self.assertEqual(r['decision'],'COMMON_PROGRESS')
    def test_question_overlap(self):
        p=run()['probes']['source'];self.assertFalse(p['guarantees_completion']);self.assertTrue(p['guarantees_progress']);self.assertTrue(p['narrows_some']);self.assertFalse(p['narrows_all'])
    def test_vague_question_no_new_action(self):
        p=run()['probes']['yes'];self.assertFalse(p['changes_action_options']);self.assertFalse(p['narrows_some'])
    def test_complete_common_does_not_require_interview(self):
        m=fixture();m['readings'][1]['outcomes']['local']='COMPLETE';self.assertEqual(run(m)['decision'],'COMMON_COMPLETE')
    def test_open_coverage_conditional_only(self):
        m=fixture();m['coverage']='OPEN';self.assertEqual(run(m)['decision'],'CONDITIONAL_MENU');self.assertFalse(run(m)['candidate_action_ids'])
    def test_unknown_is_not_common_progress(self):
        m=fixture();m['readings'][0]['outcomes']['local']='UNKNOWN';self.assertNotIn('local',run(m)['common_progress'])
    def test_neutral_not_progress(self):
        m=fixture();m['readings'][0]['outcomes']['local']='NEUTRAL';self.assertNotIn('local',run(m)['common_progress'])
    def test_source_first_when_disjoint(self):
        m=fixture();m['readings'][0]['outcomes']['retain']='NEUTRAL';m['readings'][1]['outcomes']['local']='CONFLICT';self.assertEqual(run(m)['decision'],'RECOVER_CONTEXT')
    def test_clarification_if_source_unavailable(self):
        m=fixture();m['readings'][0]['outcomes']['retain']='NEUTRAL';m['readings'][1]['outcomes']['local']='CONFLICT';m['probes'][0]['availability']='UNAVAILABLE';self.assertEqual(run(m)['decision'],'CLARIFY_INTENT')
    def test_no_executability_by_question_when_permission_missing(self):
        m=fixture();m['actions'][0]['admission']='UNKNOWN';m['actions'][1]['admission']='DENIED';m['actions'][3]['availability']='UNAVAILABLE';self.assertEqual(run(m)['decision'],'CONDITIONAL_OR_BLOCKED');self.assertFalse(run(m)['candidate_action_ids'])
    def test_out_of_menu_answer(self):
        r=run(obs=[{'probe':'ask','answer':'new goal','evidence_ref':'observed reply'}]);self.assertEqual(r['decision'],'REVIEW_MODEL');self.assertEqual(r['candidate_action_ids'],[])
    def test_unmodeled_answer_evidence_retained_for_recovery(self):
        event={'probe':'ask','answer':'new goal','evidence_ref':'actual reply'}
        r=run(obs=[event]);self.assertEqual(r['unapplied_observations'],[event]);self.assertEqual(r['coverage'],'DECLARED_MENU')
    def test_distinct_delegated_methods_do_not_force_question(self):
        m=fixture();m['readings'][0]['outcomes']['whole']='COMPLETE';m['readings'][1]['outcomes']['local']='COMPLETE'
        r=run(m);self.assertEqual(r['decision'],'COMMON_COMPLETE');self.assertEqual(r['common_complete'],['local','whole'])
    def test_inconsistent_answers_not_vacuous(self):
        obs=[{'probe':'ask','answer':'all','evidence_ref':'r1'},{'probe':'source','answer':'one','evidence_ref':'r2'}];self.assertEqual(run(obs=obs)['decision'],'REVIEW_MODEL')
    def test_stale_model_pin_rejected(self):
        m=fixture();pin=digest(m);m['scope']['goal_revision']='r3'
        with self.assertRaises(ValueError):run(m,pin=pin)
    def test_observations_bound_to_model(self):
        m=fixture()
        with self.assertRaises(ValueError):evaluate(m,{'model_sha256':'0'*64,'answers':[]},digest(m))
    def test_empty_readings_rejected(self):
        m=fixture();m['readings']=[]
        with self.assertRaises(ValueError):run(m)
    def test_incomplete_action_matrix_rejected(self):
        m=fixture();del m['readings'][0]['outcomes']['local']
        with self.assertRaises(ValueError):run(m)
    def test_missing_answer_support_rejected(self):
        m=fixture();m['probes'][1]['answers']={'one':['one']}
        with self.assertRaises(ValueError):run(m)
    def test_duplicate_reading_rejected(self):
        m=fixture();m['readings'].append(copy.deepcopy(m['readings'][0]))
        with self.assertRaises(ValueError):run(m)
    def test_duplicate_probe_observation_rejected(self):
        o={'probe':'ask','answer':'all','evidence_ref':'r1'}
        with self.assertRaises(ValueError):run(obs=[o,o])
    def test_unavailable_probe_observation_rejected(self):
        m=fixture();m['probes'][0]['availability']='UNAVAILABLE'
        with self.assertRaises(ValueError):run(m,obs=[{'probe':'source','answer':'all','evidence_ref':'r1'}])
    def test_pairwise_overlap_not_joint(self):
        m=fixture();m['probes']=[];m['readings']=[{'id':str(i),'basis':'declared reading','target':str(i),'outcomes':{a:('COMPLETE' if a in pair else 'CONFLICT') for a in ['local','whole','retain','install']}} for i,pair in enumerate([{'local','whole'},{'whole','retain'},{'local','retain'}])];self.assertFalse(run(m)['common_complete']);self.assertFalse(run(m)['common_progress'])
    def test_order_independent_projection(self):
        m=fixture();a=run(m);m['readings'].reverse();m['actions'].reverse();m['probes'].reverse();b=run(m);a.pop('model_sha256');b.pop('model_sha256');self.assertEqual(a,b)
    def test_finite_matrix_against_direct_enumeration(self):
        # 3 worlds, 2 local actions. 3^6 outcome matrices x 4 permission patterns.
        for matrix in itertools.product(['COMPLETE','ADVANCES','CONFLICT'],repeat=6):
            for allowed in itertools.product([True,False],repeat=2):
                m=fixture();m['probes']=[];m['actions']=m['actions'][:2]
                for a,y in zip(m['actions'],allowed):a['admission']='LOCAL_ALLOWED' if y else 'DENIED'
                m['readings']=[{'id':str(i),'basis':'declared','target':str(i),'outcomes':dict(zip(['local','whole'],matrix[2*i:2*i+2]))} for i in range(3)]
                r=run(m)
                full=[];partial=[]
                for j,a in enumerate(['local','whole']):
                    col=[matrix[2*i+j] for i in range(3)]
                    if allowed[j] and all(x=='COMPLETE' for x in col):full.append(a)
                    elif allowed[j] and not any(x=='CONFLICT' for x in col):partial.append(a)
                self.assertEqual(r['common_complete'],sorted(full));self.assertEqual(r['common_progress'],sorted(partial))

if __name__=='__main__':unittest.main()
