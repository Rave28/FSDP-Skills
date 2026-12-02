import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from locale_timing import schedule

def case():
    return {'duration_ms':12000,'min_gap_ms':250,'locale':'fr','cues':[{'id':'c1','claim_ids':['count'],'earliest_ms':0,'latest_end_ms':5000,'duration_upper_ms':3400,'basis':'measured'}, {'id':'c2','claim_ids':['caveat'],'earliest_ms':3500,'latest_end_ms':12000,'duration_upper_ms':4800,'basis':'bounded_estimate'}]}
class TestTiming(unittest.TestCase):
    def test_earliest_witness(self):
        r=schedule(case()); self.assertEqual(r['status'],'CONDITIONAL_FIT'); self.assertEqual(r['schedule'][1]['start_ms'],3650)
    def test_locked_cut_failure(self):
        c=case(); c['cues'][0]['latest_end_ms']=3000; r=schedule(c); self.assertEqual(r['status'],'INFEASIBLE_FIXED_ORDER'); self.assertEqual(r['obstruction']['cue'],'c1')
    def test_shared_gap_conflict(self):
        c=case(); c['cues'][1]['latest_end_ms']=8200; self.assertEqual(schedule(c)['status'],'INFEASIBLE_FIXED_ORDER')
    def test_missing_duration_not_fit(self):
        c=case(); c['cues'][0]['duration_upper_ms']=None; c['cues'][0]['basis']='unmeasured'; self.assertEqual(schedule(c)['status'],'UNRESOLVED_DURATION')
    def test_measured_still_not_rendered(self):
        c=case(); c['cues'][1]['basis']='measured'; self.assertEqual(schedule(c)['status'],'MEASURED_DURATION_FIT')
    def test_duplicate_cue(self):
        c=case(); c['cues'][1]['id']='c1'; self.assertRaises(ValueError,schedule,c)
    def test_nonpositive_duration(self):
        c=case(); c['cues'][0]['duration_upper_ms']=0; self.assertRaises(ValueError,schedule,c)
    def test_outside_timeline(self):
        c=case(); c['cues'][1]['latest_end_ms']=13000; self.assertRaises(ValueError,schedule,c)
    def test_boolean_not_timestamp(self):
        c=case(); c['duration_ms']=True; self.assertRaises(ValueError,schedule,c)
    def test_claim_ids_preserved(self): self.assertEqual(schedule(case())['schedule'][1]['claim_ids'],['caveat'])
if __name__=='__main__': unittest.main()
