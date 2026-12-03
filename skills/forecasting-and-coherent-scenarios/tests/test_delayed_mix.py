import copy, json, sys, unittest
from fractions import Fraction as F
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from delayed_mix import solve, half_brier

def case():
    return {'outcomes':['a','b'],'eta':'1/2','evaluation_vintage':'first','cutoff':8,'origins':[
        {'origin':0,'target_at':1,'forecasts':{'A':[1,0],'B':[0,1]},'label':{'available_at':4,'outcome':'a','vintage':'first'}},
        {'origin':1,'target_at':2,'forecasts':{'A':[1,0],'B':[0,1]},'label':{'available_at':2,'outcome':'b','vintage':'first'}},
        {'origin':2,'target_at':3,'forecasts':{'A':[1,0],'B':[0,1]},'label':{'available_at':5,'outcome':'b','vintage':'first'}},
        {'origin':4,'target_at':5,'forecasts':{'A':[1,0],'B':[0,1]},'label':{'available_at':6,'outcome':'a','vintage':'first'}}]}

class TestDelayedMix(unittest.TestCase):
    def test_out_of_order_and_equal_time(self):
        r=solve(case()); self.assertEqual(r['lanes'],2); self.assertEqual([x['lane'] for x in r['issued']],[0,1,1,0]); self.assertEqual(r['issued'][2]['weights'],{'A':'1/3','B':'2/3'});self.assertEqual(r['issued'][3]['weights'],{'A':'2/3','B':'1/3'})
    def test_future_label_change_cannot_change_earlier_issuance(self):
        d=case(); a=solve(d);d['origins'][0]['label']['outcome']='b';b=solve(d);self.assertEqual(a['issued'][:3],b['issued'][:3]);self.assertNotEqual(a['issued'][3],b['issued'][3])
    def test_missing_feedback_keeps_lane_busy(self):
        d=case();d['origins'][1]['label']=None;r=solve(d);self.assertEqual(r['lanes'],3);self.assertEqual(r['status'],'PARTIAL_LABELS');self.assertIsNone(r['regret_certificate'])
    def test_no_peeking_future_cutoff(self):
        d=case();d['cutoff']=4;r=solve(d);self.assertEqual(r['scored_origins'],2);self.assertIsNone(r['regret_certificate'])
    def test_invalid_vintage_and_availability(self):
        for field,val in [('vintage','revised'),('available_at',0)]:
            d=case();d['origins'][0]['label'][field]=val
            with self.assertRaises(ValueError):solve(d)
    def test_exact_normalization_and_loss(self):
        r=solve(case());self.assertEqual(half_brier([F(1,2),F(1,2)],0),F(1,4));self.assertTrue(all(sum(map(F,x['mixture']))==1 for x in r['issued']));self.assertEqual(r['status'],'COMPLETE_LABELS')
        for name,cert in r['regret_certificate']['experts'].items():self.assertLessEqual(F(cert['observed_regret']),F(cert['rational_upper']))
    def test_reject_inconsistent_expert_support(self):
        d=case();del d['origins'][1]['forecasts']['A']
        with self.assertRaises(ValueError):solve(d)
    def test_no_future_availability_change(self):
        d=case();a=solve(d);d['origins'][0]['label']['available_at']=7;b=solve(d);self.assertEqual(a['issued'][:3],b['issued'][:3])
if __name__=='__main__':unittest.main()
