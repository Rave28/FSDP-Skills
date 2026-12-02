import unittest,sys,random,itertools
from pathlib import Path
from fractions import Fraction as F
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from energy import solve
class Test(unittest.TestCase):
    def test_carnot(self):
        r=solve({'mode':'cycle','reservoirs':[[500,100],[300,-60]],'ambient':300});self.assertEqual(r['work_out_from_energy'],40);self.assertTrue(r['reversible'])
    def test_irreversible(self):
        r=solve({'mode':'cycle','reservoirs':[[500,100],[300,-80]],'ambient':300});self.assertEqual(r['exergy_destruction'],20)
    def test_first_law(self):self.assertEqual(solve({'mode':'cycle','reservoirs':[[500,100],[300,-60]],'ambient':300,'work':39})['status'],'FIRST_LAW_MISMATCH')
    def test_second_law(self):self.assertEqual(solve({'mode':'cycle','reservoirs':[[500,100],[300,-50]],'ambient':300})['status'],'SECOND_LAW_VIOLATION')
    def test_reversible(self):
        r=solve({'mode':'reversible','reservoirs':[[500,100],[400,-60]],'ambient':300});self.assertEqual(r['max_net_work_out'],25);self.assertEqual(r['ambient_heat_in'],-15)
    def test_work_input(self):self.assertTrue(solve({'mode':'reversible','reservoirs':[[400,-100]],'ambient':300})['requires_work_input'])
    def test_pinch(self):
        r=solve({'mode':'integration','hot':[[500,40],[350,60]],'cold':[[400,70],[300,30]],'minimum_approach':20,'ambient':300});self.assertEqual(r['external_heating_required'],30);self.assertEqual(r['recovered_heat'],70);self.assertEqual(r['external_cooling_required'],30)
    def test_zero_approach(self):self.assertEqual(solve({'mode':'integration','hot':[[400,4]],'cold':[[400,4]],'minimum_approach':0,'ambient':300})['matched_transfer_entropy_generation'],0)
    def test_max_recovery_80(self):
        rng=random.Random(24)
        for _ in range(80):
            h=[[rng.randrange(2,6)*100,rng.randrange(4)] for _ in range(3)];c=[[rng.randrange(2,6)*100,rng.randrange(4)] for _ in range(2)];delta=rng.choice([0,50,100]);r=solve({'mode':'integration','hot':h,'cold':c,'minimum_approach':delta,'ambient':300})
            # independent unit-copy match enumeration by recursive feasible allocation
            H=[i for i,(T,Q) in enumerate(h) for _ in range(Q)];C=[j for j,(T,Q) in enumerate(c) for _ in range(Q)]
            from functools import lru_cache
            @lru_cache(None)
            def brute(k,mask):
                if k==len(H):return 0
                i=H[k];return max([brute(k+1,mask)]+[1+brute(k+1,mask|1<<j) for j,b in enumerate(C) if not mask>>j&1 and h[i][0]>=c[b][0]+delta])
            self.assertEqual(r['recovered_heat'],brute(0,0))
    def test_bad_temp(self):
        with self.assertRaises(ValueError):solve({'mode':'cycle','reservoirs':[[0,1]],'ambient':300})
if __name__=='__main__':unittest.main()
