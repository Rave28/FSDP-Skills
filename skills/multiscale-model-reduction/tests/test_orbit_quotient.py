import unittest,sys,json,random,itertools
from fractions import Fraction as F
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from orbit_quotient import solve

def example(n='orbit-quotient'):return json.loads((ROOT/'examples'/f'{n}.json').read_text())
class TestQuotient(unittest.TestCase):
    def test_exact(self):
        o=solve(example());self.assertEqual(o['orbits'],[[0,1],[2,3]]);self.assertTrue(o['generator_equivariant']);self.assertEqual(o['actions']['wait']['P'][0],[F(1,2),F(1,2)])
    def test_lumpable_without_symmetry(self):
        o=solve(example('lumpable-not-equivariant'));self.assertFalse(o['generator_equivariant']);self.assertEqual(o['status'],'EXACT_CONTROLLED_QUOTIENT')
    def test_obstruction(self):self.assertEqual(solve(example('orbit-obstruction'))['witness']['reason'],'block_transition')
    def test_eligibility(self):
        d=example();d['actions']['stop']['P'][1]=None;self.assertEqual(solve(d)['witness']['reason'],'eligibility')
    def test_reward(self):
        d=example();d['actions']['wait']['reward'][1]=3;self.assertEqual(solve(d)['witness']['reason'],'reward')
    def test_output(self):
        d=example();d['output'][1]=3;self.assertEqual(solve(d)['witness']['reason'],'output')
    def test_transitive_orbits(self):
        d=example();d['generators']=[[1,0,2,3],[0,2,1,3]];self.assertEqual(solve(d)['orbits'],[[0,1,2],[3]])
    def test_identity(self):
        d=example();d['generators']=[];self.assertEqual(solve(d)['orbits'],[[0],[1],[2],[3]])
    def test_path_law(self):
        rng=random.Random(1304)
        for _ in range(60):
            d=example();d['actions']={}
            for action in ['a','b']:
                rows=[];rew=[]
                for i in range(2):
                    p=rng.randrange(5);r=rng.randrange(-3,4)
                    for j in range(2):
                        a=rng.randrange(p+1);b=rng.randrange(5-p);rows.append([str(F(x,4)) for x in (a,p-a,b,4-p-b)]);rew.append(r)
                d['actions'][action]={'P':rows,'reward':rew}
            o=solve(d);self.assertEqual(o['status'],'EXACT_CONTROLLED_QUOTIENT')
            # Direct full-state enumeration of all concrete length-three paths, aggregated by block history.
            init=rng.randrange(4);block=init//2
            policy=lambda hist:'a' if sum(hist)%2==0 else 'b'
            full={(init, (block,),F(0)):F(1)}; reduced={(block,(block,),F(0)):F(1)}
            for step in range(3):
                nf={};nr={}
                for (i,h,w),mass in full.items():
                    a=policy(h);act=d['actions'][a]
                    for j,p in enumerate(act['P'][i]):
                        p=F(p)
                        if p:k=(j,h+(j//2,),w+F(act['reward'][i]));nf[k]=nf.get(k,0)+p*mass
                for (i,h,w),mass in reduced.items():
                    a=policy(h);act=o['actions'][a]
                    for j,p in enumerate(act['P'][i]):
                        if p:k=(j,h+(j,),w+act['reward'][i]);nr[k]=nr.get(k,0)+p*mass
                full,reduced=nf,nr
            agg={}
            for (i,h,w),p in full.items():k=(i//2,h,w);agg[k]=agg.get(k,0)+p
            self.assertEqual(agg,reduced)
    def test_validation(self):
        for c in ['permutation','sum','negative','shape','bool']:
            d=example()
            if c=='permutation':d['generators']=[[0,0,1,2]]
            if c=='sum':d['actions']['wait']['P'][0]=[0,0,0,0]
            if c=='negative':d['actions']['wait']['P'][0]=[-1,2,0,0]
            if c=='shape':d['output']=[0]
            if c=='bool':d['states']=True
            with self.assertRaises(ValueError,msg=c):solve(d)
if __name__=='__main__':unittest.main()
