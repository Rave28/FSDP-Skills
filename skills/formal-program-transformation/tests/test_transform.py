import unittest,sys,itertools,random
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from transform import solve,evaluate,cost

def base(**k):return dict({'width':3,'variables':['x'],'mode':'verify','source':'x','candidate':'x'},**k)
class Test(unittest.TestCase):
    def test_identity(self):self.assertEqual(solve(base(source=['add','x',0]))['status'],'EQUIVALENT')
    def test_overflow(self):self.assertEqual(solve(base(source=['add','x',7],candidate=['sub','x',1]))['status'],'EQUIVALENT')
    def test_undefined(self):
        r=solve(base(source=['udiv','x','x'],candidate=1));self.assertEqual(r['witness'],{'x':0});self.assertIsNone(r['source_value'])
    def test_guard(self):self.assertEqual(solve(base(source=['udiv','x','x'],candidate=1,precondition='x'))['domain_size'],7)
    def test_lazy(self):self.assertEqual(solve(base(source=['ite','x',['udiv','x','x'],0],candidate=['ite','x',1,0]))['status'],'EQUIVALENT')
    def test_shift(self):self.assertEqual(solve(base(source=['shl','x',3],candidate=0))['status'],'NOT_EQUIVALENT')
    def test_minimal(self):
        r=solve(base(mode='synthesize',variables=['x','y'],source=['add',['and','x','y'],['or','x','y']],operators=['add','and','or','xor'],max_cost=3));self.assertEqual((r['status'],r['cost']),('MINIMUM_IN_GRAMMAR',1));self.assertEqual(r['candidate'],['add','x','y'])
    def test_zero_cost(self):self.assertEqual(solve(base(mode='synthesize',source=['xor','x','x'],operators=['xor'],max_cost=1))['cost'],0)
    def test_exhaustion(self):self.assertEqual(solve(base(mode='synthesize',source=['not','x'],operators=['add'],max_cost=0))['status'],'EXHAUSTED_BOUNDED_GRAMMAR')
    def test_limit(self):self.assertEqual(solve(base(mode='synthesize',source=['mul','x','x'],operators=['add'],max_cost=2,max_attempts=1))['status'],'SEARCH_LIMIT')
    def test_independent_tables(self):
        for w in range(1,5):
            mask=(1<<w)-1
            for a,b in itertools.product(range(mask+1),repeat=2):
                self.assertEqual(evaluate(['add',['and','a','b'],['or','a','b']],{'a':a,'b':b},w),(a+b)%(mask+1))
    def test_small_grammar_oracle(self):
        # Exhaust all expressions of <=2 operations, no signature pruning, on 2-bit inputs.
        leaves=['x',0,1];lev=[leaves];ops=['add','xor','not'];r=random.Random(17)
        for k in [1,2]:
            cur=[['not',a] for a in lev[k-1]]
            for i in range(k):
                for a,b in itertools.product(lev[i],lev[k-1-i]):cur.extend([['add',a,b],['xor',a,b]])
            lev.append(cur)
        for source in r.sample(lev[2],30):
            sig=lambda e:tuple(evaluate(e,{'x':i},2) for i in range(4));target=sig(source);opt=next(i for i,l in enumerate(lev) if any(sig(e)==target for e in l))
            ans=solve(base(width=2,mode='synthesize',source=source,operators=ops,max_cost=2));self.assertEqual(ans['cost'],opt)
    def test_empty_domain(self):
        with self.assertRaises(ValueError):solve(base(precondition=0))
    def test_bad_constant(self):
        with self.assertRaises(ValueError):solve(base(source=True))
if __name__=='__main__':unittest.main()
