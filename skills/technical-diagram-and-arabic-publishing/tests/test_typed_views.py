import unittest,sys,json,xml.etree.ElementTree as E
from pathlib import Path
from tempfile import TemporaryDirectory
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from contact_ladder import draw_ladder,verify_ladder
from logic_engine import SVG
from drawing_ir import create,validate,import_drawio
from cad_components import motor,sensor,actuator,prism
XML='<mxfile><diagram><mxGraphModel><root><mxCell id="0"/><mxCell id="1" parent="0"/><mxCell id="a" parent="1" vertex="1" value="مرحلة أولى"/><mxCell id="b" parent="1" vertex="1" value="مرحلة ثانية"/><mxCell id="e" edge="1" parent="1" source="a" target="b" value="نقل"/></root></mxGraphModel></diagram></mxfile>'
class Import(unittest.TestCase):
 def test_preserve(self):r=import_drawio(XML);self.assertEqual(r['edges'],[{'id':'e','source':'a','target':'b','label':'نقل'}]);self.assertEqual(r['nodes'][0]['label'],'مرحلة أولى')
 def test_missing_endpoint(self):
  with self.assertRaises(ValueError):import_drawio(XML.replace('target="b"','target="z"'))
 def test_compressed_refused(self):
  with self.assertRaises(ValueError):import_drawio('<mxfile><diagram>opaque</diagram></mxfile>')
 def test_group_refused(self):
  with self.assertRaises(ValueError):import_drawio(XML.replace('parent="1" vertex="1"','parent="a" vertex="1"',1))
 def test_dtd_refused(self):
  with self.assertRaises(ValueError):import_drawio('<!DOCTYPE a><a/>')
class Ladder(unittest.TestCase):
 def setUp(self):self.b=[[[('p',1)]],[[('a',1)],[('b',1),('c',1)]]];self.s,self.m=draw_ladder(self.b)
 def test_cases(self):r=verify_ladder(self.s,self.b);self.assertTrue(r['pass']);self.assertEqual(len(r['cases']),16)
 def test_wire_removed(self):r=E.fromstring(self.s);r.remove(next(e for e in r if e.tag==SVG+'line' and e.get('id') is None));self.assertFalse(verify_ladder(E.tostring(r,encoding='unicode'),self.b)['pass'])
 def test_contact_polarity(self):self.assertFalse(verify_ladder(self.s,[[[('p',0)]],self.b[1]])['pass'])
 def test_nc(self):b=[[[('p',0)]]];s,_=draw_ladder(b);r=verify_ladder(s,b);self.assertTrue(r['pass']);self.assertEqual([x['actual'] for x in r['cases']],[1,0])
class Registry(unittest.TestCase):
 def test_identity(self):
  with TemporaryDirectory() as d:
   p=Path(d);(p/'s.json').write_text(json.dumps({'system_id':'X','components':[{'id':'a'}]}));(p/'a.svg').write_text('a');v={'id':'a','kind':'industrial','audience':'public','component_ids':['a'],'file':'a.svg'};r=create(p,'s.json',[v]);self.assertTrue(validate(p,r)['pass']);(p/'a.svg').write_text('b')
   with self.assertRaises(ValueError):validate(p,r)
 def test_solution_leak(self):
  with TemporaryDirectory() as d:
   p=Path(d);(p/'s.json').write_text(json.dumps({'system_id':'X','components':[{'id':'a'}]}));(p/'a.svg').write_text('a');v={'id':'a','kind':'logic','audience':'student','component_ids':['a'],'file':'a.svg','solution':True}
   with self.assertRaises(ValueError):create(p,'s.json',[v])
class Cad(unittest.TestCase):
 def test_motor_variant(self):a,_=motor(0,0,0,1,4);b,_=motor(0,0,0,2,7);self.assertTrue(a.isValid() and b.isValid());self.assertGreater(b.BoundingBox().zlen,a.BoundingBox().zlen)
 def test_component_valid(self):self.assertTrue(sensor(0,0,0)[0].isValid());self.assertTrue(actuator(0,0,0)[0].isValid())
 def test_bad_dimension(self):
  with self.assertRaises(ValueError):prism(0,1,1)
if __name__=='__main__':unittest.main()
