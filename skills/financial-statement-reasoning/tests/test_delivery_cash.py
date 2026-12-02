import copy,hashlib,json,sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from delivery_cash import analyze,digest

def fixture():
 orders=[dict(id='A',opportunity_id='O1',offer_id='offer',revision='1',price=10,advance=2,earliest=1,due=1),dict(id='B',opportunity_id='O2',offer_id='offer',revision='1',price=5,advance=0,earliest=1,due=2)]
 r=dict(status='DECLARED_ACCEPTANCE_READY',scope='synthetic',authority='NOT_GRANTED',currency='CU',as_of=0,input_sha256='a'*64,orders=[dict(terms=o,terms_sha256=digest({'currency':'CU','terms':o}),status='ADMITTED_DECLARED_ACCEPTANCE',event_ids=['E'+o['id']]) for o in orders])
 world=dict(id='base',available=[['A','B'],['A','B']],advances={'A':{'at':None,'locked':False},'B':{'at':None,'locked':False}},lags={'A':0,'B':0})
 return dict(acceptance=r,acceptance_sha256=digest(r),horizon=2,opening_free_cash=4,costs={'A':6,'B':2},worlds=[world])
def rebind(d):d['acceptance_sha256']=digest(d['acceptance']);return d
def terms(d,i,**kwargs):
 r=d['acceptance']['orders'][i];r['terms'].update(kwargs);r['terms_sha256']=digest({'currency':'CU','terms':r['terms']});rebind(d)
def late(d):d['worlds'][0]['advances']['A']['at']=0;return d
class DeliveryTests(unittest.TestCase):
 def test_baseline_joint_failure(self):
  r=analyze(fixture());self.assertEqual(r['status'],'NO_POLICY_AT_OPENING_CASH');self.assertEqual(r['minimum_opening']['adaptive'],6)
 def test_free_advance_repairs(self):
  r=analyze(late(fixture()));self.assertEqual(r['status'],'CONDITIONAL_POLICY_FOUND');self.assertEqual(r['minimum_opening']['adaptive'],4);self.assertEqual(r['replays'][0]['profit'],7);self.assertEqual(r['replays'][0]['closing_free_cash'],11)
 def test_locked_advance_not_repair(self):
  d=late(fixture());d['worlds'][0]['advances']['A']['locked']=True;r=analyze(d);self.assertEqual(r['minimum_opening']['adaptive'],6)
 def test_late_advance_not_available_at_start(self):
  d=fixture();d['worlds'][0]['advances']['A']['at']=1;self.assertEqual(analyze(d)['minimum_opening']['adaptive'],6)
 def test_late_balance_receipt(self):
  d=late(fixture());d['worlds'][0]['lags']['A']=2;r=analyze(d);self.assertEqual(r['minimum_opening']['adaptive'],6)
 def test_profit_receivable_distinction(self):
  d=late(fixture());d['opening_free_cash']=6;d['worlds'][0]['lags']['A']=2;r=analyze(d);self.assertEqual(r['replays'][0]['profit'],7);self.assertEqual(r['replays'][0]['closing_receivable'],8);self.assertEqual(r['replays'][0]['closing_free_cash'],5)
 def test_stale_acceptance(self):
  d=fixture();d['acceptance']['orders'][0]['terms']['price']=100;self.assertRaises(ValueError,analyze,d)
 def test_held_acceptance(self):
  d=fixture();d['acceptance']['status']='HELD_INPUT';d['acceptance']['orders'][0].update(status='HELD_NO_AVAILABLE_RECORD',event_ids=[]);rebind(d);self.assertEqual(analyze(d)['status'],'HELD_ACCEPTANCE')
 def test_modified_terms_internal_digest(self):
  d=fixture();d['acceptance']['orders'][0]['terms']['price']=100;rebind(d);self.assertRaises(ValueError,analyze,d)
 def test_cost_coverage(self):
  d=fixture();d['costs'].pop('B');self.assertRaises(ValueError,analyze,d)
 def test_mismatched_world(self):
  d=fixture();d['worlds'][0]['lags'].pop('A');self.assertRaises(ValueError,analyze,d)
 def test_financing_cannot_repair_no_capacity(self):
  d=fixture();d['worlds'][0]['available']=[['B'],['B']];self.assertIsNone(analyze(d)['minimum_opening']['adaptive'])
 def test_adaptive_vs_fixed(self):
  d=fixture();terms(d,0,due=2);d['opening_free_cash']=6;d['worlds'][0]['available']=[['A'],['B']];d['worlds'].append(dict(copy.deepcopy(d['worlds'][0]),id='other',available=[['B'],['A']]));r=analyze(d);self.assertEqual(r['status'],'CONDITIONAL_POLICY_FOUND');self.assertIsNone(r['minimum_opening']['fixed']);self.assertEqual({tuple(x['schedule']) for x in r['replays']},{('A','B'),('B','A')})
 def test_hidden_future_not_policy(self):
  d=fixture();terms(d,0,due=2);d['opening_free_cash']=20;d['worlds'][0]['available']=[['A','B'],['B']];d['worlds'].append(dict(copy.deepcopy(d['worlds'][0]),id='other',available=[['A','B'],['A']]));r=analyze(d);self.assertEqual(r['status'],'NO_POLICY_AT_ANY_OPENING_CASH_IN_MODEL');self.assertEqual(r['worldwise_feasible_at_opening'],{'base':True,'other':True})
 def test_no_double_count_late_advance(self):
  d=fixture();d['opening_free_cash']=6;d['worlds'][0]['advances']['A']['at']=1;r=analyze(d);self.assertEqual(r['replays'][0]['closing_free_cash'],13)
 def test_restricted_released_after_delivery(self):
  d=late(fixture());d['opening_free_cash']=6;d['worlds'][0]['advances']['A']['locked']=True;r=analyze(d);self.assertEqual(r['replays'][0]['closing_restricted_cash'],0);self.assertEqual(r['replays'][0]['closing_free_cash'],13)
 def test_current_slot_receipt_observed(self):
  d=fixture();terms(d,0,due=2);d['worlds'][0]['available']=[['A','B'],['A']];d['worlds'][0]['lags']['B']=0;d['worlds'].append(dict(copy.deepcopy(d['worlds'][0]),id='early',available=[['A'],['B']],advances={'A':{'at':0,'locked':False},'B':{'at':None,'locked':False}}));r=analyze(d);self.assertEqual(r['status'],'CONDITIONAL_POLICY_FOUND');self.assertEqual({tuple(x['schedule']) for x in r['replays']},{('A','B'),('B','A')})
 def test_zero_cost_and_price(self):
  d=fixture();terms(d,0,price=0,advance=0);terms(d,1,price=0,advance=0);d['opening_free_cash']=0;d['costs']={'A':0,'B':0};r=analyze(d);self.assertEqual(r['minimum_opening']['adaptive'],0);self.assertEqual(r['replays'][0]['profit'],0)
 def test_repair_at_exact_threshold(self):
  r=analyze(fixture());p=r['funding_repair'];self.assertEqual(p['additional_free_cash'],2);self.assertEqual(p['replays'][0]['schedule'],['A','B']);self.assertTrue(all(e['free_cash']>=0 for e in p['replays'][0]['events']));self.assertEqual(p['authority'],'NOT_GRANTED')
 def test_no_funding_repair_for_hidden_future(self):
  d=fixture();terms(d,0,due=2);d['worlds'][0]['available']=[['A','B'],['B']];d['worlds'].append(dict(copy.deepcopy(d['worlds'][0]),id='other',available=[['A','B'],['A']]));self.assertIsNone(analyze(d)['funding_repair'])
 def test_authority_not_granted(self):self.assertEqual(analyze(late(fixture()))['authority'],'NOT_GRANTED')
