import sys, unittest, tempfile, json, copy, importlib.util
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R/'scripts'))
from visual_workbench19 import admit,render_local,exact_print_route
from scene_workbench19 import checked_parts,verify_scene,render_scene
A=R/'assets'/'educational-visuals-r19';REG={a['id']:a for a in json.loads((A/'ASSETS_R19.json').read_text())['assets']}
class TestVisual19(unittest.TestCase):
 def test_documentary(self):self.assertEqual(admit(A,REG['cell'],'learner','observation','observed')['kind'],'documentary')
 def test_generated_not_observation(self):
  with self.assertRaises(ValueError):admit(A,REG['classroom'],'learner','observation','generated')
 def test_generated_not_measurement(self):
  with self.assertRaises(ValueError):admit(A,REG['classroom'],'learner','measurement','generated')
 def test_generated_provenance(self):
  r=copy.deepcopy(REG['classroom']);r['not_documentary']=False
  with self.assertRaises(ValueError):admit(A,r,'learner','context','generated')
 def test_documentary_source(self):
  r=copy.deepcopy(REG['cell']);r.pop('source_locator')
  with self.assertRaises(ValueError):admit(A,r,'learner','observation','photo')
 def test_caption(self):
  with self.assertRaises(ValueError):admit(A,REG['classroom'],'learner','context','')
 def test_role(self):
  with self.assertRaises(ValueError):admit(A,REG['station_logic'],'learner','topology','answer')
 def test_digests(self):
  r=copy.deepcopy(REG['pencil']);r['master_sha256']='0'*64
  with self.assertRaises(ValueError):admit(A,r,'learner','context','icon')
 def test_raster_dpi(self):
  im,rec=render_local(A,REG['classroom'],'learner','context','generated',width_px=1200,printed_width_mm=145,mono=True);self.assertEqual(im.size,(1200,800));self.assertGreater(rec['effective_dpi'],150)
 def test_dpi_reject(self):
  with self.assertRaises(ValueError):render_local(A,REG['cell'],'learner','observation','photo',width_px=550,printed_width_mm=180)
 def test_exact_scale_reject(self):
  with self.assertRaises(ValueError):exact_print_route(A,REG['ramp_exact'],'learner','scale',purpose='measurement',source_width_mm=144,placement_width_mm=100)
 def test_exact_scale_accept(self):self.assertTrue(exact_print_route(A,REG['ramp_exact'],'learner','scale',purpose='measurement',source_width_mm=144,placement_width_mm=144)['pdf_readback_required'])
 def test_native_only(self):
  with self.assertRaises(ValueError):render_local(A,REG['ramp_exact'],'learner','measurement','scale',width_px=1000,printed_width_mm=144)
 def test_3d_duplicate(self):
  s=json.loads((A/'station_geometry.json').read_text());s['parts'].append(s['parts'][0])
  with self.assertRaises(ValueError):checked_parts(s)
 @unittest.skipUnless(importlib.util.find_spec('trimesh'),'optional trimesh')
 def test_glb(self):self.assertEqual(verify_scene(json.loads((A/'station_geometry.json').read_text()),A/'station.glb')['components'],33)
 @unittest.skipUnless(importlib.util.find_spec('trimesh') and importlib.util.find_spec('vtk'),'optional VTK and trimesh')
 def test_generic_view(self):
  s={'units':'mm','parts':[{'id':'plate','shape':'box','size':[50,40,10],'position':[0,0,0],'color':'#8090a0'},{'id':'peg','shape':'cylinder','axis':'z','radius':5,'height':20,'position':[0,0,15],'color':'#daa030'}]}
  with tempfile.TemporaryDirectory() as t:
   out=Path(t)/'new.png';r=render_scene(s,out,[1,-2,1],labels=[{'id':'peg','text':'P','pixel':[60,70]}],size=(800,600));self.assertTrue(out.stat().st_size>1000);self.assertEqual(r['anchors'][0]['id'],'peg')
