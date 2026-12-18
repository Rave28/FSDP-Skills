import itertools
import pathlib
import random
import sys
import unittest
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'scripts'))
from join_tree_target import analyze

def bag(i,p,vs,rows):
    return dict(id=i,parent=p,variables=vs,rows=[list(r) for r in rows])

def oracle(d):
    vs=sorted({v for b in d['bags'] for v in b['variables']})
    domains={v:sorted({r[b['variables'].index(v)] for b in d['bags'] if v in b['variables'] for r in b['rows']}) for v in vs}
    feasible=[]
    for r in itertools.product(*(domains[v] for v in vs)):
        w=dict(zip(vs,r))
        if all([w[v] for v in b['variables']] in b['rows'] for b in d['bags']):
            feasible.append((sum(values[w[v]] for v,values in d['weights'].items()),w))
    return feasible

class JoinTreeTests(unittest.TestCase):
    def test_random_direct_oracle(self):
        rng=random.Random(801)
        universe=list(itertools.product('01',repeat=2))
        for i in range(512):
            n=2+rng.randrange(5)
            # Tree of binary edge relations; repeat a variable on adjacent source bags.
            bags=[bag('b0',None,['v0','v1'],[r for r in universe if rng.randrange(4)])]
            for j in range(1,n-1):
                parent=rng.randrange(j)
                shared=rng.choice(bags[parent]['variables'])
                bags.append(bag('b'+str(j),'b'+str(parent),[shared,'v'+str(j+1)],[r for r in universe if rng.randrange(4)]))
            d={'bags':bags,'weights':{f'v{j}':{'0':rng.randrange(-3,4),'1':rng.randrange(-3,4)} for j in range(n)}}
            a=analyze(d);f=oracle(d)
            self.assertEqual(a['compatible_count'],len(f),i)
            if not f:
                self.assertEqual(a['status'],'INCONSISTENT_DATA')
                continue
            self.assertEqual(a['minimum'],min(x[0] for x in f));self.assertEqual(a['maximum'],max(x[0] for x in f))
            self.assertIn((a['minimum'],a['minimum_witness']),f)
            self.assertIn((a['maximum'],a['maximum_witness']),f)

    def test_complementarity(self):
        eq=[('0','0'),('1','1')]
        d={'bags':[bag('a',None,['x','h'],eq),bag('b','a',['h','y'],eq)],'weights':{'x':{'0':0,'1':1},'y':{'0':0,'1':-1}}}
        a=analyze(d);self.assertEqual((a['minimum'],a['maximum'],a['compatible_count']),(0,0,2))
        self.assertEqual(a['status'],'IDENTIFIED')

    def test_cycle_rejected(self):
        eq=[('0','0'),('1','1')]
        d={'bags':[bag('a',None,['x','y'],eq),bag('b','a',['y','z'],eq),bag('c','b',['x','z'],[('0','1'),('1','0')])],'weights':{}}
        self.assertRaisesRegex(ValueError,'running intersection',analyze,d)

    def test_duplicate_and_empty(self):
        d={'bags':[bag('a',None,['x'],[('0',),('0',)])],'weights':{}}
        self.assertRaises(ValueError,analyze,d)
        d['bags'][0]['rows']=[];self.assertEqual(analyze(d)['status'],'INCONSISTENT_DATA')

    def test_large_factorization(self):
        n=40
        d={'bags':[bag(str(i),None if i==0 else str(i-1),[str(i),str(i+1)],itertools.product('01',repeat=2)) for i in range(n-1)],
           'weights':{str(i):{'0':0,'1':1} for i in range(n)}}
        a=analyze(d);self.assertEqual((a['compatible_count'],a['minimum'],a['maximum']),(2**n,0,n))

    def test_empty_separator(self):
        d={'bags':[bag('a',None,['x'],[('0',),('1',)]),bag('b','a',['y'],[('0',),('1',)])],'weights':{}}
        self.assertEqual(analyze(d)['compatible_count'],4)

    def test_multivariable_separator_and_order(self):
        rows=list(itertools.product('01',repeat=3))
        d={'bags':[bag('leaf','root',['z','h','v'],[r for r in rows if r[0]==r[1]]),
                   bag('root',None,['h','v','x'],[r for r in rows if r[0]==r[2]])],
           'weights':{'z':{'0':0,'1':2}, 'x':{'0':0,'1':-2}, 'h':{'0':0,'1':1}}}
        a=analyze(d);f=oracle(d);self.assertEqual(a['compatible_count'],4)
        self.assertEqual((a['minimum'],a['maximum']),(0,1))
        self.assertIn((a['maximum'],a['maximum_witness']),f)

    def test_inconsistent_shared_interface(self):
        d={'bags':[bag('a',None,['x','h'],[('0','0')]),bag('b','a',['h','y'],[('1','1')])],'weights':{}}
        self.assertEqual(analyze(d),{'status':'INCONSISTENT_DATA','compatible_count':0})

    def test_invalid_weight_and_disconnected(self):
        d={'bags':[bag('a',None,['x'],[('0',)])],'weights':{'x':{'0':True}}}
        self.assertRaises(ValueError,analyze,d)
        d['weights']={};d['bags'] += [bag('b','c',['y'],[('0',)]),bag('c','b',['y'],[('0',)])]
        self.assertRaisesRegex(ValueError,'disconnected',analyze,d)
