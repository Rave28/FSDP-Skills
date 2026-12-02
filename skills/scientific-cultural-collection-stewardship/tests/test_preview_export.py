import unittest,json,sys,copy
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R/'scripts'))
from preview_export import export
from collection import solve

def load():return json.loads((R/'examples/rain-gauge-catalog.json').read_text())
class Preview(unittest.TestCase):
 def test_only_display(self):
  a=export(load());self.assertEqual(a['display_preview'],solve(load())['display_preview']);self.assertNotIn('internal_review',a);self.assertNotIn('records_kept_distinct',a)
 def test_hidden_noninterference(self):
  d=load();a=export(d);d['assertions'][3]['value']='secret-other';d['assertions'].append({'id':'new','subject':'gauge','source':'private_note','field':'manufacture_year','value':'1999','kind':'reported'});self.assertEqual(a,export(d))
 def test_hidden_record_count(self):
  d=load();a=export(d);d['records'].append({'id':'secret-record','kind':'document','title':'SECRET','parents':[],'preview_scopes':[],'locator':'hidden'});self.assertEqual(a,export(d))
 def test_revoke(self):
  d=load();a=export(d);d['records'][3]['preview_scopes']=[];b=export(d);self.assertNotEqual(a['display_sha256'],b['display_sha256']);self.assertIsNone(b['display_preview'][0]['media'])
 def test_kind(self):self.assertEqual(export(load())['display_preview'][2]['media']['label'],'Model output, not measured evidence')
 def test_not_publication(self):self.assertEqual(export(load())['authority'],'PREVIEW_ONLY_NOT_PUBLICATION')
 def test_invalid_graph(self):
  d=load();d['records'][0]['parents']=['photo'];self.assertRaises(ValueError,export,d)
