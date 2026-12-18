import sys,unittest,json,base64,copy,xml.etree.ElementTree as E
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from shaded_structure import admit_r08,check_shaded
from structural_panel import REQUIRED,PANEL_IDS
M=json.loads((ROOT/'assets/r08-filling-model.json').read_text())
# Valid embedded one-pixel PNG is a synthetic contract fixture, not a CAD result.
PNG=base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+jM1sAAAAASUVORK5CYII=')
S='{http://www.w3.org/2000/svg}'
def fixture():
 r=E.Element(S+'svg');E.SubElement(r,S+'image',href='data:image/png;base64,'+base64.b64encode(PNG).decode())
 for k in REQUIRED:E.SubElement(r,S+'g',{'data-component':k})
 p=E.SubElement(r,S+'g',{'id':'panel','data-status':'illustrative-not-wiring'})
 for k in PANEL_IDS:E.SubElement(p,S+'g',{'data-panel-control':k})
 for k in ['KM1 KM2','KV','dA dB']:E.SubElement(r,S+'g',{'data-detail':k})
 return r
class ShadedContract(unittest.TestCase):
 def test_bound_source(self):admit_r08(M)
 def test_reject_changed_geometry(self):
  m=copy.deepcopy(M);m['length']=400
  with self.assertRaises(ValueError):admit_r08(m)
 def test_reject_changed_component(self):
  m=copy.deepcopy(M);m['components']['A']['anchor'][0]+=1
  with self.assertRaises(ValueError):admit_r08(m)
 def test_contract(self):self.assertTrue(check_shaded(E.tostring(fixture(),encoding='unicode'),M,PNG)['pass'])
 def test_wrong_image(self):self.assertFalse(check_shaded(E.tostring(fixture(),encoding='unicode'),M,PNG+b'changed')['pass'])
 def test_missing_control(self):
  r=fixture();p=next(e for e in r if e.get('id')=='panel');p.remove(p[0]);self.assertFalse(check_shaded(E.tostring(r,encoding='unicode'),M,PNG)['pass'])
 def test_missing_component(self):
  r=fixture();r.remove(next(e for e in r if e.get('data-component')=='a'));self.assertFalse(check_shaded(E.tostring(r,encoding='unicode'),M,PNG)['pass'])
