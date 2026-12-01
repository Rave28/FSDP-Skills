"""Integration contrasts: a global replacement is not a scoped edge replacement."""
import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from joint_replacement import check
from route_projection import project

def node(i,p,depends=(),assumptions=()):
 return dict(id=i,role=i,provides=p,depends=[dict(node=n,property=k) for n,k in depends],assumptions=list(assumptions),source=dict(id=i,revision='1',locator='synthetic',access='derived',evidence_unit=i))
def common():
 return dict(nodes=[node('A',['p'],assumptions=['old_A']),node('B',['q'],assumptions=['old_B']),node('T',['result'],[('A','p'),('B','q')]),node('AA',['p'],[('B','q')]),node('BB',['q'],[('A','p')]),node('C',['p','q'])],target='T',admitted_assumptions=['old_A','old_B'])
class RewriteModes(unittest.TestCase):
 def test_global_cycle_but_consumer_specific_valid(self):
  g=common();r=check(dict(g,replacements={'A':'AA','B':'BB'}));self.assertEqual(r['status'],'JOINT_CYCLE')
  p=project(dict(g,edits=[dict(consumer='T',old='A',property='p',new='AA'),dict(consumer='T',old='B',property='q',new='BB')]))
  self.assertEqual(p['status'],'BRIDGE_REVIEW_REQUIRED');self.assertEqual(set(p['required_assumptions']),{'old_A','old_B'})
 def test_explicit_global_equivalent_edge_rewire_cycle(self):
  g=common();p=project(dict(g,edits=[dict(consumer='T',old='A',property='p',new='AA'),dict(consumer='T',old='B',property='q',new='BB'),dict(consumer='AA',old='B',property='q',new='BB'),dict(consumer='BB',old='A',property='p',new='AA')]))
  self.assertEqual(p['status'],'CIRCULAR_ROUTE')
 def test_both_global_and_local_repair(self):
  g=common();r=check(dict(g,replacements={'A':'C','B':'C'}));p=project(dict(g,edits=[dict(consumer='T',old='A',property='p',new='C'),dict(consumer='T',old='B',property='q',new='C')]))
  self.assertEqual(set(r['required_nodes']),set(p['reachable_nodes']));self.assertEqual(p['removed_assumptions'],['old_A','old_B']);self.assertEqual(r['authority'],p['authority'])
 def test_no_implicit_mode_conversion(self):
  with self.assertRaises(ValueError):check(dict(common(),replacements={'A':'C'},edits=[]))
  with self.assertRaises((KeyError,ValueError)):project(dict(common(),replacements={'A':'C'}))
 def test_mixed_mode_rejected_even_if_local_edits_valid(self):
  with self.assertRaises(ValueError):project(dict(common(),replacements={'A':'C'},edits=[]))
 def test_global_handoff_binds_exact_input(self):
  g=dict(common(),replacements={'A':'C'});r=check(g);self.assertEqual(r['evidence'],'declared-route-structure');self.assertEqual(r['rewrite_mode'],'global');g['admitted_assumptions'].append('new');self.assertNotEqual(r['input_sha256'],check(g)['input_sha256'])
