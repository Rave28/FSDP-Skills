import sys,json,unittest,random
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from statements import run

def ex(n):return json.loads((ROOT/'examples'/n).read_text())
class Statements(unittest.TestCase):
    def test_profit_and_gap(self):
        o=run(ex('profit-liquidity.json'));self.assertEqual(o['profit'],40);self.assertEqual(o['closing']['cash'],60);self.assertEqual(o['additional_opening_cash_to_avoid_negative'],40)
    def test_same_totals_different_liquidity(self):
        a=run(ex('profit-liquidity.json'));b=run(ex('receipt-first.json'));self.assertEqual(a['closing'],b['closing']);self.assertEqual(a['cash_flows'],b['cash_flows']);self.assertEqual(b['additional_opening_cash_to_avoid_negative'],0)
    def test_capital_and_debt(self):
        o=run(ex('capital-and-debt.json'));self.assertEqual(o['profit'],-8);self.assertEqual(o['cash_flows'],{'operating':0,'investing':-80,'financing':80});self.assertEqual(o['closing']['liabilities'],80);self.assertEqual(o['closing']['equity_including_period_profit'],2)
    def test_unbalanced(self):
        d=ex('profit-liquidity.json');d['transactions'][0]['postings']['receivable']=101
        with self.assertRaises(ValueError):run(d)
    def test_opening(self):
        d=ex('profit-liquidity.json');d['opening']['cash']=0
        with self.assertRaises(ValueError):run(d)
    def test_cash_class(self):
        d=ex('profit-liquidity.json');del d['transactions'][1]['cash_class']
        with self.assertRaises(ValueError):run(d)
    def test_chronology(self):
        d=ex('profit-liquidity.json');d['transactions'].reverse()
        with self.assertRaises(ValueError):run(d)
    def test_duplicate(self):
        d=ex('profit-liquidity.json');d['transactions'][1]['id']='sale'
        with self.assertRaises(ValueError):run(d)
    def test_transfer(self):
        d=ex('profit-liquidity.json');d['accounts']['bank']={'kind':'asset','cash':True};d['transactions'].append({'id':'transfer','day':11,'postings':{'cash':-5,'bank':5}});self.assertEqual(run(d)['closing']['cash'],60)
    def test_mixed_transfer_rejected(self):
        d=ex('profit-liquidity.json');d['accounts']['bank']={'kind':'asset','cash':True};d['transactions'].append({'id':'mixed','day':11,'postings':{'cash':-6,'bank':5,'wages':1},'cash_class':'operating'})
        with self.assertRaises(ValueError):run(d)
    def test_owner_distribution(self):
        d=ex('receipt-first.json');d['transactions'].append({'id':'dividend','day':11,'postings':{'cash':-10,'capital':10},'cash_class':'financing'});o=run(d);self.assertEqual(o['profit'],40);self.assertEqual(o['direct_equity_movement'],-10);self.assertEqual(o['equity_change'],30)
    def test_generated_ledgers(self):
        r=random.Random(55)
        for _ in range(50):
            d=ex('profit-liquidity.json');opening,sale,wage,received=[r.randint(1,200) for _ in range(4)];received=min(received,sale);d['opening']={'cash':opening,'capital':-opening};d['transactions'][0]['postings']={'receivable':sale,'sales':-sale};d['transactions'][1]['postings']={'wages':wage,'cash':-wage};d['transactions'][2]['postings']={'cash':received,'receivable':-received};o=run(d);self.assertEqual(o['profit'],sale-wage);self.assertEqual(o['closing']['cash'],opening-wage+received);self.assertEqual(o['minimum_cash'],opening-wage);self.assertEqual(o['closing']['assets'],opening+sale-wage)
