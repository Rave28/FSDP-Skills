import copy,json,sys,unittest,tempfile,xml.etree.ElementTree as ET
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from build_packet import compile_plan,revision_diff,write_packet

def plan():
 return {'design_id':'card-kit','revision':'r1','parts':[{'id':'carrier','revision':'a','material':'paper card','rect_mm':[12,34,45,150],'label':'Carrier','datum_from_bottom_mm':10},{'id':'scale','revision':'a','material':'paper','rect_mm':[68,34,35,130],'label':'Scale','graduation':{'zero_from_bottom_mm':10,'range_mm':100,'step_mm':10}},{'id':'tag','revision':'a','material':'paper','rect_mm':[115,34,75,30],'label':'Station ID'}], 'steps':[{'id':'s1','action':'install','part':'carrier','present':[],'absent':[],'instruction':'Lay carrier on table.'},{'id':'s2','action':'install','part':'scale','present':['carrier'],'absent':['tag'],'instruction':'Align zero mark to the carrier reference; use removable paper clip.'},{'id':'s3','action':'install','part':'tag','present':['carrier','scale'],'absent':[],'instruction':'Attach the station label with a removable clip.'}], 'checks':[{'id':'scale-check','criterion':'Compare printed distance and datum against admitted reference.','depends_on':['scale','carrier']},{'id':'tag-check','criterion':'Check station identity against visit sheet.','depends_on':['tag']}], 'goal':['carrier','scale','tag'],'fit_pairs':[{'carrier':'carrier','insert':'scale','alignment':'BOTTOM_ALIGNED'}]}
class BuildTests(unittest.TestCase):
 def test_compile(self):
  r=compile_plan(plan());self.assertEqual(r['status'],'DECLARED_LAYOUT_AND_SEQUENCE_CHECKED');self.assertEqual(len(r['checks']),2)
 def test_editable_template(self):
  with tempfile.TemporaryDirectory() as t:
   p=Path(t)/'packet';write_packet(plan(),p);root=ET.parse(p/'template.svg').getroot();self.assertEqual(root.attrib['width'],'210mm');self.assertEqual(root.attrib['height'],'297mm');self.assertTrue((p/'design.json').is_file());self.assertIn('SYNTHETIC', (p/'ASSEMBLY.md').read_text())
 def test_no_overwrite(self):
  with tempfile.TemporaryDirectory() as t:
   with self.assertRaises(FileExistsError):write_packet(plan(),Path(t))
 def test_duplicate(self):
  d=plan();d['parts'].append(d['parts'][0]);self.assertRaises(ValueError,compile_plan,d)
 def test_outside_print_area(self):
  d=plan();d['parts'][0]['rect_mm'][0]=200;self.assertRaises(ValueError,compile_plan,d)
 def test_overlap(self):
  d=plan();d['parts'][1]['rect_mm'][0]=20;self.assertRaises(ValueError,compile_plan,d)
 def test_bad_graduation(self):
  d=plan();d['parts'][1]['graduation']['range_mm']=140;self.assertRaises(ValueError,compile_plan,d)
 def test_bad_order(self):
  d=plan();d['steps'][0],d['steps'][1]=d['steps'][1],d['steps'][0];self.assertRaises(ValueError,compile_plan,d)
 def test_missing_goal(self):
  d=plan();d['steps'].pop();self.assertRaises(ValueError,compile_plan,d)
 def test_unknown_check_dependency(self):
  d=plan();d['checks'][0]['depends_on']=['not-a-part'];self.assertRaises(ValueError,compile_plan,d)
 def test_selective_revision(self):
  a=plan();b=copy.deepcopy(a);b['revision']='r2';b['parts'][1]['revision']='b';b['parts'][1]['rect_mm'][3]=140;b['parts'][1]['graduation']['range_mm']=110
  r=revision_diff(a,b);self.assertEqual(r['changed_parts'],['scale']);self.assertEqual(r['reinspect'],['scale-check']);self.assertEqual(r['retainable_checks'],['tag-check'])
 def test_part_revision_reuse(self):
  a=plan();b=copy.deepcopy(a);b['revision']='r2';b['parts'][1]['material']='different paper';self.assertRaises(ValueError,revision_diff,a,b)
 def test_same_design_revision_changed(self):
  a=plan();b=copy.deepcopy(a);b['checks'][0]['criterion']='changed';self.assertRaises(ValueError,revision_diff,a,b)
 def test_check_spec_change(self):
  a=plan();b=copy.deepcopy(a);b['revision']='r2';b['checks'][0]['criterion']='additional reference';self.assertEqual(revision_diff(a,b)['reinspect'],['scale-check'])
 def test_assembly_change_needs_reinspection(self):
  a=plan();b=copy.deepcopy(a);b['revision']='r2';b['steps'][1]['instruction']='Changed scale seating datum';self.assertEqual(revision_diff(a,b)['reinspect'],['scale-check','tag-check'])
 def test_malformed_number(self):
  d=plan();d['parts'][0]['rect_mm'][2]=True;self.assertRaises(ValueError,compile_plan,d)

 def test_both_reference_axes(self):
  with tempfile.TemporaryDirectory() as t:
   p=Path(t)/'packet';write_packet(plan(),p);root=ET.parse(p/'template.svg').getroot();ids={v.get('id') for v in root.iter()};self.assertIn('print-reference',ids);self.assertIn('print-reference-y',ids)

 def test_datum_alignment(self):
  d=plan();d['parts'][0]['datum_from_bottom_mm']=11;self.assertRaises(ValueError,compile_plan,d)
 def test_planar_fit(self):
  d=plan();d['parts'][0]['rect_mm'][2]=34;self.assertRaises(ValueError,compile_plan,d)
 def test_datum_mark(self):
  with tempfile.TemporaryDirectory() as t:
   p=Path(t)/'packet';write_packet(plan(),p);root=ET.parse(p/'template.svg').getroot();self.assertEqual([v.get('data-datum-from-bottom-mm') for v in root.iter() if v.get('data-datum-from-bottom-mm')],['10'])
