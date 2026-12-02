import copy, random, sys, unittest
from fractions import Fraction as F
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
from transient_service import solve, replay


def fixture():
    return {'horizon':3,'deadline_slots':2,'worlds':[{'id':'burst','probability':'1/2','arrivals':[3,0,0]},{'id':'smooth','probability':'1/2','arrivals':[1,1,1]}],
            'designs':[{'id':'small','capacity':[1,1,1],'occupancy_cap':1},{'id':'buffered','capacity':[1,1,1],'occupancy_cap':3}],
            'requirements':{'min_on_time_fraction':'2/3','min_completed_fraction':1,'max_expected_wait_area':2}}

class TransientTests(unittest.TestCase):
    def test_same_offered_demand_not_same_service(self):
        r=solve(fixture()); a,b=r['designs']; self.assertEqual(a['expected']['offered'],3);self.assertEqual(a['expected']['completed'],2);self.assertEqual(a['expected']['waiting_area'],0);self.assertEqual(b['expected']['completed'],3);self.assertEqual(b['expected']['waiting_area'],F(3,2));self.assertEqual(r['feasible_design_ids'],['buffered'])
    def test_terminal_censoring_not_deleted(self):
        r=replay([3],[1],3,1);self.assertEqual((r['completed'],r['rejected'],r['pending'],r['waiting_area']),(1,0,2,2));self.assertEqual(r['pending_wait_ages'],[1,1]);self.assertEqual(r['on_time'],1)
    def test_late_completion_and_no_service(self):
        r=replay([2,0],[0,2],2,1);self.assertEqual((r['completed'],r['late_completed'],r['on_time']),(2,2,0));self.assertEqual(r['waiting_area'],2)
    def test_zero_offered_no_ratio(self):
        d=fixture();d['worlds']=[{'id':'empty','probability':1,'arrivals':[0,0,0]}];r=solve(d);self.assertEqual(r['feasible_design_ids'],[]);self.assertIsNone(r['designs'][0]['expected']['on_time_fraction'])
    def test_common_world_and_no_input_mutation(self):
        d=fixture();old=copy.deepcopy(d);solve(d);self.assertEqual(d,old)
    def test_reject_invalid_probability_and_duplicate_ids(self):
        for change in ['prob','duplicate','bool']:
            d=fixture()
            if change=='prob':d['worlds'][0]['probability']='1/3'
            elif change=='duplicate':d['designs'][1]['id']='small'
            else:d['designs'][0]['capacity'][0]=True
            with self.assertRaises(ValueError):solve(d)
    def test_no_feasible_design_is_menu_scoped(self):
        d=fixture();d['requirements']['min_on_time_fraction']=1;r=solve(d);self.assertEqual(r['status'],'NO_FEASIBLE_DESIGN_IN_MENU');self.assertEqual(r['feasible_design_ids'],[])
    def test_independent_job_replay_oracle(self):
        rng=random.Random(6231)
        for _ in range(100):
            H=rng.randint(1,6); arrivals=[rng.randint(0,4) for _ in range(H)]; service=[rng.randint(0,3) for _ in range(H)];cap=rng.randint(0,6);deadline=rng.randint(1,4)
            admitted=[]; rejected=0; slots=[]; assigned={}
            for t in range(H):
                open_jobs=[j for j in admitted if j not in assigned]
                new=[(t,k) for k in range(arrivals[t])];accept=new[:max(0,cap-len(open_jobs))];rejected+=len(new)-len(accept);admitted.extend(accept)
                for j in [j for j in admitted if j not in assigned][:service[t]]:assigned[j]=t
            pending=[j for j in admitted if j not in assigned];r=replay(arrivals,service,cap,deadline)
            self.assertEqual((r['offered'],r['admitted'],r['rejected'],r['completed'],r['pending'],r['on_time'],r['waiting_area']), (sum(arrivals),len(admitted),rejected,len(assigned),len(pending),sum(t-j[0]+1<=deadline for j,t in assigned.items()),sum(t-j[0] for j,t in assigned.items())+sum(H-j[0] for j in pending)))
