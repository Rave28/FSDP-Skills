import sys,unittest,itertools,random,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from summary_menu import solve

def oracle(d):
    best=None
    for plan in itertools.product(*(range(len(l['options'])+1) for l in d['links'])):
        cost=sum(l['options'][i-1]['cost'] for l,i in zip(d['links'],plan) if i)
        records=[]
        for w in d['worlds']:
            r={n:[w['observations'][n]] for n in d['nodes']}
            for l,i in zip(d['links'],plan):
                if i:r[l['receiver']].append(l['options'][i-1]['table'][w['observations'][l['sender']]])
            records.append(r)
        for actions in itertools.product(*(w['acceptable'] for w in d['worlds'])):
            if all(actions[i]==actions[j] or all(records[i][n]!=records[j][n] for n in d['nodes']) for i,j in itertools.combinations(range(len(records)),2)):
                best=cost if best is None else min(best,cost);break
    return best

def example():return json.loads((Path(__file__).parents[1]/'examples/summary-menu.json').read_text())

class SummaryMenu(unittest.TestCase):
    def test_summary_cheaper_than_full_record(self):
        r=solve(example());self.assertEqual(r['minimum_cost'],1);self.assertEqual(r['selected'],[1]);self.assertEqual(r['plans_examined'],3)
    def test_zero_cost_common(self):
        d=example();d['links']=[]
        for w in d['worlds']:w['acceptable'].append('safe')
        self.assertEqual(solve(d)['minimum_cost'],0)
    def test_no_information(self):
        d=example();d['links']=[];self.assertEqual(solve(d)['status'],'NO_FEASIBLE_PLAN')
    def test_sender_cannot_relay_same_round(self):
        d={'nodes':['A','B','C'],'worlds':[{'id':str(i),'observations':{'A':str(i),'B':'?','C':'?'},'acceptable':[str(i)]} for i in (0,1)],'links':[{'sender':'A','receiver':'B','options':[{'cost':1,'table':{'0':'0','1':'1'}}]},{'sender':'B','receiver':'C','options':[{'cost':1,'table':{'?':'?'}}]}]}
        self.assertIsNone(oracle(d));self.assertEqual(solve(d)['status'],'NO_FEASIBLE_PLAN')
    def test_invalid_table(self):
        d=example();del d['links'][0]['options'][0]['table']['a0']
        with self.assertRaises(ValueError):solve(d)
    def test_generated_oracle(self):
        rng=random.Random(10603)
        for _ in range(100):
            d={'nodes':['A','B'],'worlds':[{'id':str(i),'observations':{n:str(rng.randrange(2)) for n in 'AB'},'acceptable':rng.choice([['0'],['1'],['0','1']])} for i in range(4)],'links':[]}
            for a,b in [('A','B'),('B','A')]:
                dom={w['observations'][a] for w in d['worlds']};d['links'].append({'sender':a,'receiver':b,'options':[{'cost':1,'table':{v:v for v in dom}},{'cost':0,'table':{v:'?' for v in dom}}]})
            r=solve(d);self.assertEqual(r.get('minimum_cost'),oracle(d))
            if 'decoders' in r:
                for w in d['worlds']:
                    actions={row['action'] for rows in r['decoders'].values() for row in rows if w['id'] in row['worlds']};self.assertEqual(len(actions),1);self.assertTrue(actions<=set(w['acceptable']))
