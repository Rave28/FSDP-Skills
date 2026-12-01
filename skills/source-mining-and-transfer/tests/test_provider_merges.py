import unittest
from test_rewrite_modes import common,node
from joint_replacement import check
from route_projection import project
class MergeDiagnostics(unittest.TestCase):
 def test_distinct_properties_common_provider(self):
  g=common();a=check(dict(g,replacements={'A':'C','B':'C'}));b=project(dict(g,edits=[dict(consumer='T',old='A',property='p',new='C'),dict(consumer='T',old='B',property='q',new='C')]))
  self.assertEqual(a['provider_merges'],b['provider_merges']);self.assertEqual(a['provider_merges'],[dict(consumer='T',provider='C',original_providers=['A','B'],properties=['p','q'])]);self.assertIn('PROVIDER_MERGE_REVIEW',a['issues']);self.assertIn('PROVIDER_MERGE_REVIEW',b['issues'])
 def test_same_property_coalescence(self):
  g=common();g['nodes'][1]['provides']=['p'];g['nodes'][2]['depends'][1]['property']='p';g['nodes'][3]['depends'][0]['property']='p';g['nodes'][4]['provides']=['p'];a=check(dict(g,replacements={'A':'C','B':'C'}));b=project(dict(g,edits=[dict(consumer='T',old=o,property='p',new='C') for o in ('A','B')]))
  self.assertEqual(a['coalesced_edges'],b['coalesced_edges']);self.assertEqual(a['coalesced_edges'],[dict(consumer='T',provider='C',property='p',occurrences=2)])
 def test_no_merge_different_providers(self):
  g=common();a=check(dict(g,replacements={'A':'C'}));self.assertEqual(a['provider_merges'],[])
 def test_existing_same_provider_not_new_merge(self):
  g=dict(nodes=[node('A',['p','q']),node('C',['p','q']),node('T',['result'],[('A','p'),('A','q')])],target='T',admitted_assumptions=[])
  self.assertEqual(check(dict(g,replacements={'A':'C'}))['provider_merges'],[])
 def test_cycle_primary_status_retained(self):self.assertEqual(check(dict(common(),replacements={'A':'AA','B':'BB'}))['status'],'JOINT_CYCLE')
