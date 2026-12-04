import itertools,random,sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from winner_property import possible_winner_property

class WinnerProperty(unittest.TestCase):
    def test_identified_operational_family_not_unit(self):
        # Maintenance option families: compatible costs for each independently uncertain unit.
        rows={'P1':[1,7],'P2':[2,5],'Q1':[8,12]};labels={'P1':'repair','P2':'repair','Q1':'replace'}
        r=possible_winner_property({p:(min(v),max(v)) for p,v in rows.items()},labels,independent=True,attained=True,nonempty=True)
        self.assertEqual(r['possible_winners'],['P1','P2']);self.assertEqual(r['identified_property'],'repair')
    def test_exhaustive_product_against_bound_formula(self):
        rng=random.Random(2404)
        for _ in range(180):
            rows={p:sorted(set(rng.randrange(-3,8) for _ in range(3))) for p in ('a','b','c','d')};labels={p:rng.choice(['X','Y']) for p in rows}
            oracle=sorted({min(zip(x,rows))[1] for x in itertools.product(*rows.values())})
            got=possible_winner_property({p:(min(v),max(v)) for p,v in rows.items()},labels,independent=True,attained=True,nonempty=True)
            self.assertEqual(got['possible_winners'],oracle);self.assertEqual(got['possible_properties'],sorted({labels[p] for p in oracle}))
    def test_shared_worlds_require_outer_cover_or_joint_solver(self):
        # a and b share a latent shift; b always loses although interval test retains it.
        worlds=[{'a':0,'b':1},{'a':4,'b':5}];labels={'a':'A','b':'B'};bounds={'a':(0,4),'b':(1,5)}
        self.assertEqual({min(w,key=lambda p:(w[p],p)) for w in worlds},{'a'})
        r=possible_winner_property(bounds,labels,independent=False,attained=True,nonempty=True)
        self.assertEqual(r['status'],'OUTER_COVER');self.assertIsNone(r['identified_property']);self.assertEqual(r['possible_winners'],['a','b'])
    def test_unknown_attainment_not_sharp(self):
        r=possible_winner_property({'a':(1,5),'b':(7,9)},{'a':'keep','b':'discard'},independent=True,attained=False,nonempty=True)
        self.assertEqual(r['status'],'OUTER_COVER');self.assertEqual(r['identified_property'],'keep')
    def test_empty_or_unestablished_world_reject(self):
        with self.assertRaises(ValueError):possible_winner_property({'a':(1,2)},{'a':'x'},independent=False,attained=False,nonempty=False)
    def test_empty_and_invalid_reject(self):
        for b,l in [({},{}),({'a':(2,1)},{'a':'x'}),({'a':(1,2)},{})]:
            with self.assertRaises(ValueError):possible_winner_property(b,l,independent=True,attained=True,nonempty=True)

if __name__=='__main__':unittest.main()
