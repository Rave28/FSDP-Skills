"""Fictional coupled offers, commitments and cash; no market or transaction claim."""
import copy
import importlib.util
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2] / 'skills'


def load(owner, file, name):
    path = ROOT / owner / 'scripts' / file
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.path.insert(0, str(path.parent))
    try:
        spec.loader.exec_module(module)
    finally:
        sys.path.pop(0)
    return module


EP = 'entrepreneurial-product-discovery'
MO = 'multi-objective-decision-lens'
PO = 'procurement-and-offer-comparison'
admission = load(EP, 'order_admission.py', 'order_admission_w05c')
quotes = load(PO, 'offers.py', 'quote_offers_w05c')
scenario = load(MO, 'scenario_decisions.py', 'scenario_decisions_w05c')
trade = load(MO, 'bilateral_thresholds.py', 'bilateral_w05c')


def fixture(owner, path):
    return json.loads((ROOT / owner / 'examples' / path).read_text())


def basket_model():
    def offer(id, group, amount, item, deadline):
        return dict(id=id, group=group, source='fictional:'+id+':r1', currency='USD',
                    eligibility='confirmed', expires=10, cost=[amount,amount],
                    fee_group='shared', delivery=[deadline,deadline], units={item:1})
    return dict(currency='USD', as_of=0, budget_minor=8,
                requirements={'kit':{'quantity':1,'deadline':1},'jig':{'quantity':1,'deadline':2}},
                fees={'shared':[1,1]}, incompatible=[],
                offers=[offer('X','X',4,'kit',1),offer('Y','Y',3,'jig',2)])


def accepted_fixture():
    # A fresh fictional USD minor-unit example derived from the sample structure.
    # Do not relabel actual money; recompute synthetic terms-bound event identities.
    data=fixture(EP,'accepted-orders.json');data['currency']='USD'
    for event in data['events']:
        order=next(o for o in data['orders'] if o['id']==event['order_id'])
        event['terms_sha256']=admission.terms_digest('USD',order)
    return data


def scenario_model(received, reserve=6, data=None, offers=None):
    # The receipt cutoff uses the evidence clock. The quote and delivery slots
    # use a relative execution clock beginning after this decision. All amounts
    # are integer USD minor units in this purely fictional model.
    data=accepted_fixture() if data is None else data
    offers=basket_model() if offers is None else offers
    receipt=admission.admit(data)
    if receipt['status']!='DECLARED_ACCEPTANCE_READY':raise ValueError('acceptance held')
    if receipt['currency']!=offers['currency']:raise ValueError('currency mismatch')
    orders={r['terms']['id']:r['terms'] for r in receipt['orders']}
    if set(orders)!={'A','B'}:raise ValueError('required order set differs')
    a,b=orders['A'],orders['B']
    if not (a['earliest']<=1<=a['due'] and b['earliest']<=2<=b['due']):raise ValueError('slot window differs')
    basket=next((r for r in quotes.evaluate(offers)['frontier'] if r['offers']==['X','Y']),None)
    if basket is None:raise ValueError('joint basket held')
    if type(received) is not int or not 0<=received<=a['advance']:raise ValueError('bad received amount')
    cost=basket['cost'][1]
    # Actual available receipts are separate supplied fictional evidence.
    # Cost is payable before delivery; the two serial service slots are fixed.
    return {'objectives':{'net_cash':'max','reserve_required':'min','service':'max'},
            'reserve_limit':reserve,'scenarios':['world'],
            'metric_bounds':{'service':{'min':2}},
            'policies':[{'id':'whole','runs':[{'scenario':'world','actions':['allocate A1 B2'],
                       'history':[['observed-current-terms',str(received)]],
                       'flows':[received,-cost,a['price']-received,b['price']],'metrics':{'service':2}}]}]}


class CommitmentComposition(unittest.TestCase):
    def test_current_acceptance_keeps_exact_non_authority_contract(self):
        data=fixture(EP,'accepted-orders.json')
        r=admission.admit(data)
        self.assertEqual(r['status'],'DECLARED_ACCEPTANCE_READY')
        self.assertEqual(r['authority'],'NOT_GRANTED')
        self.assertEqual(r['orders'][0]['terms']['advance'],2)
        self.assertNotIn('available_cash',r)

    def test_equal_price_changed_revision_is_not_current_acceptance(self):
        data=fixture(EP,'accepted-orders.json')
        data['orders'][0]['revision']='r2'
        r=admission.admit(data)
        self.assertEqual(r['orders'][0]['status'],'HELD_TERMS_MISMATCH')
        self.assertEqual(len(r['orders']),2)
        self.assertEqual(r['status'],'HELD_INPUT')

    def test_unavailable_acceptance_remains_in_required_population(self):
        data=fixture(EP,'accepted-orders.json')
        data['events'][1]['available']=6
        r=admission.admit(data)
        self.assertEqual(r['orders'][1]['status'],'HELD_NO_AVAILABLE_RECORD')
        self.assertEqual(r['status'],'HELD_INPUT')
        self.assertEqual(len(r['orders']),2)

    def test_shared_fee_once_and_joint_deadlines(self):
        r=quotes.evaluate(basket_model())
        self.assertEqual(len(r['frontier']),1)
        b=r['frontier'][0]
        self.assertEqual((b['offers'],b['cost'],b['latest_completion']),(['X','Y'],[8,8],2))
        self.assertEqual(r['execution'],'NO_PURCHASE')

    def test_unknown_charge_and_shared_conflict_are_not_feasible(self):
        m=basket_model();m['fees']['shared']=[1,None]
        r=quotes.evaluate(m)
        self.assertEqual(r['frontier'],[])
        b=next(b for b in r['baskets'] if b['offers']==['X','Y'])
        self.assertEqual(b['status'],'UNRESOLVED')
        m=basket_model();m['incompatible']=[['X','Y']]
        self.assertEqual(quotes.evaluate(m)['frontier'],[])

    def test_same_terminal_surplus_different_cash_prefix(self):
        a=scenario.evaluate(scenario_model(0))['policies']['whole']
        b=scenario.evaluate(scenario_model(2))['policies']['whole']
        self.assertEqual(a['scenario_metrics']['world']['net_cash'],b['scenario_metrics']['world']['net_cash'])
        self.assertEqual((a['worst_initial_reserve'],b['worst_initial_reserve']),(8,6))
        self.assertEqual(a['status'],'INADMISSIBLE')
        self.assertEqual(b['status'],'FEASIBLE_IN_DECLARED_LEDGER')

    def test_promised_or_unreleased_escrow_is_not_spendable(self):
        r=admission.admit(fixture(EP,'accepted-orders.json'))
        self.assertEqual(r['status'],'DECLARED_ACCEPTANCE_READY')
        self.assertEqual(scenario.evaluate(scenario_model(0))['feasible_set'],[])
        self.assertEqual(scenario.evaluate(scenario_model(2))['feasible_set'],['whole'])

    def test_handoff_rejects_held_receipt_and_incompatible_basket(self):
        data=accepted_fixture();data['orders'][0]['revision']='r2'
        with self.assertRaisesRegex(ValueError,'acceptance held'):scenario_model(2,data=data)
        data=fixture(EP,'accepted-orders.json')
        with self.assertRaisesRegex(ValueError,'currency mismatch'):scenario_model(2,data=data)
        offers=basket_model();offers['fees']['shared']=[1,None]
        with self.assertRaisesRegex(ValueError,'joint basket held'):scenario_model(2,offers=offers)

    def test_early_action_cannot_condition_on_later_receipt(self):
        d=scenario_model(2);d['scenarios']=['paid','late'];base=d['policies'][0]['runs'][0]
        a=copy.deepcopy(base);b=copy.deepcopy(base)
        a.update(scenario='paid',history=[['start']],actions=['allocate'])
        b.update(scenario='late',history=[['start']],actions=['hold'],flows=[0,0,0,0],metrics={'service':0})
        d['policies'][0]['runs']=[a,b]
        r=scenario.evaluate(d)['policies']['whole']
        self.assertTrue(any(v['kind']=='ANTICIPATION' for v in r['violations']))

    def test_incentive_and_participation_do_not_imply_budget_balance(self):
        r=trade.analyze(fixture(MO,'bilateral_subsidy.json'))
        self.assertEqual(r['status'],'DSIC_IR_FEASIBLE')
        self.assertFalse(r['exact_balance']['feasible'])
        self.assertFalse(r['weak_no_deficit_feasible'])
        self.assertEqual(r['minimum_worst_subsidy'],4)

    def test_complementary_baskets_remain_on_frontier(self):
        r=quotes.evaluate(fixture(PO,'clinic.json'))
        self.assertEqual({tuple(b['offers']) for b in r['frontier']},{('A','B'),('C',)})
        self.assertEqual({(b['cost'][1],b['latest_completion']) for b in r['frontier']},{(7200,150),(7800,100)})


if __name__=='__main__':unittest.main()
