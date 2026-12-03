import json, random, sys, unittest
from itertools import product
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from distributed import solve

def ex(name):return json.loads((ROOT/'examples'/name).read_text())
class Distributed(unittest.TestCase):
    def test_xor(self):
        r=solve(ex('xor-chain.json'));self.assertEqual(r['first_feasible_round'],2);self.assertFalse(r['history'][1]['feasible']);self.assertEqual(r['history'][1]['decoders']['C']['sources'],['B','C'])
    def test_global_obstruction(self):
        r=solve(ex('agreement-obstruction.json'));a=r['history'][0];self.assertFalse(a['feasible']);self.assertTrue(all(q['locally_acceptable'] for d in a['decoders'].values() for q in d['records']));self.assertEqual(r['first_feasible_round'],1)
    def test_no_message(self):
        d=ex('xor-chain.json');d['rounds']=[];self.assertIsNone(solve(d)['first_feasible_round'])
    def test_common_without_identification(self):
        d=ex('agreement-obstruction.json');d['worlds'][2]['acceptable'].append('Y');self.assertEqual(solve(d)['first_feasible_round'],0)
    def test_all_local_policy_combinations(self):
        rng=random.Random(1502)
        for _ in range(80):
            w=[{'id':str(i),'observations':{n:str(rng.randrange(2)) for n in ['A','B']},'acceptable':[x for x in 'XY' if rng.randrange(2)] or ['X']} for i in range(3)];d={'nodes':['A','B'],'worlds':w,'rounds':[[['A','B']],[['B','A']]]};r=solve(d)
            reach={'A':{'A'},'B':{'B'}}
            for t,h in enumerate(r['history']):
                # Direct enumeration of all deterministic record-to-output functions.
                rec={(i,n):tuple(w[i]['observations'][s] for s in sorted(reach[n])) for i in range(3) for n in d['nodes']};keys=sorted(set((n,v) for (i,n),v in rec.items()));valid=False
                for values in product('XY',repeat=len(keys)):
                    p=dict(zip(keys,values))
                    if all(p[('A',rec[i,'A'])]==p[('B',rec[i,'B'])] and p[('A',rec[i,'A'])] in w[i]['acceptable'] for i in range(3)):valid=True;break
                self.assertEqual(h['feasible'],valid)
                if valid:
                    for n,dec in h['decoders'].items():
                        for row in dec['records']:
                            self.assertTrue(all(row['agreed_action'] in w[int(i)]['acceptable'] for i in row['worlds']))
                if t<2:
                    old={n:set(v) for n,v in reach.items()}
                    for a,b in d['rounds'][t]:reach[b].update(old[a])
    def test_invalid(self):
        d=ex('xor-chain.json');d['rounds'][0].append(['A','A']);self.assertRaises(ValueError,solve,d)
        d=ex('xor-chain.json');d['worlds'][0]['acceptable']=[];self.assertRaises(ValueError,solve,d)
        d=ex('xor-chain.json');d['nodes'].append('A');self.assertRaises(ValueError,solve,d)
