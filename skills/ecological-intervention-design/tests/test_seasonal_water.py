import unittest,json,sys,itertools,random
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R/'scripts'))
from seasonal_water import solve,FIELDS

def load(n):return json.loads((R/'examples'/f'{n}.json').read_text())
class TestSeasonalWater(unittest.TestCase):
    def test_minimum(self):
        r=solve(load('seasonal-storage'));self.assertEqual(r['minimum_capacity'],3);self.assertEqual([x['robust_feasible'] for x in r['capacity_results']],[False,False,True,True])
    def test_foresight_gap(self):
        r=solve(load('shared-prefix-loss'))['capacity_results'][0];self.assertFalse(r['robust_feasible']);self.assertTrue(all(r['each_scenario_feasible_with_foresight'].values()))
    def test_ledger(self):
        for result in solve(load('seasonal-storage'))['capacity_results']:
            for path in result.get('paths',{}).values():
                for a in path:
                    self.assertEqual(a['pond_start']+a['soil_start']+a['pond_inflow']+a['soil_rain'],sum(a[k] for k in ['pond_end','soil_end','pond_evaporation','soil_loss','environment_release','plant_use','pond_spill','soil_drainage']))
                    self.assertLessEqual(a['pond_end'],result['capacity'])
    def test_terminal(self):
        d=load('seasonal-storage');d['terminal_pond_min']=1;self.assertEqual(solve(d)['status'],'NO_COMMON_OFFERED_DESIGN')
    def test_invalid_period(self):
        d=load('seasonal-storage');d['scenarios'][0]['periods'][0]['soil_loss']=-1;self.assertRaises(ValueError,solve,d)
    def test_policy_oracle(self):
        rng=random.Random(1803)
        for _ in range(70):
            cap=rng.randint(1,3);pc=rng.randint(0,3);s0=rng.randrange(cap+1);p0=rng.randrange(pc+1)
            def obs():return tuple(rng.randrange(3) if k in (0,1) else rng.randrange(2) for k in range(6))
            common=obs();seq=[[common,obs()],[common if rng.randrange(2) else obs(),obs()]]
            d=dict(mode='seasonal_design',offered_pond_capacities=[cap],soil_capacity=pc,initial_pond=s0,initial_soil=p0,scenarios=[dict(id=str(i),periods=[dict(zip(FIELDS,o)) for o in w]) for i,w in enumerate(seq)])
            choices=[]
            for w in seq:
                good=[]
                for qs in itertools.product(range(cap+3),repeat=2):
                    s,p=s0,p0;ok=True
                    for o,q in zip(w,qs):
                        i,r,el,sl,e,u=o;aa=max(0,s-el)+i-e-q;bb=max(0,p-sl)+r+q-u
                        if aa<0 or bb<0:ok=False;break
                        s=min(cap,aa);p=min(pc,bb)
                    if ok:good.append(qs)
                choices.append(good)
            yes=any(all(seq[0][:t+1]!=seq[1][:t+1] or x[t]==y[t] for t in range(2)) for x in choices[0] for y in choices[1])
            self.assertEqual(solve(d)['minimum_capacity'] is not None,yes)
if __name__=='__main__':unittest.main()
