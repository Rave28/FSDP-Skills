import itertools,sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from finite_binary import support
class Support(unittest.TestCase):
    def test_complete_and_missing(self):
        r=support([1,0,1,0],[1,1,None,0],[[0,1],[2,3]])
        self.assertEqual(r['total_ranges'],[[-1,1],[-1,2]])
        self.assertEqual(r['population_total_range'],[-2,3])
        self.assertEqual(r['status'],'EXACT_LOGICAL_SUPPORT')
    def test_endpoints_reproduce_observed(self):
        z=[1,0,1,0]; y=[1,1,None,0]; groups=[[0,1],[2,3]]
        r=support(z,y,groups)
        for key,k in [('lower_witness',0),('upper_witness',1)]:
            w=r[key]
            self.assertTrue(all(v is None or w[i][z[i]]==v for i,v in enumerate(y)))
            self.assertEqual([sum(w[i][1]-w[i][0] for i in g) for g in groups],[a[k] for a in r['total_ranges']])
    def test_exhaustive_small_oracle(self):
        for z in itertools.product((0,1),repeat=3):
            for y in itertools.product((0,1,None),repeat=3):
                r=support(list(z),list(y),[[0,1],[2]])
                possible=set()
                for w in itertools.product(itertools.product((0,1),repeat=2),repeat=3):
                    if all(v is None or w[i][z[i]]==v for i,v in enumerate(y)):
                        possible.add((sum(w[i][1]-w[i][0] for i in [0,1]),w[2][1]-w[2][0]))
                self.assertEqual(possible,set(itertools.product(*(range(a,b+1) for a,b in r['total_ranges']))))
    def test_invalid(self):
        for z,y,g in [([True,0],[1,0],[[0,1]]),([1,0],[True,0],[[0,1]]),([1,0],[1,0],[[0],[0]]),([1,0],[1,0],[[0]])]:
            with self.assertRaises(ValueError):support(z,y,g)
if __name__=='__main__':unittest.main()
