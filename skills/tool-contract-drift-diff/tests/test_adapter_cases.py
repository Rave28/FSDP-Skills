import copy,json,sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from adapter_cases import evaluate, validate, adapt, InputError
ROOT=Path(__file__).resolve().parents[1]
def schema(p,r=None):return {'type':'object','properties':p,'required':list(p) if r is None else r,'additionalProperties':False}
def field(t,**kw):return dict(type=t,**kw)
def example():
 return {'source':{'version':'v1','meaning':'stock lookup','effect':'read','scope':'warehouse stock','schema':schema({'sku':field('string'),'warehouse':field('string')},['sku'])},'target':{'version':'v2','meaning':'stock lookup','effect':'read','scope':'warehouse stock','schema':schema({'item_id':field('string'),'warehouse_id':field(['string','null'])})},'mapping':{'item_id':{'from':'sku'},'warehouse_id':{'from':'warehouse','if_missing':None}},'cases':[{'id':'all','input':{'sku':'A'},'bindings':{},'expect':{'item_id':'A','warehouse_id':None}},{'id':'one','input':{'sku':'A','warehouse':'W'},'bindings':{},'expect':{'item_id':'A','warehouse_id':'W'}}]}
class Tests(unittest.TestCase):
 def test_rename_and_nullable(self):self.assertEqual(evaluate(example())['status'],'CASES_MATCH')
 def test_missing_not_null(self):
  d=example(); d['mapping']['warehouse_id']={'from':'warehouse'};self.assertEqual(evaluate(d)['cases'][0]['status'],'NEEDS_BINDING')
 def test_bad_default(self):
  d=example(); d['mapping']['warehouse_id']['if_missing']='W';self.assertEqual(evaluate(d)['cases'][0]['status'],'VALUE_MISMATCH')
 def test_effect_drift(self):
  d=example();d['target']['effect']='write';self.assertEqual(evaluate(d)['status'],'CONTRACT_CHANGE')
 def test_unknown_meaning(self):
  d=example();d['source']['meaning']=None;self.assertEqual(evaluate(d)['status'],'UNRESOLVED_CONTRACT')
 def test_scope_drift(self):
  d=example();d['target']['scope']='all tenants';self.assertEqual(evaluate(d)['status'],'CONTRACT_CHANGE')
 def test_unknown_binding(self):
  d=example();d['mapping']['warehouse_id']={'binding':'scope'};self.assertEqual(evaluate(d)['cases'][0]['status'],'NEEDS_BINDING')
 def test_explicit_binding(self):
  d=example();d['mapping']['warehouse_id']={'binding':'scope'};d['cases']=[dict(d['cases'][0],bindings={'scope':None})];self.assertEqual(evaluate(d)['status'],'CASES_MATCH')
 def test_invalid_source(self):
  d=example();d['cases'][0]['input']['warehouse']=None;self.assertEqual(evaluate(d)['cases'][0]['status'],'SOURCE_REJECTS')
 def test_target_requires_field(self):
  d=example();del d['mapping']['warehouse_id'];self.assertEqual(evaluate(d)['cases'][0]['status'],'TARGET_REJECTS')
 def test_closed_schema(self):self.assertFalse(validate(schema({'id':field('string')}),{'id':'A','extra':1}))
 def test_bool_not_integer(self):self.assertFalse(validate(schema({'n':field('integer')}),{'n':True}))
 def test_enum_type_sensitive(self):self.assertFalse(validate(schema({'n':field(['integer','boolean'],enum=[1])}),{'n':True}))
 def test_null_distinct_from_absent(self):
  s=schema({'x':field(['string','null'])});self.assertTrue(validate(s,{'x':None}));self.assertFalse(validate(s,{}))
 def test_unsupported_schema_fails_closed(self):
  s=schema({'x':{'type':'array'}});self.assertRaises(InputError,validate,s,{'x':[]})
 def test_no_extra_map_fields(self):
  d=example();d['mapping']['wrong']={'literal':1};self.assertRaises(InputError,evaluate,d)
 def test_bad_expectation_rejected(self):
  d=example();d['cases'][0]['expect']={};self.assertRaises(InputError,evaluate,d)
 def test_case_ids_unique(self):
  d=example();d['cases'][1]['id']='all';self.assertRaises(InputError,evaluate,d)
 def test_empty_cases_not_evidence(self):
  d=example();d['cases']=[];self.assertRaises(InputError,evaluate,d)
 def test_mapping_does_not_invent_a_field(self):
  d=example();d['mapping']['item_id']={'from':'not_declared'};self.assertRaises(InputError,evaluate,d)
if __name__=='__main__':unittest.main()
