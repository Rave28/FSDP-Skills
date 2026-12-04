"""New receiving examples; no hidden evaluator or external model calls."""
import copy, itertools, random, sys, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from portfolio import compile_portfolio, conjunction_frontier, lookup, compose
from frontier_revision import revise, dominance, check_certificate

class WitnessTransfer(unittest.TestCase):
    def test_sensor_calibration_any_optimum_vs_identity(self):
        ids=['cheap','reusable','precise','extra']
        queries={'dry':{'cheap':2,'reusable':2,'extra':7},'wet':{'reusable':4,'precise':4},'hot':{'precise':1},'unsupported':{}}
        got=compile_portfolio(ids,queries,source_pin='sensor-rev1')
        def enough(s):
            return all(min((v for p,v in row.items() if p in s),default=None)==min(row.values(),default=None) for row in queries.values())
        direct=next(s for k in range(len(ids)+1) for s in itertools.combinations(ids,k) if enough(s))
        self.assertEqual(got['minimum_size'],len(direct))
        self.assertTrue(enough(got['selected']))
        self.assertIn(set(got['selected']),[{'reusable','precise'},{'cheap','precise'}])
        self.assertEqual(lookup(got,'wrong','wet',got['admission']['wet']['contract_digest'])['status'],'HOLD_CATALOG_REVISION')
        self.assertEqual(lookup(got,got['catalog_digest'],'new','x')['status'],'HOLD_UNKNOWN_QUERY')
        a=got['admission']['wet'];self.assertEqual(compose(got,got['catalog_digest'],'wet',a['contract_digest'],{p:v for p,v in queries['wet'].items() if p in got['selected']})['value'],4)
    def test_multi_use_fixture_conjunction_and_resurrection(self):
        order=['press','lathe','mill','hybrid','backup']
        ctx={'steel':['press','mill','hybrid','backup'],'fine':['lathe','hybrid','backup'],'wide':['mill','hybrid','backup']}
        def direct(order,ctx):
            winners=set()
            for k in range(1,len(ctx)+1):
                for group in itertools.combinations(ctx,k):
                    x=next((p for p in order if all(p in ctx[q] for q in group)),None)
                    if x is not None:winners.add(x)
            return winners
        self.assertEqual(set(conjunction_frontier(order,ctx)['selected']),direct(order,ctx))
        s={p:[q for q in ctx if p in ctx[q]] for p in order};old=dominance(order,s)
        nxt=[p for p in order if p!='hybrid'];new=dominance(nxt,{p:s[p] for p in nxt},old)
        self.assertNotIn('backup',old['frontier']);self.assertIn('backup',new['frontier'])
        self.assertEqual(new['edges'],dominance(nxt,{p:s[p] for p in nxt})['edges'])
    def test_random_complete_frontier_against_direct_conjunctions(self):
        rng=random.Random(2401)
        for _ in range(100):
            order=[f'd{i}' for i in range(5)];ctx={f'c{i}':[p for p in order if rng.randrange(2)] for i in range(4)}
            expected={w for k in range(1,5) for cs in itertools.combinations(ctx,k) if (w:=next((p for p in order if all(p in ctx[c] for c in cs)),None)) is not None}
            f=conjunction_frontier(order,ctx);self.assertEqual(set(f['selected']),expected)
    def test_revision_cost_cache_vs_changed_only(self):
        # A grid retrofit: two query tariffs; the evaluator uses exact energy and surcharge.
        def evaluate(s):return None if not s['legal'] else s['energy']+s['extra']
        def lower(s):return s['energy'] if s['bound'] else None
        def row(e,x,legal=True,bound=True):return dict(energy=e,extra=x,legal=legal,bound=bound)
        m={'summer':{'a':row(5,1),'b':row(9,2),'c':row(7,2)},'winter':{'a':row(8,2),'b':row(3,1),'c':row(5,4)}}
        old=revise(None,m,evaluate,lower,'tariff-v1','r1',force_full=True)
        n=copy.deepcopy(m);n['summer']['b']['extra']=5;n['summer']['c']['extra']=0;n['winter']['a']['extra']=8;n['winter']['b']['extra']=0
        got=revise(old,n,evaluate,lower,'tariff-v1','r2')
        direct=revise(old,n,evaluate,lambda _:None,'tariff-v1','r2')
        full=revise(None,n,evaluate,lower,'tariff-v1','r2',force_full=True)
        self.assertEqual(got['winners'],direct['winners']);self.assertEqual(got['winners'],full['winners']);self.assertLess(got['evaluations'],direct['evaluations']);self.assertTrue(check_certificate(got,n,lower,'tariff-v1','r2'))
        # remove the incumbent and change the tie order by adding an earlier ID
        del n['summer']['a'];n['summer']['0']=row(7,0)
        got2=revise(got,n,evaluate,lower,'tariff-v1','r3');self.assertEqual(got2['winners']['summer'],(7,'0'))
        self.assertTrue(check_certificate(got2,n,lower,'tariff-v1','r3'))
        bad=copy.deepcopy(got2);del bad['cells']['summer']['b']
        with self.assertRaises(ValueError):check_certificate(bad,n,lower,'tariff-v1','r3')
        # changed evaluator identity is not an exact reuse contract
        x=revise(got2,n,evaluate,lower,'tariff-v2','r4');self.assertEqual(x['reused'],0)
    def test_query_dependent_preference_breaks_single_query_union(self):
        cost={'low_mass':{'x':1,'y':12,'z':5},'low_heat':{'x':12,'y':1,'z':5}}
        self.assertEqual({min(row,key=row.get) for row in cost.values()},{'x','y'})
        joint={p:sum(row[p] for row in cost.values()) for p in ('x','y','z')};self.assertEqual(min(joint,key=joint.get),'z')
    def test_no_incumbent_unknown_bound_and_tie(self):
        matrix={'q':{'a':{'c':2,'bound':None},'b':{'c':2,'bound':2},'c':{'c':None,'bound':1}}}
        r=revise(None,matrix,lambda s:s['c'],lambda s:s['bound'],'v','1');self.assertEqual(r['winners']['q'],(2,'a'))
        self.assertTrue(check_certificate(r,matrix,lambda s:s['bound'],'v','1'))
        no={'q':{'x':{'c':None,'bound':20}}};r=revise(None,no,lambda s:s['c'],lambda s:s['bound'],'v','2');self.assertIsNone(r['winners']['q']);self.assertEqual(r['evaluations'],1)

if __name__=='__main__':unittest.main()
