import copy,itertools,random,sys,unittest
from fractions import Fraction as F
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from liquidity_order import solve

def fixture():
    return {'accounts':{'cash':{'kind':'asset','cash':True},'restricted':{'kind':'asset','cash':True},'receivable':{'kind':'asset'},'capital':{'kind':'equity'},'sales':{'kind':'revenue'},'wages':{'kind':'expense'}},'opening':{'cash':20,'capital':-20},'free_cash_account':'cash','events':[{'id':'sale','postings':{'receivable':100,'sales':-100}}, {'id':'payment','postings':{'wages':60,'cash':-60},'cash_class':'operating'}, {'id':'collection','postings':{'cash':100,'receivable':-100},'cash_class':'operating'}], 'precedence':[['sale','collection']]}

class LiquidityTests(unittest.TestCase):
    def test_identical_totals_different_funding(self):
        r=solve(fixture());self.assertEqual(r['status'],'EXACT_ORDER_EXTREMA');self.assertEqual(r['additional_opening_cash_extrema'],[0,40]);self.assertEqual(r['profit'],40);self.assertEqual(r['closing_free_cash_before_topup'],60);self.assertEqual(r['minimum_witness']['required_topup'],0);self.assertEqual(r['maximum_witness']['required_topup'],40)
    def test_protected_order(self):
        d=fixture();d['precedence']+=[['collection','payment']];r=solve(d);self.assertEqual(r['additional_opening_cash_extrema'],[0,0])
    def test_restricted_pool_cannot_be_repaired_by_free_cash(self):
        d=fixture();d['events']=[{'id':'unlock','postings':{'cash':10,'restricted':-10}}];d['precedence']=[];r=solve(d);self.assertEqual(r['status'],'NO_ADMISSIBLE_ORDER');self.assertNotIn('additional_opening_cash_extrema',r)
    def test_restricted_transfer_order(self):
        d=fixture();d['events']=[{'id':'lock','postings':{'cash':-30,'restricted':30}},{'id':'unlock','postings':{'cash':30,'restricted':-30}}];d['precedence']=[];r=solve(d);self.assertEqual(r['additional_opening_cash_extrema'],[10,10]);self.assertEqual(r['minimum_witness']['order'],['lock','unlock'])
    def test_cycles_and_unbalanced_events(self):
        d=fixture();d['precedence']+=[['collection','sale']];self.assertEqual(solve(d)['status'],'NO_ADMISSIBLE_ORDER')
        d=fixture();d['events'][0]['postings']['sales']=-99;self.assertRaises(ValueError,solve,d)
    def test_duplicate_event_rejected(self):
        d=fixture();d['events'].append(copy.deepcopy(d['events'][1]));self.assertRaises(ValueError,solve,d)
    def test_independent_permutation_oracle(self):
        rng=random.Random(622)
        for _ in range(80):
            d=fixture();n=rng.randint(1,6);d['events']=[];d['precedence']=[];d['opening']={'cash':rng.randint(0,5),'capital':0};d['opening']['capital']=-d['opening']['cash'];delta=[]
            for i in range(n):
                v=rng.choice([-7,-4,-1,1,3,8]);delta.append(v);d['events'].append({'id':str(i),'postings':{'cash':v,'capital':-v},'cash_class':'financing'})
            for i in range(n):
                for j in range(i+1,n):
                    if rng.random()<0.25:d['precedence'].append([str(i),str(j)])
            vals=[]
            for p in itertools.permutations(range(n)):
                pos={str(i):k for k,i in enumerate(p)}
                if any(pos[i]>=pos[j] for i,j in d['precedence']):continue
                cash=d['opening']['cash'];deficit=0
                for i in p:cash+=delta[i];deficit=max(deficit,-cash)
                vals.append(deficit)
            original=copy.deepcopy(d);r=solve(d);self.assertEqual(r['additional_opening_cash_extrema'],[min(vals),max(vals)]);self.assertEqual(d,original)
    def test_exact_rational_and_discrete_extrema(self):
        d=fixture();d['events'][1]['postings']={'wages':'121/2','cash':'-121/2'};r=solve(d);self.assertEqual(r['additional_opening_cash_extrema'],[0,F(81,2)])
