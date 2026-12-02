import copy,json,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT/'scripts'))
from story import audit
D=json.loads((ROOT/'examples/listening-station.json').read_text())
class TestStory(unittest.TestCase):
 def test_ends(self):
  r=audit(D); self.assertEqual(set(r['ending_witnesses']),{'Archive of voices','Living circle','Unfinished promise'}); self.assertTrue(r['all_maximal_traces_end'])
 def test_delayed_choice(self): self.assertEqual(audit(D)['ending_witnesses']['Living circle'],['walk','meeting'])
 def test_contrast(self): self.assertTrue(any(x['scene']=='arrival' for x in audit(D)['choice_ending_contrasts']))
 def test_cycle_with_escape(self):
  d=copy.deepcopy(D); d['nodes']['square']['choices'].append({'id':'loop','label':'Wait','to':'square'}); r=audit(d); self.assertTrue(r['reachable_cycle']); self.assertFalse(r['all_maximal_traces_end']); self.assertEqual(r['states_without_ending_route'],0)
 def test_dead(self):
  d=copy.deepcopy(D); d['nodes']['square']['choices']=[]; r=audit(d); self.assertEqual(len(r['nonterminal_dead_ends']),2); self.assertFalse(r['all_maximal_traces_end'])
 def test_bad_target(self):
  d=copy.deepcopy(D); d['nodes']['arrival']['choices'][0]['to']='absent'; self.assertRaises(ValueError,audit,d)
 def test_cosmetic(self):
  d=copy.deepcopy(D); d['nodes']['arrival']['choices'][0]['set']={'invited':True}; r=audit(d); self.assertFalse(any(x['scene']=='arrival' for x in r['choice_ending_contrasts']))
