import sys,unittest,copy,itertools,xml.etree.ElementTree as E
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from logic_engine import build,verify,simulate,SVG,LogicError
from text_fit import measure,place_labels
from axonometric import draw_exploded,verify_exploded
from publishing import bind,verify_binding
from tempfile import TemporaryDirectory
MODEL={'inputs':['p','a','b','c'],'gates':[{'id':'t','kind':'AND','inputs':['b','c']},{'id':'u','kind':'OR','inputs':['a','t']},{'id':'S','kind':'AND','inputs':['p','u']}],'outputs':['S']}
class Logic(unittest.TestCase):
 def setUp(self): self.svg,self.layout=build(MODEL)
 def mutate(self,f):
  root=E.fromstring(self.svg);f(root);return E.tostring(root,encoding='unicode')
 def reject(self,f): self.assertFalse(verify(self.mutate(f),MODEL,self.layout)['pass'])
 def test_good(self): self.assertTrue(verify(self.svg,MODEL,self.layout)['pass'])
 def test_truth(self):
  for p,a,b,c in itertools.product((0,1),repeat=4):self.assertEqual(simulate(MODEL,dict(p=p,a=a,b=b,c=c))['S'],int(p and (a or b and c)))
 def test_remove_wire(self): self.reject(lambda r:r.remove(next(x for x in r if x.tag==SVG+'line')))
 def test_hide_wire(self): self.reject(lambda r:next(x for x in r if x.tag==SVG+'line').set('opacity','0'))
 def test_wrong_gate(self): self.reject(lambda r:setattr(next(x for x in r if x.get('id')=='t-symbol'),'text','≥1'))
 def test_remove_gate(self): self.reject(lambda r:r.remove(next(x for x in r if x.get('id')=='t-body')))
 def test_extra_junction(self):
  def change(r):
   x,y=self.layout['crossings'][0];E.SubElement(r,SVG+'circle',{'cx':str(x),'cy':str(y),'r':'3','fill':'#111'})
  self.reject(change)
 def test_wrong_terminal_label(self): self.reject(lambda r:setattr(next(x for x in r if x.get('id')=='p-label'),'text','a'))
 def test_bad_model(self):
  m=copy.deepcopy(MODEL);m['gates'][0]['inputs'][0]='unknown'
  with self.assertRaises(LogicError):build(m)
 def test_reject_cycles(self):
  m=copy.deepcopy(MODEL);m['gates'][0]['inputs'][0]='S'
  with self.assertRaises(LogicError):build(m)
 def test_negated_gates(self):
  m={'inputs':['a','b'],'gates':[{'id':'x','kind':'NAND','inputs':['a','b']},{'id':'S','kind':'NOT','inputs':['x']}],'outputs':['S']};s,l=build(m);self.assertTrue(verify(s,m,l)['pass']);self.assertEqual(simulate(m,{'a':1,'b':1})['S'],1)
  r=E.fromstring(s);r.remove(next(x for x in r if x.get('id')=='x-invert'));self.assertFalse(verify(E.tostring(r,encoding='unicode'),m,l)['pass'])
 def test_multioutput(self):
  m={'inputs':['a','b'],'gates':[{'id':'X','kind':'XOR','inputs':['a','b']},{'id':'Y','kind':'NOR','inputs':['a','b']}],'outputs':['X','Y']};s,l=build(m);self.assertTrue(verify(s,m,l)['pass'])
class Geometry(unittest.TestCase):
 def setUp(self):self.parts=[{'id':'base','label':'القاعدة','x':0,'y':0,'z':0,'w':80,'d':50,'h':10},{'id':'plate','label':'الصفيحة','x':5,'y':5,'z':10,'w':70,'d':40,'h':8},{'id':'cover','label':'الغطاء','x':0,'y':0,'z':18,'w':80,'d':50,'h':12}];self.s,self.m=draw_exploded(self.parts,24)
 def test_good(self):self.assertTrue(verify_exploded(self.s,self.parts,self.m)['pass'])
 def test_corrupt_polygon(self):
  root=E.fromstring(self.s);p=next(x for x in root.iter() if x.tag==SVG+'polygon');p.set('points','0,0 20,0 0,20');self.assertFalse(verify_exploded(E.tostring(root,encoding='unicode'),self.parts,self.m)['pass'])
 def test_wrong_z(self):
  p=copy.deepcopy(self.parts);p[1]['z']=12;self.assertFalse(verify_exploded(self.s,p,self.m)['pass'])
 def test_bad_size(self):
  p=copy.deepcopy(self.parts);p[0]['h']=0
  with self.assertRaises(ValueError):draw_exploded(p,24)
class Text(unittest.TestCase):
 def test_actual_overflow(self):
  s='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 150"><rect x="0" y="0" width="400" height="150" fill="white"/></svg>'
  l=[{'id':'bad','x':5,'y':5,'w':40,'h':20,'font_pt':12,'segments':[{'text':'محطة مراقبة المنتجات الصناعية','dir':'rtl'}]}]
  self.assertFalse(measure(s,l,150)['pass']);l[0].update(w=350,h=60);self.assertTrue(measure(s,l,150)['pass'])
 def test_placement(self):
  self.assertEqual(place_labels([{'id':'x','w':30,'h':10,'candidates':[[0,0],[50,0]]}],100,100,[(0,0,40,20)])['x'],[50,0])
 def test_impossible(self):
  with self.assertRaises(ValueError):place_labels([{'id':'x','w':30,'h':10,'candidates':[[0,0]]}],100,100,[(0,0,40,20)])
class Delivery(unittest.TestCase):
 def test_stale(self):
  with TemporaryDirectory() as d:
   p=Path(d)/'a';q=Path(d)/'b';p.write_text('source');q.write_text('export');m=bind(p,q);self.assertTrue(verify_binding(p,q,m));p.write_text('changed');self.assertFalse(verify_binding(p,q,m))
if __name__=='__main__':unittest.main()
