import unittest
from fractions import Fraction as F
from measurement_revision import GuardSystem, Measurement, SearchLimit, envelope

class GuardTests(unittest.TestCase):
    def test_infeasible_and_strict_boundary(self):
        g=GuardSystem([(1,),(-1,)])
        self.assertFalse(g.state([0,0]).excluded)
        self.assertTrue(g.state([0,-1]).excluded)
    def test_zero_column_and_empty_guard(self):
        self.assertEqual(GuardSystem([(1,),(2,)]).guards, ())
        self.assertEqual(len(GuardSystem([(),()]).guards),2)
    def test_dormant_alternative_recovers(self):
        m=Measurement([1,-1,1,-1,1],[(1,t) for t in range(5)])
        old=m.state([1,-1,1,-1,1],[0,0,0,10,10]); active=old.positive.witnesses
        self.assertEqual(len(active),1)
        old.revise([1,-1,1,-1,1],[10,10,0,0,0]); self.assertTrue(old.positive.excluded)
        self.assertFalse(set(active)&set(old.positive.witnesses))
        self.assertEqual(old.classification,'POSITIVE_CONDITIONAL')
    def test_reference_only_inconsistency(self):
        m=Measurement([0,0,1],[(1,)]*3)
        s=m.state([0,1,4],[0,0,0]);self.assertEqual(s.classification,'INCONSISTENT_RELAXATION')
    def test_adding_unrestricted_column_needs_combination(self):
        g=GuardSystem([(),()]); extra=[(-1,),(1,)]
        rebuilt=g.extend_columns(extra)
        self.assertEqual(rebuilt.guards,((F(1,2),F(1,2)),))
        self.assertTrue(rebuilt.state([-1,-1]).excluded)
        self.assertTrue(all(sum(a*b[0] for a,b in zip(w,extra))!=0 for w in g.guards))
    def test_shared_nuisance_not_independent(self):
        # Common bounded error cancels with a differential contrast.
        m=Measurement([1,-1],[(),()],[(1,),(1,)])
        self.assertEqual(m.state([1,-1],[0,0],[100]).classification,'POSITIVE_CONDITIONAL')
        self.assertEqual(Measurement([1,-1],[(),()]).state([1,-1],[100,100]).classification,'UNRESOLVED')
    def test_revision_and_reversion(self):
        g=GuardSystem([(1,),(-1,),(0,)])
        s=g.state([0,-1,2]); initial=s.margins
        s.revise([0,-1,3]);self.assertEqual(s.last_touched,1)
        self.assertEqual(s.margins,g.state([0,-1,3]).margins)
        s.revise([0,-1,2]);self.assertEqual(s.margins,initial)
    def test_exact_tightening_threshold(self):
        g=GuardSystem([(1,),(-1,)])
        s=g.state([1,0]); v=[1,0]
        self.assertEqual(s.tightening_threshold(v), (F(1),True))
        s.revise([0,0]);self.assertFalse(s.excluded)
        self.assertEqual(s.tightening_threshold(v), (F(0),True))
        s.revise([F(-1,4),0]);self.assertEqual(s.tightening_threshold(v), (F(0),False))
        self.assertIsNone(g.state([1,0]).tightening_threshold([0,0]))
        with self.assertRaises(ValueError):g.state([1,0]).tightening_threshold([-1,0])
    def test_invalid_and_limit(self):
        for bad in ([],[(1,),(1,2)]):
            with self.assertRaises(ValueError): GuardSystem(bad)
        with self.assertRaises(ValueError):Measurement([1],[()]).state([0],[-1])
        with self.assertRaises(ValueError):envelope([1],[-1],[0])
        with self.assertRaises(ValueError):GuardSystem([(1,)]).state([0,1])
        with self.assertRaises(SearchLimit):GuardSystem([(1,),(-1,)],max_candidates=1)
    def test_closed_relaxation_boundary(self):
        m=Measurement([1,-1],[(),()]);self.assertEqual(m.state([0,0],[0,0]).classification,'UNRESOLVED')
    def test_gain_bound_revision(self):
        m=Measurement([1,-1,1],[(1,t) for t in [-1,0,1]])
        self.assertEqual(m.state([1,-1,1],envelope([2]*3,[F(1,10)]*3,[F(1,10)]*3)).classification,'POSITIVE_CONDITIONAL')
        self.assertEqual(m.state([1,-1,1],envelope([20]*3,[F(1,10)]*3,[F(1,10)]*3)).classification,'UNRESOLVED')
if __name__=='__main__':unittest.main()
