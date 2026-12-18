"""Fresh synthetic module/quality models, not a market or learning study."""
import copy
import itertools
import unittest
from offer_architecture import solve_offers, replay_offers

def architecture(overload=False):
    # Two maintenance contracts. One needs a specialist complement, but the
    # other may be overloaded by it. The unknown assignment is shared.
    simple=[1] if overload else [1,3]
    worlds=[]
    for first in (0,1):
        qual=[simple,[3]] if first==0 else [[3],simple]
        worlds.append(dict(id=str(first),baseline=str(first),eligible=[list(range(4)),list(range(4))],qualified=qual,
                           forbidden=[],observations={'1,1':[str(first)]}))
    return dict(units=['line_a','line_b'],modules=['screen','specialist'],menus=[list(range(4)),list(range(4))],
                costs=[[1,1],[1,1]],loads=[[1,1],[1,1]],budget={'cost':4,'load':4},
                min_qualified=2,required_units=[],worlds=worlds,prefixes=[[1,1]],
                baseline_resource={'cost':0,'load':0},interim_resource={'cost':0,'load':0})

class OfferTests(unittest.TestCase):
    def test_staged_beats_fixed_and_replays(self):
        m=architecture();r=solve_offers(m,'staged')
        self.assertEqual(solve_offers(m,'fixed')['cost'],4)
        self.assertEqual(r['cost'],3)
        self.assertEqual(replay_offers(m,'staged',r['policy'])['worst_cost'],3)

    def test_nonmonotone_quality_is_retained(self):
        m=architecture(overload=True)
        self.assertEqual(solve_offers(m,'fixed')['status'],'INFEASIBLE_DECLARED_GRAMMAR')
        self.assertEqual(solve_offers(m,'baseline')['cost'],3)
        self.assertEqual(solve_offers(m,'staged')['cost'],3)
        for w in m['worlds']:w['observations']['1,1']=['missing']
        self.assertEqual(solve_offers(m,'staged')['status'],'INFEASIBLE_DECLARED_GRAMMAR')

    def test_shared_resources_and_observation_cost(self):
        m=architecture();m['budget']['load']=2
        self.assertEqual(solve_offers(m,'staged')['status'],'INFEASIBLE_DECLARED_GRAMMAR')
        m['budget']={'cost':5,'load':4};m['interim_resource']['cost']=2
        self.assertEqual(solve_offers(m,'staged')['cost'],5)
        self.assertEqual(solve_offers(m,'fixed')['cost'],4)

    def test_joint_exclusion_not_individual_eligibility(self):
        m=architecture(overload=True)
        m['worlds'][0]['forbidden']=[[1,3]]
        self.assertEqual(solve_offers(m,'staged')['status'],'INFEASIBLE_DECLARED_GRAMMAR')

    def test_required_unit_cannot_be_sacrificed(self):
        m=architecture(overload=True);m['min_qualified']=1;m['required_units']=[0];m['budget']={'cost':2,'load':2}
        r=solve_offers(m,'fixed');self.assertEqual(r['status'],'INFEASIBLE_DECLARED_GRAMMAR')
        self.assertEqual(solve_offers(m,'baseline')['cost'],2)

    def test_replay_detects_removed_modules_and_missing_branches(self):
        m=architecture();r=solve_offers(m,'staged');p=copy.deepcopy(r['policy'])
        del p[0]['branches']['0']
        with self.assertRaises(ValueError):replay_offers(m,'staged',p)
        p=copy.deepcopy(r['policy']);p[0]['branches']['0']=[0,3]
        with self.assertRaises(ValueError):replay_offers(m,'staged',p)

    def test_prefix_needs_explicit_observation(self):
        m=architecture();m['worlds'][0]['observations']={}
        with self.assertRaises(ValueError):solve_offers(m,'staged')

    def test_missing_baseline_requires_explicit_label(self):
        m=architecture();m['worlds'][0]['baseline']=None
        with self.assertRaises(ValueError):solve_offers(m,'baseline')

    def test_limit_not_infeasible(self):
        self.assertEqual(solve_offers(architecture(),'staged',max_evals=1)['status'],'LIMIT_EXCEEDED')

    def test_small_fixed_exhaustive_oracle(self):
        checked=0
        for overload,cap,target in itertools.product((False,True),range(5),(1,2)):
            m=architecture(overload);m['budget']={'cost':cap,'load':cap};m['min_qualified']=target
            good=[]
            for bits in itertools.product((0,1),repeat=4):
                cost=sum(bits);masks=[bits[0]+2*bits[1],bits[2]+2*bits[3]]
                if cost<=cap and all(sum(masks[i] in w['qualified'][i] for i in range(2))>=target for w in m['worlds']):good.append(cost)
            r=solve_offers(m,'fixed');self.assertEqual(r['cost'],min(good) if good else None);checked+=1
        self.assertEqual(checked,20)

if __name__=='__main__':unittest.main()
