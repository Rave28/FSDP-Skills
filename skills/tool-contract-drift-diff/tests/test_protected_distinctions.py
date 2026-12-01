import unittest
from test_adapter_cases import example, evaluate

class ProtectedDistinctions(unittest.TestCase):
 def bundle(self):
  d=example();d['source']['schema']['properties']['warehouse']['type']=['string','null'];d['cases'].append({'id':'explicit-null','input':{'sku':'A','warehouse':None},'bindings':{},'expect':{'item_id':'A','warehouse_id':None}});d['preserve_source_fields']=['warehouse'];return d
 def test_collapsed_presence(self):
  r=evaluate(self.bundle());self.assertEqual(r['status'],'DISTINCTION_LOST');self.assertEqual(r['collision']['case_ids'],['all','explicit-null'])
 def test_distinct_values(self):
  d=self.bundle();d['cases'].pop();self.assertEqual(evaluate(d)['status'],'CASES_MATCH')
 def test_unprotected_legacy(self):
  d=self.bundle();del d['preserve_source_fields'];self.assertEqual(evaluate(d)['status'],'CASES_MATCH')
 def test_same_protected_projection(self):
  d=self.bundle();d['cases'].pop();d['cases'].append(dict(d['cases'][0],id='repeat'));self.assertEqual(evaluate(d)['status'],'CASES_MATCH')
 def test_unknown_field(self):
  d=self.bundle();d['preserve_source_fields']=['unknown'];self.assertRaises(ValueError,evaluate,d)
 def test_distinct_bindings_not_collision(self):
  d=self.bundle();d['cases'][-1]['bindings']={'context':'other'};self.assertEqual(evaluate(d)['status'],'CASES_MATCH')
