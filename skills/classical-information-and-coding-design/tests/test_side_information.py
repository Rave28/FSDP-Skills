import sys, unittest, itertools, random
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from side_information import solve

def oracle(d):
    sources=sorted({w[0] for w in d['worlds']}); best=None
    for a in itertools.product(range(len(d['channel'])),repeat=len(sources)):
        decoder={};ok=True
        for x,z,t in d['worlds']:
            for y,p in enumerate(d['channel'][a[sources.index(x)]]):
                if p and decoder.setdefault((z,y),t)!=t:ok=False
        if ok:best=min(best,len(set(a))) if best is not None else len(set(a))
    return best

class SideInformation(unittest.TestCase):
    def test_path_uses_two(self):
        r=solve({'channel':[[1,0],[0,1]],'worlds':[['a','u','0'],['b','u','1'],['b','v','0'],['c','v','1']]})
        self.assertEqual(r['minimum_symbols'],2);self.assertEqual(r['encoder']['a'],r['encoder']['c'])
    def test_constant_with_side_information(self):
        self.assertEqual(solve({'channel':[[1]],'worlds':[['a','u','0'],['b','v','1']]})['minimum_symbols'],1)
    def test_intrinsic_collision(self):
        self.assertEqual(solve({'channel':[[1]],'worlds':[['a','u','0'],['a','u','1']]})['status'],'INTRINSIC_TARGET_AMBIGUITY')
    def test_noisy_collision(self):
        self.assertEqual(solve({'channel':[[1,0],['1/2','1/2']],'worlds':[['a','u','0'],['b','u','1']]})['status'],'NO_FEASIBLE_ENCODER')
    def test_triangle(self):
        d={'channel':[[1,0],[0,1]],'worlds':[['a','u','0'],['b','u','1'],['b','v','0'],['c','v','1'],['c','w','0'],['a','w','1']]}
        self.assertIsNone(oracle(d));self.assertEqual(solve(d)['status'],'NO_FEASIBLE_ENCODER')
    def test_generated_oracle(self):
        rng=random.Random(10601)
        for _ in range(100):
            d={'channel':rng.choice([[[1,0],[0,1]],[[1,0,0],[0,1,0],[0,0,1]],[[1,0],[1,0],[0,1]]]),'worlds':[[x,z,str(rng.randrange(2))] for x in 'abc' for z in 'uv' if rng.random()<.8]}
            if not d['worlds']:continue
            r=solve(d);self.assertEqual(r.get('minimum_symbols'),oracle(d))
            if 'encoder' in r:
                table={(e['side'],e['output']):e['target'] for e in r['decoder']}
                for x,z,t in d['worlds']:
                    for y,p in enumerate(d['channel'][r['encoder'][x]]):
                        if p:self.assertEqual(table[(z,y)],t)
    def test_input(self):
        for d in [{'channel':[[1]],'worlds':[]},{'channel':[[1]],'worlds':[['a','u']]},{'channel':[[1]],'worlds':[['a','u',1]]}]:
            with self.assertRaises(ValueError):solve(d)
