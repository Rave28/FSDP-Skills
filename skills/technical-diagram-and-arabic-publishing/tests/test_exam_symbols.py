import sys,unittest,itertools,xml.etree.ElementTree as E
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from logic_engine import SVG,simulate,build
from contact_ladder import draw_ladder
from exam_symbols import american,verify_american,blade_switches,verify_switches,compact_demo
M={'inputs':['p','a','b','c'],'gates':[{'id':'t','kind':'AND','inputs':['b','c']},{'id':'u','kind':'OR','inputs':['a','t']},{'id':'S','kind':'AND','inputs':['p','u']}],'outputs':['S']}
B=[[[('p',1)]],[[('a',1)],[('b',1),('c',1)]]]
class Symbols(unittest.TestCase):
 def mutate(self,s,pred,fn):
  r=E.fromstring(s);fn(r,next(e for e in r if pred(e)));return E.tostring(r,encoding='unicode')
 def test_all_gate_families(self):
  for k in ['AND','OR','NAND','NOR','XOR','NOT']:
   m={'inputs':['a'] if k=='NOT' else ['a','b'],'gates':[{'id':'S','kind':k,'inputs':['a'] if k=='NOT' else ['a','b']}],'outputs':['S']}
   s,l=american(m);r=E.fromstring(s);self.assertTrue(verify_american(s,m,l)['pass'],k);self.assertEqual(next(e for e in r if e.get('id')=='S-body').tag,SVG+'path');self.assertFalse(any(e.get('id')=='S-symbol' for e in r))
 def test_compact(self):
  s,l=compact_demo(M);self.assertTrue(verify_american(s,M,l)['pass']);self.assertEqual(l['viewBox'][2],720)
 def test_wrong_gate_shape(self):
  s,l=american(M);self.assertFalse(verify_american(self.mutate(s,lambda e:e.get('id')=='u-body',lambda r,e:e.set('d','M0 0 L1 1')),M,l)['pass'])
 def test_wire_removed(self):
  s,l=american(M);self.assertFalse(verify_american(self.mutate(s,lambda e:e.tag==SVG+'line' and e.get('id') is None,lambda r,e:r.remove(e)),M,l)['pass'])
 def test_inversion_removed(self):
  m={'inputs':['a','b'],'gates':[{'id':'S','kind':'NAND','inputs':['a','b']}],'outputs':['S']};s,l=american(m);self.assertFalse(verify_american(self.mutate(s,lambda e:e.get('id')=='S-invert',lambda r,e:r.remove(e)),m,l)['pass'])
 def test_old_iec_rejected(self):
  s,l=build(M);self.assertFalse(verify_american(s,M,l)['pass'])
 def test_switch_truth(self):
  s=blade_switches(B);v=verify_switches(s,B);self.assertTrue(v['pass']);self.assertEqual(len(v['cases']),16)
  for row in v['cases']:
   d=row['bits'];self.assertEqual(row['actual'],int(d['p'] and (d['a'] or d['b'] and d['c'])))
 def test_no_nc(self):
  b=[[[('a',0),('b',1)]]];s=blade_switches(b);v=verify_switches(s,b);self.assertTrue(v['pass']);self.assertEqual([x['actual'] for x in v['cases']],[0,1,0,0])
 def test_wrong_blade(self):
  s=blade_switches(B);self.assertFalse(verify_switches(self.mutate(s,lambda e:e.get('id')=='c0-0-0-blade',lambda r,e:e.set('y2',e.get('y1'))),B)['pass'])
 def test_old_contacts_rejected(self):
  s,_=draw_ladder(B);self.assertFalse(verify_switches(s,B)['pass'])
 def test_switch_wire_removed(self):
  s=blade_switches(B);self.assertFalse(verify_switches(self.mutate(s,lambda e:e.tag==SVG+'line' and e.get('id') is None,lambda r,e:r.remove(e)),B)['pass'])
