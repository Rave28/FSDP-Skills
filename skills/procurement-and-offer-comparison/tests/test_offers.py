import copy,json,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from offers import evaluate

def sample(): return json.loads((ROOT/'examples/clinic.json').read_text())
def row(result,*ids): return next(r for r in result['baskets'] if r['offers']==sorted(ids))
class OfferTests(unittest.TestCase):
 def test_shared_fee_once(self): self.assertEqual(row(evaluate(sample()),'A','B')['cost'],[7200,7200])
 def test_two_tradeoffs(self): self.assertEqual([x['offers'] for x in evaluate(sample())['frontier']],[['A','B'],['C']])
 def test_bundle_valid(self): self.assertEqual(row(evaluate(sample()),'C')['status'],'SUPPORTED_IN_MODEL')
 def test_unknown_not_zero(self): self.assertEqual(row(evaluate(sample()),'D')['status'],'UNRESOLVED')
 def test_expiry_boundary(self): self.assertEqual(row(evaluate(sample()),'F')['status'],'EXCLUDED')
 def test_late_for_one_item(self): self.assertEqual(row(evaluate(sample()),'E')['status'],'EXCLUDED')
 def test_cost_ceiling(self):
  x=sample();x['budget_minor']=7000
  self.assertEqual(row(evaluate(x),'A','B')['status'],'EXCLUDED')
 def test_interval_budget(self):
  x=sample();x['offers'][2]['cost']=[6900,8100]
  self.assertEqual(row(evaluate(x),'C')['status'],'UNRESOLVED')
 def test_validity_unknown(self):
  x=sample();x['offers'][2]['expires']=None
  self.assertEqual(row(evaluate(x),'C')['status'],'UNRESOLVED')
 def test_deadline_uncertain(self):
  x=sample();x['offers'][2]['delivery']=[90,130]
  self.assertEqual(row(evaluate(x),'C')['status'],'UNRESOLVED')
 def test_incompatible(self):
  x=sample();x['incompatible']=[['A','B']]
  self.assertEqual(row(evaluate(x),'A','B')['status'],'EXCLUDED')
 def test_shared_capacity_group(self):
  x=sample();x['offers'][1]['group']='A'
  self.assertEqual(row(evaluate(x),'A','B')['status'],'EXCLUDED')
 def test_no_guarantee_from_partial_supply(self): self.assertEqual(row(evaluate(sample()),'A')['status'],'EXCLUDED')
 def test_missing_fee_definition_rejected(self):
  x=sample();del x['fees']['S1'];self.assertRaises(ValueError,evaluate,x)
 def test_invalid_interval(self):
  x=sample();x['offers'][0]['cost']=[100,99];self.assertRaises(ValueError,evaluate,x)
 def test_duplicate_id(self):
  x=sample();x['offers'][1]['id']='A';self.assertRaises(ValueError,evaluate,x)
 def test_wrong_currency(self):
  x=sample();x['offers'][1]['currency']='EUR';self.assertRaises(ValueError,evaluate,x)
 def test_expired_revision_changes_frontier(self):
  x=sample();x['as_of']=30
  self.assertEqual([a['offers'] for a in evaluate(x)['frontier']],[['A','B']])
 def test_elapsed_deadline_not_bad_input(self):
  x=sample();x['requirements']['jig']['deadline']=20;x['as_of']=30
  self.assertEqual(evaluate(x)['counts']['SUPPORTED_IN_MODEL'],0)
  self.assertIn('jig:INSUFFICIENT_BY_DEADLINE',row(evaluate(x),'A','B')['reasons'])
 def test_extra_does_not_set_completion(self):
  x=sample();x['budget_minor']=20000
  self.assertEqual(row(evaluate(x),'A','B','E')['latest_completion'],150)
if __name__=='__main__': unittest.main()
