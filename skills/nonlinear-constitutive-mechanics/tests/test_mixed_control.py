import unittest, sys, random, itertools
from pathlib import Path
from fractions import Fraction as F
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from mixed_control import solve, verify
from hysteresis import solve as direct
from exact import encode

def model(k0=1, steps=None, elements=None, e0=0):
    return {'elastic_k':k0,'strain0':e0,'elements':elements or [{'k':2,'yield':1,'plastic0':0}], 'steps':steps or []}
def step(kind,value):return {'control':kind,'target':str(value)}
def old(d,path):return direct({'elastic_k':d['elastic_k'],'elements':d['elements'],'strain_path':list(map(str,path))})
def verified(test,d,o):test.assertTrue(verify(d,encode(o)))

class MixedControlTests(unittest.TestCase):
    def test_mixed_reversal(self):
        d=model(1,[step('stress',3),step('stress',0),step('strain',-1),step('stress',0)])
        o=solve(d);self.assertEqual(o['status'],'EXACT_MIXED_HISTORY')
        self.assertEqual([r['strain'] for r in o['records']],[0,2,1,-1,F(-1,3)])
        self.assertEqual([r['stress'] for r in o['records']],[0,3,0,-2,0]);verified(self,d,o)
    def test_upper_plateau(self):
        d=model(0,[step('stress',3),step('strain',0)],[{'k':2,'yield':1,'plastic0':0},{'k':1,'yield':2,'plastic0':0}]);o=solve(d)
        self.assertEqual(o['status'],'AMBIGUOUS_STRESS_ENDPOINT');self.assertEqual(o['terminal']['strain_interval'],[F(2),None]);self.assertEqual(o['completed_steps'],0);self.assertEqual(len(o['records']),1)
        a,b=o['terminal']['witnesses'];self.assertEqual(a['stress'],3);self.assertEqual(b['stress'],3);self.assertNotEqual(a['plastic'],b['plastic']);verified(self,d,o)
    def test_lower_plateau(self):
        d=model(0,[step('stress',-3)],[{'k':2,'yield':1,'plastic0':0},{'k':1,'yield':2,'plastic0':0}]);o=solve(d)
        self.assertEqual(o['terminal']['strain_interval'],[None,F(-2)]);verified(self,d,o)
    def test_capacity_obstruction(self):
        for s in (-2,2):
            d=model(0,[step('stress',s)]);o=solve(d);self.assertEqual(o['status'],'INFEASIBLE_STRESS_ENDPOINT');self.assertEqual(o['terminal']['stress_domain'],[-1,1]);verified(self,d,o)
    def test_interior_without_elastic_branch(self):
        d=model(0,[step('stress','1/2'),step('stress','-1/2')]);o=solve(d);self.assertEqual([r['strain'] for r in o['records']],[0,F(1,4),F(-1,4)]);verified(self,d,o)
    def test_saturated_equal_load_ambiguity(self):
        d=model(0,[step('strain',2),step('stress',1)]);o=solve(d);self.assertEqual(o['terminal']['strain_interval'],[F(2),None]);self.assertEqual(o['completed_steps'],1);verified(self,d,o)
    def test_rational_prepared_state(self):
        d=model('1/3',[step('stress','-7/6'),step('stress','2/3')],[{'k':'3/2','yield':'1/2','plastic0':'1/3'}],e0='1/3');o=solve(d);self.assertEqual([r['stress'] for r in o['records']][1:],[F(-7,6),F(2,3)]);verified(self,d,o)
    def test_empty_history(self):
        d=model();o=solve(d);self.assertEqual(o['completed_steps'],0);self.assertEqual(o['total_work'],0);verified(self,d,o)
    def test_against_direct_histories(self):
        rng=random.Random(20261202)
        for _ in range(120):
            e0=F(rng.randrange(-5,6),3);els=[]
            for i in range(rng.randrange(1,5)):
                k=F(rng.randrange(1,7),rng.randrange(1,4));Y=F(rng.randrange(1,7),rng.randrange(1,4));p=e0+Y/k*F(rng.randrange(-4,5),4);els.append({'k':str(k),'yield':str(Y),'plastic0':str(p)})
            path=[e0]+[F(rng.randrange(-16,17),4) for _ in range(8)]
            d=model(str(F(rng.randrange(1,5),rng.randrange(1,5))),[],els,str(e0));ref=old(d,path)
            d['steps']=[step('stress',r['stress']) if i%2==0 else step('strain',r['strain']) for i,r in enumerate(ref['records'][1:])]
            o=solve(d);self.assertEqual(o['records'],ref['records']);self.assertEqual(o['total_work'],ref['total_work']);verified(self,d,o)
    def test_no_elastic_interior_reference(self):
        rng=random.Random(41)
        for _ in range(80):
            els=[{'k':rng.randrange(1,7),'yield':rng.randrange(1,7),'plastic0':0} for _ in range(3)];p=F(rng.randrange(-20,21),10)
            d=model(0,[],els);ref=old(d,[0,p]);s=ref['records'][-1]['stress'];cap=sum(x['yield'] for x in els)
            d['steps']=[step('stress',s)];o=solve(d)
            if abs(s)<cap:self.assertEqual(o['records'][-1]['strain'],p)
            else:self.assertEqual(o['status'],'AMBIGUOUS_STRESS_ENDPOINT')
            verified(self,d,o)
    def test_work_independent_quadrature(self):
        d=model('1/3',[step('stress','7/2'),step('strain','-5/4'),step('stress','1/5')],[{'k':2,'yield':1,'plastic0':0},{'k':3,'yield':2,'plastic0':0}]);o=solve(d)
        from test_hysteresis import ref_segment
        for a,b in zip(o['records'],o['records'][1:]):
            w=F(d['elastic_k'])*(b['strain']**2-a['strain']**2)/2
            for el,p in zip(d['elements'],a['plastic']):w+=ref_segment(F(el['k']),F(el['yield']),p,a['strain'],b['strain'])[2]
            self.assertEqual(b['work'],w);self.assertGreaterEqual(b['dissipation'],0)
        verified(self,d,o)
    def test_force_witness_tamper(self):
        d=model(1,[step('stress',3)]);o=encode(solve(d));o['records'][1]['strain']='3';self.assertFalse(verify(d,o))
    def test_ledger_tamper(self):
        d=model(1,[step('stress',3)]);o=encode(solve(d));o['total_dissipation']='0';self.assertFalse(verify(d,o))
    def test_ray_tamper(self):
        d=model(0,[step('stress',1)]);o=encode(solve(d));o['terminal']['strain_interval']=['0',None];self.assertFalse(verify(d,o))
    def test_early_stop_tamper(self):
        d=model(1,[step('stress',2)]);o=encode(solve(model(1)));self.assertFalse(verify(d,o))
    def test_independent_active_set_inverse(self):
        rng=random.Random(57)
        for trial in range(120):
            e=F(rng.randrange(-4,5),3);k0=F(trial%2);els=[];params=[]
            for _ in range(3):
                k=F(rng.randrange(1,5));y=F(rng.randrange(1,6));p=e+y/k*F(rng.randrange(-2,3),2)
                params.append((k,y,p));els.append({'k':str(k),'yield':str(y),'plastic0':str(p)})
            cap=sum(y for k,y,p in params);target=F(rng.randrange(-20,21),5) if k0 else cap*F(rng.randrange(-9,10),10)
            candidates=set()
            # Independent oracle: enumerate elastic/yielding branch choices,
            # solve the linear balance, then impose the associated inequalities.
            for states in itertools.product((-1,0,1),repeat=len(params)):
                a=k0+sum(k for (k,y,p),s in zip(params,states) if s==0)
                if a==0:continue
                b=sum(s*y if s else -k*p for (k,y,p),s in zip(params,states));f=(target-b)/a
                if all((k*(f-p)<=-y if s==-1 else k*(f-p)>=y if s==1 else abs(k*(f-p))<=y) for (k,y,p),s in zip(params,states)):candidates.add(f)
            self.assertEqual(len(candidates),1)
            d=model(str(k0),[step('stress',target)],els,str(e));o=solve(d)
            self.assertEqual(o['records'][-1]['strain'],candidates.pop());verified(self,d,o)
    def test_representation_bound_is_explicit(self):
        k='1/'+str(10**150+3);target='1/'+str(10**150+7)
        d=model(k,[step('stress',target)],[{'k':'1/'+str(10**150+11),'yield':1,'plastic0':0}])
        with self.assertRaisesRegex(ValueError,'derived strain exceeds'):solve(d)
    def test_invalid_models(self):
        d=model();bad=[{**d,'extra':1},{**d,'elastic_k':-1},{**d,'strain0':2},{**d,'steps':[{'control':'stress','target':.1}]},{**d,'steps':[{'control':'time','target':1}]},{**d,'steps':[{'control':'stress','target':1,'rate':2}]},{**d,'elements':[{'k':0,'yield':1,'plastic0':0}]}]
        for x in bad:
            with self.assertRaises(ValueError):solve(x)
if __name__=='__main__':unittest.main()
