import copy, json, random, sys, unittest
from fractions import Fraction as F
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'scripts'))
from circuits import run as direct

def run(d):
    from multiport import run
    return run(d)

def example():
    return {'nodes':['g','s','c','a','b'], 'fixed':{'g':0,'s':12},
            'branches':[{'id':k,'a':a,'b':b,'type':'R','value':r}
                        for k,a,b,r in [('r0','s','c',2),('r1','c','a',1),('r2','c','b',1)]],
            'ports':[['a','g'],['b','g']], 'loads':[3,3]}

class Multiport(unittest.TestCase):
    def test_shared_source(self):
        r=run(example())
        self.assertEqual(r['impedance'],[[['3','0'],['2','0']],[['2','0'],['3','0']]])
        self.assertEqual(r['loaded_voltage'],[['9/2','0'],['9/2','0']])
        self.assertEqual(r['total_average_load_power'],'27/2')
        self.assertEqual(r['diagonal_only_voltage'],[['6','0'],['6','0']])
        self.assertTrue(r['lift_verified'])
    def test_joint_power_optimum(self):
        p=run(example())['power_bound']
        self.assertEqual(p['upper_bound'],'72/5')
        self.assertEqual(p['status'],'ATTAINED_BY_ADMITTED_LOADS')
        self.assertEqual(p['loads'],[['5','0'],['5','0']])
    def test_open_port(self):
        d=example();d['loads']=[None,3]
        r=run(d);self.assertEqual(r['load_current'],[['0','0'],['2','0']]);self.assertEqual(r['loaded_voltage'],[['8','0'],['6','0']])
    def test_passive_diagonal_bound_not_attained(self):
        d=example();d['injections']={'a':'22/5','b':'-33/5'}
        r=run(d);self.assertEqual(r['open_voltage'],[['12','0'],['1','0']]);self.assertEqual(r['power_bound']['status'],'BOUND_ONLY_OUTSIDE_ADMITTED_LOADS');self.assertEqual(r['power_bound']['outside_ports'],[1])
    def test_ac_load_and_power(self):
        d=example();d['omega']=1;d['branches'].append({'id':'l','a':'a','b':'b','type':'L','value':2});d['loads']=[[3,1],[3,-2]]
        r=run(d);self.assertTrue(r['passivity_gram_verified']);self.assertTrue(r['lift_verified']);self.assertTrue(r['reciprocity_verified'])
        # Independently stamp the actual series R+L and R+C branches, not Z.
        e=copy.deepcopy(d);e.pop('ports');e.pop('loads');e['nodes']+=['x','y'];e['branches'] += [
            {'id':'la','a':'a','b':'x','type':'R','value':3},{'id':'xa','a':'x','b':'g','type':'L','value':1},
            {'id':'lb','a':'b','b':'y','type':'R','value':3},{'id':'yb','a':'y','b':'g','type':'C','value':'1/2'}]
        v=direct(e)['voltage'];self.assertEqual(r['loaded_voltage'],[v['a'],v['b']])
    def test_singular_loaded_rejected(self):
        d={'nodes':['g','a'],'fixed':{'g':0},'omega':1,'branches':[{'id':'l','a':'a','b':'g','type':'L','value':1}],'ports':[['a','g']],'loads':[[0,-1]]}
        with self.assertRaisesRegex(ValueError,'singular loaded'):run(d)
    def test_reactive_no_finite_pd_certificate(self):
        d={'nodes':['g','a'],'fixed':{'g':0},'omega':1,'injections':{'a':1},'branches':[{'id':'l','a':'a','b':'g','type':'L','value':1}],'ports':[['a','g']],'loads':[None]}
        self.assertEqual(run(d)['power_bound']['status'],'NO_POSITIVE_DEFINITE_BOUND_CERTIFICATE')
    def test_reversed_port(self):
        d=example();d['ports'][1]=['g','b'];r=run(d)
        self.assertEqual(r['impedance'][0][1],['-2','0']);self.assertEqual(r['loaded_voltage'][1],['-9/2','0']);self.assertEqual(r['total_average_load_power'],'27/2')
    def test_invalid_load_and_ports(self):
        for loads in [[-1,3],[0,3],[[3,1],3],[3], [True,3]]:
            d=example();d['loads']=loads
            with self.subTest(loads=loads),self.assertRaises(ValueError):run(d)
        d=example();d['ports']=[['a','a'],['b','g']]
        with self.assertRaises(ValueError):run(d)
    def test_one_port_compatibility(self):
        d=example();d['ports']=d['ports'][:1];d['loads']=[3];r=run(d);e=copy.deepcopy(d);e['port']=e.pop('ports')[0];e['load']=e.pop('loads')[0];p=direct(e)['port']
        self.assertEqual(r['impedance'][0][0],p['thevenin_impedance']);self.assertEqual(r['loaded_voltage'][0],p['specified_load']['voltage']);self.assertEqual(r['power_bound']['upper_bound'],p['max_average_load_power'])
    def test_direct_stamped_dc_cases(self):
        rng=random.Random(613)
        for k in range(48):
            d=example();d['fixed']['s']=rng.randint(-12,12)
            for b in d['branches']:b['value']=rng.randint(1,9)
            d['loads']=[rng.randint(1,12),None if k%4==0 else rng.randint(1,12)]
            r=run(d);e=copy.deepcopy(d);ports=e.pop('ports');loads=e.pop('loads')
            for i,((a,b),load) in enumerate(zip(ports,loads)):
                if load is not None:e['branches'].append({'id':'load'+str(i),'a':a,'b':b,'type':'R','value':load})
            v=direct(e)['voltage'];self.assertEqual(r['loaded_voltage'],[v['a'],v['b']]);self.assertTrue(r['lift_verified'])
            expected=sum(F(v[a][0])**2/F(load) for (a,b),load in zip(ports,loads) if load is not None)
            self.assertEqual(F(r['total_average_load_power']),expected)
    def test_parallel_ports_no_pd_claim(self):
        d=example();d['ports']=[['a','g'],['a','g']];r=run(d);self.assertEqual(r['power_bound']['status'],'NO_POSITIVE_DEFINITE_BOUND_CERTIFICATE');self.assertEqual(r['loaded_voltage'][0],r['loaded_voltage'][1])

if __name__=='__main__':unittest.main()
