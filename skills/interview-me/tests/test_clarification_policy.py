import copy,json,sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from clarification_policy import plan
from intent_frontier import digest,evaluate

def model():
 ids=['a','b','c','d'];actions=[{'id':x,'description':x,'admission':'LOCAL_ALLOWED','availability':'READY'} for x in ids]
 readings=[{'id':x,'basis':'declared example','target':x,'outcomes':{y:'COMPLETE' if y==x else 'CONFLICT' for y in ids}} for x in ids]
 def q(n,ans):return {'id':n,'kind':'CLARIFY_USER','description':n,'availability':'READY','answers':ans}
 return {'schema_version':1,'scope':{'project':'example','branch':'main','goal_revision':'r1','request_sha256':'a'*64},'coverage':'DECLARED_MENU','readings':readings,'actions':actions,'probes':[q('route',{'left':['a','b'],'right':['c','d']}),q('left',{'a':['a','c','d'],'b':['b','c','d']}),q('right',{'c':['c','a','b'],'d':['d','a','b']})]}
def run(m,b=3,goal='COMPLETE',obs=None):
 pin=digest(m);return plan(m,{'model_sha256':pin,'answers':obs or []},pin,b,goal)
class Clarification(unittest.TestCase):
 def test_adaptive_two_questions_vs_fixed_three(self):
  r=run(model());self.assertEqual(r['minimum_worst_case_questions'],2);self.assertEqual(r['minimum_fixed_questions'],3);self.assertEqual(r['policy'][r['root']]['question'],'route')
 def test_noninformative_answer_must_be_covered(self):
  m=model();m['probes'][0]['answers']['unclear']=['a','b','c','d'];self.assertEqual(run(m,2)['status'],'NO_GUARANTEED_PLAN_WITHIN_BUDGET')
 def test_common_progress_needs_no_question(self):
  m=model();m['actions'].append({'id':'common','description':'local prefix','admission':'LOCAL_ALLOWED','availability':'READY'});
  for w in m['readings']:w['outcomes']['common']='ADVANCES'
  r=run(m,goal='PROGRESS');self.assertEqual(r['minimum_worst_case_questions'],0);self.assertEqual(r['policy'][r['root']]['actions'],['common']);self.assertEqual(run(m)['minimum_worst_case_questions'],2)
 def test_no_authority_from_answers(self):
  m=model();m['actions'][0]['admission']='EXTERNAL_PREFLIGHT';r=run(m);self.assertEqual(r['status'],'NO_GUARANTEED_PLAN_WITHIN_BUDGET');self.assertFalse(r['authorization_granted'])
 def test_open_menu_does_not_emit_policy(self):
  m=model();m['coverage']='OPEN';r=run(m);self.assertEqual(r['status'],'CONDITIONAL_MENU');self.assertNotIn('policy',r)
 def test_source_recovery_before_questions(self):
  m=model();m['probes'][0]['kind']='RECOVER_SOURCE';self.assertEqual(run(m)['status'],'RECOVER_SOURCE_FIRST')
 def test_use_actual_bound_observation(self):
  r=run(model(),obs=[{'probe':'route','answer':'left','evidence_ref':'example:observed'}]);self.assertEqual(r['minimum_worst_case_questions'],1);self.assertEqual(r['policy'][r['root']]['question'],'left')
 def test_unmodeled_actual_answer(self):
  r=run(model(),obs=[{'probe':'route','answer':'new goal','evidence_ref':'example:observed'}]);self.assertEqual(r['status'],'REVIEW_MODEL')
 def test_same_hard_budget_for_fixed_and_adaptive(self):
  r=run(model(),2);self.assertEqual(r['minimum_worst_case_questions'],2);self.assertIsNone(r['minimum_fixed_questions']);self.assertEqual(r['fixed_comparison_status'],'NO_FIXED_SUBSET_WITHIN_BUDGET')
 def test_policy_replay_over_every_declared_joint_answer_history(self):
  m=model();r=run(m);menu={p['id']:p for p in m['probes']};readings={w['id']:w for w in m['readings']};policy=r['policy'];visited=[]
  def visit(state,W,used):
   row=policy[state];self.assertEqual(set(row['readings']),W)
   if 'actions' in row:
    self.assertTrue(row['actions']);self.assertTrue(all(readings[w]['outcomes'][a]=='COMPLETE' for w in W for a in row['actions']));visited.append(len(used));return
   q=row['question'];self.assertNotIn(q,used);answers={a:W&set(s) for a,s in menu[q]['answers'].items() if W&set(s)};self.assertEqual(set(answers),set(row['branches']))
   for a,s in answers.items():visit(row['branches'][a],s,used|{q})
  visit(r['root'],set(readings),set());self.assertEqual(max(visited),r['minimum_worst_case_questions']);self.assertEqual(len(visited),4)
