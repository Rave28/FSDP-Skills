"""Reconcile newly recovered non-protected source fixtures with the current APIs."""
from pathlib import Path
from fractions import Fraction as F
import json, unittest
from itertools import product
from decision_math import minimax_by_observation
from dynamic_policy import solve,best_fixed,replay
from offer_architecture import solve_offers,replay_offers
from opportunity_math import overlap_bounds
from economic_value import unit_economics,paired_value
ROOT=Path(__file__).resolve().parents[1]/'assets/source-regressions'
def data(n):return json.loads((ROOT/n).read_text())
class SourceRegressions(unittest.TestCase):
    def test_ack_seven_original_dynamic_costs(self):
        for k,v in data('ack-dynamic.json').items():
            with self.subTest(fixture=k):self.assertEqual(solve(v['model'])['cost'],v['cost'])
    def test_bml05_original_transition_cases(self):
        for k,v in data('bml05-dynamic.json').items():
            with self.subTest(fixture=k):
                m=v['model'];a=solve(m);f=best_fixed(m)
                self.assertEqual((a['cost'],f['cost']),(v['adaptive'],v['fixed']))
                for x in (a,f):
                    if x['policy'] is not None:self.assertEqual(replay(m,x['policy'],order=x.get('order'))['worst_cost'],x['cost'])
    def test_bml04_exact_embedded_grammar(self):
        d=data('bml04-offers.json');m=d['model']
        for mode,expected in d['expected_cost'].items():
            with self.subTest(mode=mode):
                r=solve_offers(m,mode,max_evals=2000000);self.assertNotEqual(r['status'],'LIMIT_EXCEEDED');self.assertEqual(r['cost'],expected)
                if expected is not None:self.assertEqual(replay_offers(m,mode,r['policy'])['worst_cost'],expected)
    def test_bml06_documentary_policy(self):
        for k,v in data('bml06-gates.json').items():
            with self.subTest(fixture=k):
                a=solve(v['model']);f=best_fixed(v['model']);self.assertEqual((a['cost'],f['cost']),(v['adaptive'],v['fixed']))
                if k=='current_documentary_gate':self.assertEqual(a['policy'],{'terminal':'HOLD_FIELD_PREPARE_LOCAL'})
    def test_bml06_economics_assumptions(self):
        d=data('bml06-economics.json');x=unit_economics(d['scenario']);e=d['expected']
        self.assertEqual(F(x['contribution_per_order']),F(e['contribution']));self.assertEqual(F(x['extra_cost_headroom_at_margin']),F(e['headroom']));self.assertEqual(x['min_repeat_orders_for_nonnegative_result'],e['minimum_repeat']);self.assertEqual(F(x['result_after_declared_costs']),F(e['result']))
    def test_bml01_joint_need(self):
        r=overlap_bounds(data('bml01-overlap.json'));self.assertEqual((r['minimum'],r['maximum'],r['compatible_tables']),(0,2,3))
    def test_bml03_non_dominance_after_capability(self):
        for d in data('bml03-capacity.json'):
            m={'objectives':{'result':{'sense':'max','unit':'synthetic units'}},'worlds':[{'id':str(i),'comparable':True,'baseline_quality':'PASS','candidate_quality':'PASS','baseline':{'result':a},'candidate':{'result':b}} for i,(a,b) in enumerate(d['payoffs'])]}
            r=paired_value(m);self.assertEqual(r['candidate_weakly_dominates'],d['robust_T_strict'])
    def test_bml02_common_recourse_and_late_specialization(self):
        d=data('bml02-recourse.json'); W=d['worlds']; p=d['parameters']
        for name,expected in d['expected'].items():
            cells={}
            for idx,(h,k,j,c) in enumerate(W):
                label={'blind':(c,), 'aggregate':(k,c), 'historical':(h,k,c), 'linked':(k,j,c), 'full':(h,k,j,c)}[name]
                cells.setdefault(label,[]).append(idx)
            for a,v in expected.items():
                routes=[p[a]] if a!='L' else [[p['R'][0]+1,p['R'][1]],[p['A'][0]+1,p['A'][1]],p['D']]
                losses=[]
                for (fixed,margin),(r,z,i) in product(routes,product(range(5),repeat=3)):
                    losses.append([fixed-sum(x*y for x,y in zip(margin,(r,z,i))) if r<=4-k and z+i<=k and i<=j and r+z+2*i<=c else None for h,k,j,c in W])
                loss,_=minimax_by_observation(losses,list(cells.values()))
                self.assertEqual(-loss,v,(name,a))
    def test_bml01_criterion_and_fractional_evidence(self):
        payoff=[[4,4,4],[0,4,8],[3,5,7]]
        loss=[[-x for x in row] for row in payoff]; v,a=minimax_by_observation(loss,[[0,1,2]])
        self.assertEqual((-v,a),(4,(0,)))
        regret=[[max(col)-x for col,x in zip(zip(*payoff),row)] for row in payoff]
        self.assertEqual(minimax_by_observation(regret,[[0,1,2]]),(F(1),(2,)))
        states={}
        for h in range(3):
            states[str(h)]={'actions':{k:regret[i][h] for i,k in enumerate(('S','B','M'))},'queries':{'q0':['1/4',str(h==0),str(h)],'q2':['1/4',str(h==2),str(h)],'exact':['3/4',str(h),str(h)]}}
        self.assertEqual(solve({'states':states,'initial':['0','1','2'],'horizon':2})['cost'],F(1,2))
if __name__=='__main__':unittest.main()
