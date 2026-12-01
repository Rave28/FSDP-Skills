import copy,sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from runtime_paths import evaluate,InputError
ROLES=['request','response','view','telemetry']
def fixture():
 c={'run':'r','build':'b2','environment':'local','cases':[{'id':'zero','same':['request_id','item'],'stages':[{'role':'request','match':{'item':'A'}},{'role':'response','match':{'count':0}},{'role':'view','match':{'label':'0 units'}},{'role':'telemetry','match':{'outcome':'known'}}]}]}
 e=[]
 for seq,role,extra in [(1,'request',{}),(2,'response',{'count':0}),(3,'view',{'label':'0 units'}),(4,'telemetry',{'outcome':'known'})]:
  e.append(dict(run='r',build='b2',environment='local',case='zero',attempt='a',seq=seq,role=role,data=dict(request_id='q1',item='A',**extra)))
 return c,e
class Tests(unittest.TestCase):
 def test_match(self):c,e=fixture();self.assertEqual(evaluate(c,e)['status'],'PATHS_MATCH')
 def test_no_observations(self):c,e=fixture();self.assertEqual(evaluate(c,[])['status'],'UNRESOLVED')
 def test_missing_role(self):c,e=fixture();self.assertEqual(evaluate(c,e[:-1])['status'],'UNRESOLVED')
 def test_split_attempt(self):
  c,e=fixture();e[2]['attempt']='other';e[3]['attempt']='other';self.assertEqual(evaluate(c,e)['status'],'UNRESOLVED')
 def test_build_conflict(self):c,e=fixture();e[2]['build']='b1';self.assertEqual(evaluate(c,e)['status'],'CONFLICT')
 def test_environment_conflict(self):c,e=fixture();e[2]['environment']='remote';self.assertEqual(evaluate(c,e)['status'],'CONFLICT')
 def test_run_conflict(self):c,e=fixture();e[2]['run']='previous';self.assertEqual(evaluate(c,e)['status'],'CONFLICT')
 def test_correlation_conflict(self):c,e=fixture();e[3]['data']['request_id']='q2';self.assertEqual(evaluate(c,e)['status'],'CONFLICT')
 def test_missing_correlation(self):c,e=fixture();del e[3]['data']['request_id'];self.assertEqual(evaluate(c,e)['status'],'UNRESOLVED')
 def test_null_zero_distinct(self):c,e=fixture();e[1]['data']['count']=None;self.assertEqual(evaluate(c,e)['status'],'CONFLICT')
 def test_bool_zero_distinct(self):c,e=fixture();e[1]['data']['count']=False;self.assertEqual(evaluate(c,e)['status'],'CONFLICT')
 def test_wrong_order(self):c,e=fixture();e[1]['seq'],e[2]['seq']=e[2]['seq'],e[1]['seq'];self.assertEqual(evaluate(c,e)['status'],'CONFLICT')
 def test_duplicate_role(self):c,e=fixture();e.append(dict(e[1],seq=5));self.assertEqual(evaluate(c,e)['status'],'CONFLICT')
 def test_duplicate_sequence(self):c,e=fixture();e[1]['seq']=1;self.assertRaises(InputError,evaluate,c,e)
 def test_extra_role_not_silently_ignored(self):c,e=fixture();e.append(dict(e[1],seq=5,role='unexpected'));self.assertEqual(evaluate(c,e)['status'],'CONFLICT')
 def test_no_cherry_pick(self):
  c,e=fixture();bad=[dict(x,attempt='b',seq=x['seq']+4) for x in copy.deepcopy(e)];bad[2]['data']['label']='wrong';self.assertEqual(evaluate(c,e+bad)['status'],'CONFLICT')
 def test_partial_attempt_retained(self):
  c,e=fixture();self.assertEqual(evaluate(c,e+[dict(e[0],attempt='b',seq=5)])['status'],'UNRESOLVED')
 def test_invalid_expected_duplicates(self):c,e=fixture();c['cases'][0]['stages'].append(c['cases'][0]['stages'][0]);self.assertRaises(InputError,evaluate,c,e)
 def test_unexpected_case_preserved(self):c,e=fixture();e.append(dict(e[0],case='not-required',seq=5));self.assertEqual(evaluate(c,e)['extra_case_ids'],['not-required'])
 def test_missing_value_not_conflict(self):c,e=fixture();del e[1]['data']['count'];self.assertEqual(evaluate(c,e)['status'],'UNRESOLVED')
if __name__=='__main__':unittest.main()
