import unittest,sys
from pathlib import Path
from fractions import Fraction as F
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from conditional_reopening import fisher,evaluate,digest

def inputs():
 p={'discovery_id':'d','confirmation_id':'c','alpha':'1/20','candidates':[
 {'id':'effect','prior':'DELETED','design':'BLOCKED_RANDOMIZED','timing':'PRE_TREATMENT','blocks':['0','1']},
 {'id':'null','prior':'DELETED','design':'BLOCKED_RANDOMIZED','timing':'PRE_TREATMENT','blocks':['0','1']},
 {'id':'collider','prior':'DELETED','design':'OBSERVATIONAL','timing':'POST_TREATMENT','blocks':['0','1']},
 {'id':'existing','prior':'RETAINED','design':'BLOCKED_RANDOMIZED','timing':'PRE_TREATMENT','blocks':['0','1']}]}
 o={'confirmation_id':'c','tables':{'effect':{'0':[18,2,2,18],'1':[2,18,18,2]},'null':{'0':[10,10,10,10],'1':[10,10,10,10]},'collider':{'0':[18,2,2,18],'1':[2,18,18,2]},'existing':{'0':[18,2,2,18],'1':[18,2,2,18]}}}
 return p,o
class ReopenTests(unittest.TestCase):
 def test_exact_fisher(self):self.assertEqual(fisher([2,0,0,2]),F(1,3))
 def test_ties(self):self.assertEqual(fisher([1,1,1,1]),1)
 def test_degenerate_outcome(self):self.assertEqual(fisher([2,0,2,0]),1)
 def test_absent_assignment(self):
  with self.assertRaises(ValueError):fisher([0,0,2,2])
 def test_bool_rejected(self):
  with self.assertRaises(ValueError):fisher([True,1,2,2])
 def test_reverse_effect(self):
  p,o=inputs();r=evaluate(p,o,digest(p));self.assertEqual(r['results']['effect']['status'],'REOPEN_CAUSAL_EFFECT_REVIEW');self.assertEqual(r['results']['effect']['edge_status'],'NOT_IDENTIFIED');self.assertEqual(r['results']['effect']['pooled_p'],'1')
 def test_null(self):
  p,o=inputs();self.assertEqual(evaluate(p,o,digest(p))['results']['null']['status'],'KEEP_DELETION_PROVISIONAL')
 def test_collider(self):
  p,o=inputs();self.assertEqual(evaluate(p,o,digest(p))['results']['collider']['status'],'HOLD_INELIGIBLE_DESIGN')
 def test_existing(self):
  p,o=inputs();self.assertEqual(evaluate(p,o,digest(p))['results']['existing']['status'],'PRESERVE_RETAINED')
 def test_stale_plan(self):
  p,o=inputs();pin=digest(p);p['alpha']='1/2'
  with self.assertRaises(ValueError):evaluate(p,o,pin)
 def test_reused_sample(self):
  p,o=inputs();p['confirmation_id']='d';o['confirmation_id']='d'
  with self.assertRaises(ValueError):evaluate(p,o,digest(p))
 def test_missing_result(self):
  p,o=inputs();del o['tables']['null'];r=evaluate(p,o,digest(p));self.assertEqual(r['results']['null']['status'],'UNRESOLVED_MISSING_DATA');self.assertEqual(r['family_size'],4)
 def test_wrong_observed_id(self):
  p,o=inputs();o['confirmation_id']='x'
  with self.assertRaises(ValueError):evaluate(p,o,digest(p))
 def test_unplanned_case(self):
  p,o=inputs();o['tables']['extra']=o['tables']['null']
  with self.assertRaises(ValueError):evaluate(p,o,digest(p))
 def test_missing_block(self):
  p,o=inputs();del o['tables']['effect']['1'];self.assertEqual(evaluate(p,o,digest(p))['results']['effect']['status'],'UNRESOLVED_MISSING_DATA')
 def test_unknown_design(self):
  p,o=inputs();p['candidates'][0]['timing']='UNKNOWN';self.assertEqual(evaluate(p,o,digest(p))['results']['effect']['status'],'HOLD_INELIGIBLE_DESIGN')
 def test_observational(self):
  p,o=inputs();p['candidates'][0]['design']='OBSERVATIONAL';self.assertEqual(evaluate(p,o,digest(p))['results']['effect']['status'],'HOLD_INELIGIBLE_DESIGN')
 def test_no_posthoc_strata(self):
  p,o=inputs();o['tables']['effect']['extra']=[1,2,3,4]
  with self.assertRaises(ValueError):evaluate(p,o,digest(p))
 def test_family_adjustment(self):
  p,o=inputs();r=evaluate(p,o,digest(p));s=r['results']['effect'];self.assertEqual(F(s['family_adjusted_p']),min(F(1),8*min(F(x) for x in s['block_p'].values())))
if __name__=='__main__':unittest.main()
