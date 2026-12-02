"""Decision-time availability is distinct from the modeled acquisition support."""
import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
try:
    from timed_response import solve
except ModuleNotFoundError:
    solve=None

def case():
    return dict(model=dict(retention=[['1/2',0],['1/2','1/2']],export=[0,'1/2'],loss=[0,0],steps=3,sources=[dict(step=0,node=0),dict(step=0,node=1)],nominal=[4,4],target=dict(kind='stock',step=2,node=0)),cutoff_slot=2,menu=[dict(id='export0',readout=dict(kind='export',step=0),available_slot=1),dict(id='export1',readout=dict(kind='export',step=1),available_slot=2),dict(id='local-late',readout=dict(kind='stock',step=2,node=0),available_slot=3)])

class Tests(unittest.TestCase):
    def go(self,d):self.assertIsNotNone(solve,'timed response operation absent');return solve(d)
    def test_minimum_timely_two_readings(self):
        r=self.go(case());self.assertEqual(r['selected'],['export0','export1']);self.assertEqual(r['late'],['local-late'])
    def test_late_readout_not_admitted(self):
        d=case();d['cutoff_slot']=1;r=self.go(d);self.assertEqual(r['status'],'NO_TIMELY_SUFFICIENT_MENU');self.assertNotEqual(*r['rival_targets'])
    def test_later_cutoff_changes_minimum(self):
        d=case();d['cutoff_slot']=3;self.assertEqual(self.go(d)['selected'],['local-late'])
    def test_impossible_availability_rejected(self):
        d=case();d['menu'][1]['available_slot']=1
        with self.assertRaises(ValueError):self.go(d)
    def test_not_an_actual_observation_receipt(self):
        d=case();d['menu'][0]['value']=0
        with self.assertRaises(ValueError):self.go(d)
