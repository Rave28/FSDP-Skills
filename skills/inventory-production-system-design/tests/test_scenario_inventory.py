import json,sys,unittest,random,itertools,copy
from pathlib import Path
from fractions import Fraction as F
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from scenario_inventory import solve

def fixture():return json.loads((ROOT/'examples/correlated-regimes.json').read_text())
class TestScenario(unittest.TestCase):
    def test_correlation(self):
        r=solve(fixture());self.assertEqual(r['minimum_expected_cost'],F(5,2));self.assertEqual(r['expected_lost_units'],F(1,2));self.assertEqual(r['expected_requested_units'],F(1,2));self.assertEqual(r['minimum_expected_cost'],r['replayed_expected_cost'])
    def test_unrevealed_signal(self):
        d=fixture();d['shared_capacity']=[1,0];r=solve(d);self.assertEqual(r['minimum_expected_cost'],F(3));self.assertEqual(len([x for x in r['policy'] if x['period']==0]),1)
    def test_initial_signal(self):
        d=fixture();d['shared_capacity']=[1,0];d['scenarios'][1]['periods'][0]['signal']='high';r=solve(d);self.assertEqual(r['minimum_expected_cost'],F(5,2));self.assertEqual(len([x for x in r['policy'] if x['period']==0]),2)
    def test_same_marginals_independent_worlds(self):
        d=fixture();d['scenarios']=[{'id':str(a)+str(b),'probability':'1/4','periods':[{'signal':'unknown','demand':[a],'supply':[1]},{'signal':'unknown','demand':[b],'supply':[1]}]} for a,b in itertools.product([0,1],repeat=2)]
        r=solve(d);self.assertEqual(r['minimum_expected_cost'],F(3));self.assertEqual(r['expected_demand_units'],solve(fixture())['expected_demand_units']);self.assertEqual(r['expected_requested_units'],F(1))
    def test_limit(self):
        d=fixture();d['max_evaluations']=1;self.assertEqual(solve(d)['status'],'SEARCH_LIMIT')
    def test_bad_probability(self):
        d=fixture();d['scenarios'][0]['probability']='1/3'
        with self.assertRaises(ValueError):solve(d)
    def test_lead_one(self):
        d=fixture();d['lead_time']=1;d['shared_capacity']=[1,0];r=solve(d);self.assertEqual(r['minimum_expected_cost'],F(3));self.assertEqual(r['expected_lost_units'],F(1,2))
    def test_two_period_enumeration(self):
        rng=random.Random(19)
        for _ in range(60):
            d=fixture();d['shared_capacity']=[1,1];d['items'][0]['order_cost']=rng.randrange(1,4);d['items'][0]['shortage_cost']=rng.randrange(1,6);d['items'][0]['holding_cost']=rng.randrange(2);d['lead_time']=rng.randrange(2)
            for w in d['scenarios']:
                for p in w['periods']:p['demand']=[rng.randrange(2)];p['supply']=[rng.randrange(2)]
            # Enumerate policies: root order, then orders keyed by first fully observed demand/supply.
            hist=sorted({(w['periods'][0]['demand'][0],w['periods'][0]['supply'][0]) for w in d['scenarios']});vals=[];it=d['items'][0]
            for a in [0,1]:
                for rest in itertools.product([0,1],repeat=len(hist)):
                    cost=F(0);ok=True;pol=dict(zip(hist,rest))
                    for w in d['scenarios']:
                        s=0;wc=0;h=(w['periods'][0]['demand'][0],w['periods'][0]['supply'][0]);orders=[a,pol[h]]
                        for t,p in enumerate(w['periods']):
                            o=orders[t];dem=p['demand'][0];rec=min(o,p['supply'][0]);av=s+(0 if d['lead_time'] else rec);remain=max(av-dem,0);nxt=remain+(rec if d['lead_time'] else 0)
                            if av>1 or nxt>1:ok=False;break
                            wc+=o*it['order_cost']+remain*it['holding_cost']+max(dem-av,0)*it['shortage_cost'];s=nxt
                        cost+=F(1,2)*(wc+s*it['terminal_cost'])
                    if ok:vals.append(cost)
            self.assertEqual(solve(d)['minimum_expected_cost'],min(vals))
