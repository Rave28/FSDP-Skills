import sys, unittest, random, copy
from pathlib import Path
from fractions import Fraction as F
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import homogenize as h


def phase(f,k):return {'fraction':f,'tensor':k}
def edge(a,b,r,k):return {'tail':a,'head':b,'shift':r,'conductance':k}
def cell(edges,n=2,**kw):return dict(mode='periodic',nodes=n,edges=edges,measure=1,**kw)

class Tests(unittest.TestCase):
    def test_isotropic_laminate(self):
        r=h.run({'mode':'laminate','layers':[phase('1/2',[[1,0],[0,1]]),phase('1/2',[[9,0],[0,9]])]})
        self.assertEqual(r['effective_tensor'],[['9/5','0'],['0','5']])
    def test_anisotropic_laminate(self):
        r=h.run({'mode':'laminate','layers':[phase('1/2',[[2,1],[1,3]]),phase('1/2',[[4,-1],[-1,2]])]})
        self.assertEqual(r['effective_tensor'],[['8/3','1/3'],['1/3','13/6']]);self.assertTrue(r['balance_verified'])
    def test_rotation(self):
        r=h.run({'mode':'laminate','normal':['3/5','4/5'],'layers':[phase('1/2',[[1,0],[0,1]]),phase('1/2',[[9,0],[0,9]])]})
        self.assertEqual(r['effective_tensor'],[['481/125','-192/125'],['-192/125','369/125']])
    def test_identical_phases(self):
        k=[[3,1],[1,2]];r=h.run({'mode':'laminate','normal':['3/5','4/5'],'layers':[phase('1/3',k),phase('2/3',k)]})
        self.assertEqual(r['effective_tensor'],[['3','1'],['1','2']])
    def test_bad_phase(self):
        for k in [[[1,2],[2,1]],[[1,0],[1,1]],[[0,0],[0,0]]]:
            with self.assertRaises(ValueError):h.run({'mode':'laminate','layers':[phase(1,k)]})
    def test_bad_fraction_and_normal(self):
        for d in [{'mode':'laminate','layers':[phase('1/2',[[1,0],[0,1]])]},{'mode':'laminate','layers':[phase(1,[[1,0],[0,1]])],'normal':[1,1]}]:
            with self.assertRaises(ValueError):h.run(d)
    def test_series_and_parallel(self):
        s=h.run(cell([edge(0,1,[0,0],1),edge(1,0,[1,0],3),edge(0,0,[0,1],2)]));p=h.run(cell([edge(0,0,[1,0],1),edge(0,0,[1,0],3),edge(0,0,[0,1],2)],1))
        self.assertEqual(s['effective_tensor'],[['3/4','0'],['0','2']]);self.assertEqual(p['effective_tensor'],[['4','0'],['0','2']])
    def test_nonconducting_direction_and_gauge(self):
        r=h.run(cell([edge(0,1,[0,0],1),edge(1,0,[1,0],1)],3));self.assertEqual(r['rank'],1);self.assertEqual(r['null_directions'],[[['0'],['1']]]);self.assertEqual(r['gauge_nodes'],[0,2])
    def test_contractible_tree(self):
        r=h.run(cell([edge(0,1,[1,1],7)]));self.assertEqual(r['rank'],0);self.assertEqual(r['gradient_energy'],'0')
    def test_bad_trial_flux(self):
        with self.assertRaises(ValueError):h.run(cell([edge(0,1,[1,0],1)],trial_flux=[1]))
    def test_sharp_flux_and_trial_bounds(self):
        r=h.run(cell([edge(0,1,[0,0],1),edge(1,0,[1,0],3)],trial_potential=[0,'3/4'],trial_flux=['3/4','3/4']))
        self.assertEqual(r['trial_lower'],r['trial_upper']);self.assertEqual(r['trial_lower'],'3/4')
    def test_generated_rings(self):
        rng=random.Random(810)
        for _ in range(60):
            a,b,k=[rng.randint(1,9) for _ in range(3)];p=rng.randint(-5,5)
            es=[edge(0,1,[p,0],a),edge(1,0,[1-p,0],b),edge(1,1,[0,1],k)]
            r=h.run(cell(es));self.assertEqual(r['effective_tensor'],[[str(F(a*b,a+b)),'0'],['0',str(k)]])
            rev=[edge(e['head'],e['tail'],[-x for x in e['shift']],e['conductance']) for e in es]
            self.assertEqual(h.run(cell(rev))['effective_tensor'],r['effective_tensor'])
    def test_generated_laminate_conservation(self):
        rng=random.Random(17)
        for _ in range(40):
            k1,k2=[rng.randint(1,9) for i in range(2)];f=F(rng.randint(1,9),10);gx,gy=[rng.randint(-3,3) for i in range(2)]
            r=h.run({'mode':'laminate','layers':[phase(str(f),[[k1,0],[0,k1]]),phase(str(1-f),[[k2,0],[0,k2]])],'gradient':[gx,gy]})
            ex=gx*gx/(f/k1+(1-f)/k2)+gy*gy*(f*k1+(1-f)*k2)
            self.assertEqual(F(r['energy']),ex)
if __name__=='__main__':unittest.main()
