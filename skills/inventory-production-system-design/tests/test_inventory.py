import sys, unittest, json, random,itertools
from fractions import Fraction as F
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from inventory import solve
from practical_exact import InputError
ROOT=Path(__file__).resolve().parents[1]
def ex(n):return json.loads((ROOT/'examples'/n).read_text())
# Enumerate full nonanticipative two-period policies, not a memoized Bellman recurrence.
def brute(d):
    caps=[a['capacity'] for a in d['items']];n=len(caps);lead=d['lead_time'];p0,p1=d['periods'];costs=[[F(a[k]) for a in d['items']] for k in ('order_cost','holding_cost','shortage_cost','terminal_cost')]
    def opts(s,p):
        for a in itertools.product(*(range(c+1) for c in caps)):
            if sum(a)>p['shared_capacity']:continue
            out=[]
            for x in p['demand']:
                receipt=[min(a[j],x.get('supply',caps)[j]) for j in range(n)];av=tuple(s[j]+(receipt[j] if lead==0 else 0) for j in range(n));
                if any(x>c for x,c in zip(av,caps)):break
                z=[av[j]-x['quantity'][j] for j in range(n)];b=tuple(max(0,z[j])+(receipt[j] if lead else 0) for j in range(n));g=sum(costs[0][j]*a[j]+costs[1][j]*max(0,z[j])+costs[2][j]*max(0,-z[j]) for j in range(n));out.append((F(x['probability']),b,g))
            if len(out)==len(p['demand']) and all(all(v<=c for v,c in zip(b,caps)) for _,b,_ in out):yield a,out
    v=[]
    for a,first in opts(d['initial'],p0):
        S=sorted({b for _,b,_ in first});pools=[list(opts(s,p1)) for s in S]
        for plans in itertools.product(*pools):
            by=dict(zip(S,plans));value=F(0)
            for p,s,g in first:
                for r,b,h in by[s][1]:value+=p*r*(g+h+sum(costs[3][j]*b[j] for j in range(n)))
            v.append(value)
    return min(v)
class InventoryTests(unittest.TestCase):
    def test_adaptive(self):
        a=solve(ex('adaptive-stock.json'));self.assertEqual(a['minimum_expected_cost'],F(1,2));self.assertEqual(a['expected_lost_units'],0);self.assertEqual(a['unit_fill_ratio'],1);self.assertEqual({tuple(n['state']):tuple(n['order']) for n in a['reachable_policy'] if n['period']==1},{(0,):(1,),(1,):(0,)})
    def test_shared_capacity(self):
        a=solve(ex('shared-production.json'));self.assertEqual(a['minimum_expected_cost'],9);self.assertEqual(a['reachable_policy'][0]['order'],(1,0));self.assertEqual(a['expected_lost_units'],F(3,2))
    def test_lead_time(self):
        a=solve(ex('lead-time.json'));self.assertEqual(a['minimum_expected_cost'],6);self.assertEqual(a['expected_lost_units'],1);self.assertEqual(a['reachable_policy'][0]['order'],(1,));self.assertEqual(a['reachable_policy'][1]['order'],(0,))
    def test_zero_lead_changes_outcome(self):
        d=ex('lead-time.json');d['lead_time']=0;a=solve(d);self.assertEqual(a['minimum_expected_cost'],2);self.assertEqual(a['expected_lost_units'],0)
    def test_terminal_value(self):
        d=ex('lead-time.json');d['items'][0]['terminal_cost']=-3;a=solve(d);self.assertEqual(a['minimum_expected_cost'],4);self.assertEqual(a['reachable_policy'][-1]['order'],(1,))
    def test_no_demand_ratio_undefined(self):
        d=ex('lead-time.json');d['periods'][0]['demand'][0]['quantity']=[0];d['periods'][1]['demand'][0]['quantity']=[0];a=solve(d);self.assertIsNone(a['unit_fill_ratio']);self.assertEqual(a['minimum_expected_cost'],0)
    def test_pathwise_storage_constraint(self):
        d=ex('adaptive-stock.json');d['items'][0]['capacity']=1;d['lead_time']=1;d['periods'][0]['shared_capacity']=1;a=solve(d);self.assertEqual(a['reachable_policy'][0]['order'],(0,))
    def test_joint_probabilities(self):
        d=ex('shared-production.json');d['periods'][0]['demand']=[{'probability':'1/2','quantity':[0,0]},{'probability':'1/2','quantity':[2,2]}];a=solve(d);self.assertEqual(a['minimum_expected_cost'],9)
    def test_generated_full_policy_enumeration(self):
        r=random.Random(603)
        for _ in range(50):
            items=[dict(id=str(j),capacity=2,order_cost=r.randint(0,3),holding_cost=r.randint(0,2),shortage_cost=r.randint(0,5),terminal_cost=r.randint(-2,2)) for j in range(2)];p=[dict(shared_capacity=r.randint(0,2),demand=[dict(probability='1/2',quantity=[r.randint(0,2),r.randint(0,2)],supply=[r.randint(0,2),r.randint(0,2)]) for _ in range(2)]) for k in range(2)];d=dict(mode='plan',items=items,initial=[r.randint(0,2),r.randint(0,2)],lead_time=r.randint(0,1),periods=p);a=solve(d);self.assertEqual(a['minimum_expected_cost'],brute(d));self.assertEqual(a['replayed_expected_cost'],a['minimum_expected_cost']);self.assertEqual(sum(z['probability'] for z in a['terminal_distribution']),1)
    def test_joint_supply_correlation(self):
        d=ex('joint-supply.json');a=solve(d);self.assertEqual(a['minimum_expected_cost'],3);self.assertEqual(a['reachable_policy'][0]['order'],(0,));d['periods'][0]['demand'][0]['supply']=[1];d['periods'][0]['demand'][1]['supply']=[0];b=solve(d);self.assertEqual(b['minimum_expected_cost'],1);self.assertEqual(b['expected_lost_units'],0);self.assertEqual(b['expected_undelivered_units'],F(1,2));self.assertEqual(b['reachable_policy'][0]['order'],(1,))
    def test_uncertain_receipt_lead_time(self):
        d=ex('lead-time.json');d['periods'][0]['demand']=[{'probability':'1/2','quantity':[1],'supply':[0]},{'probability':'1/2','quantity':[1],'supply':[1]}];a=solve(d);self.assertEqual(a['minimum_expected_cost'],F(17,2));self.assertEqual(a['expected_lost_units'],F(3,2));self.assertEqual(a['expected_received_units'],F(1,2))
    def test_search_limit(self):
        d=ex('adaptive-stock.json');d['max_evaluations']=1;self.assertEqual(solve(d)['status'],'SEARCH_LIMIT')
    def test_bad_probability(self):
        d=ex('adaptive-stock.json');d['periods'][0]['demand'][0]['probability']='1/3';self.assertRaises(InputError,solve,d)
    def test_bad_inputs(self):
        for k,v in [('lead_time',2),('initial',[3]),('initial','1'),('max_evaluations',True)]:
            d=ex('adaptive-stock.json');d[k]=v;self.assertRaises(InputError,solve,d)
if __name__=='__main__':unittest.main()
