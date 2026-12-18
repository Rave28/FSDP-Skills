import unittest,sys,xml.etree.ElementTree as ET
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from structural_panel import draw_filling,check_figure,REQUIRED
MODEL={'family':'filling','components':{k:{'valid':True} for k in REQUIRED}}
class StructuralPanel(unittest.TestCase):
 def test_complete(self):
  svg=draw_filling(MODEL); self.assertTrue(check_figure(svg,MODEL)['pass'])
 def test_missing_source_element(self):
  m={'family':'filling','components':dict(MODEL['components'])}; del m['components']['p']
  with self.assertRaises(ValueError): draw_filling(m)
 def test_panel_omitted(self):
  r=ET.fromstring(draw_filling(MODEL)); r.remove(next(e for e in r if e.get('id')=='panel'))
  self.assertFalse(check_figure(ET.tostring(r,encoding='unicode'),MODEL)['pass'])
 def test_studied_component_omitted(self):
  r=ET.fromstring(draw_filling(MODEL)); r.remove(next(e for e in r if e.get('data-component')=='b'))
  self.assertFalse(check_figure(ET.tostring(r,encoding='unicode'),MODEL)['pass'])
 def test_different_system_refused(self):
  with self.assertRaises(ValueError): draw_filling({'family':'inspection','components':MODEL['components']})
 def test_proposed_panel_not_source_topology(self):
  r=ET.fromstring(draw_filling(MODEL)); panel=next(e for e in r if e.get('id')=='panel');self.assertEqual(panel.get('data-status'),'illustrative-not-wiring')
 def test_no_empty_panel(self):
  r=ET.fromstring(draw_filling(MODEL)); panel=next(e for e in r if e.get('id')=='panel'); panel.clear();panel.set('id','panel');panel.set('data-status','illustrative-not-wiring');self.assertFalse(check_figure(ET.tostring(r,encoding='unicode'),MODEL)['pass'])
