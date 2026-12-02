import unittest,sys,json,random,copy
from pathlib import Path
from fractions import Fraction as F
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from polynomial_certificate import run,parse,poly,add,mul,scale,evaluate
from exact_io import q,unique

def ex(n):return json.loads((ROOT/'examples'/f'{n}.json').read_text())
class TestProof(unittest.TestCase):
    def test_quadratic(self):
        r=run(ex('quadratic'));self.assertEqual(r['status'],'EXACT_QUADRATIC_SOS_CONSTRUCTED');self.assertEqual(r['square_count'],2);self.assertEqual(run(r['certificate'])['status'],'CERTIFICATE_VALID')
    def test_conditional(self):
        r=run(ex('conditional'));self.assertEqual(r['status'],'CERTIFICATE_VALID');self.assertEqual(r['domain_nonemptiness'],'EXPLICIT_RATIONAL_WITNESS')
    def test_nonempty_not_assumed(self):
        d=ex('conditional');del d['domain_witness'];r=run(d);self.assertEqual(r['status'],'CERTIFICATE_VALID');self.assertEqual(r['domain_nonemptiness'],'NOT_ESTABLISHED')
    def test_invalid_identity(self):self.assertEqual(run(ex('invalid-identity'))['identity_residual'],[['-1',[0]]])
    def test_bad_weight(self):
        d=ex('conditional');d['squares'][0]['weight']=-1;self.assertRaises(ValueError,run,d)
    def test_bad_factor(self):
        d=ex('conditional');d['squares'][0]['factors']=[9];self.assertRaises(ValueError,run,d)
    def test_bad_witness(self):
        d=ex('conditional');d['domain_witness']=[2,-1];self.assertRaises(ValueError,run,d)
    def test_obstruction(self):
        for terms in [[[1,[1,1]]],[[-1,[2,0]]],[[1,[1,0]]]]:
            d={'mode':'quadratic','dimension':2,'target':terms,'lower_bound':0};self.assertEqual(run(d)['status'],'NO_QUADRATIC_SOS_AT_DECLARED_BOUND')
    def test_zero_quadratic(self):
        d={'mode':'quadratic','dimension':1,'target':[[1,[0]]],'lower_bound':1};r=run(d);self.assertEqual(r['square_count'],0);self.assertEqual(r['verification']['status'],'CERTIFICATE_VALID')
    def test_duplicate_terms_cancel(self):
        d={'mode':'quadratic','dimension':1,'target':[[1,[2]],[-1,[2]]],'lower_bound':0};self.assertEqual(run(d)['square_count'],0)
    def test_cap_and_grammar(self):
        d=ex('quadratic');d['target']=[[1,[13,0]]];self.assertRaises(ValueError,run,d)
        for x in [True,1.5,'1/0','x*y']:self.assertRaises(ValueError,q,x)
        self.assertRaises(ValueError,unique,[('a',0),('a',1)])
    def test_vacuous_identity(self):
        d={'mode':'verify','dimension':1,'target':[[-1,[0]]],'lower_bound':0,'inequalities':[[[-1,[0]]]],'equalities':[],'squares':[{'weight':1,'square':[[1,[0]]],'factors':[0]}],'equality_terms':[]};r=run(d);self.assertEqual(r['status'],'CERTIFICATE_VALID');self.assertEqual(r['domain_nonemptiness'],'NOT_ESTABLISHED')
    def test_generated_affine_squares(self):
        rng=random.Random(45004)
        for _ in range(80):
            p={}
            for j in range(4):
                a={(0,0,0):F(rng.randrange(-4,5),3),(1,0,0):F(rng.randrange(-4,5),5),(0,1,0):F(rng.randrange(-4,5),7),(0,0,1):F(rng.randrange(-4,5),2)}
                p=add(p,scale(mul(a,a),F(rng.randrange(6),3)))
            d={'mode':'quadratic','dimension':3,'target':poly(p),'lower_bound':0};r=run(d);self.assertEqual(r['status'],'EXACT_QUADRATIC_SOS_CONSTRUCTED');self.assertEqual(run(r['certificate'])['status'],'CERTIFICATE_VALID')
if __name__=='__main__':unittest.main()
