import itertools
import random
import unittest
from finite_precision_frontier import analyze
from finite_target_design import atom

def direct(d):
    t={m['id']:m['target'] for m in d['models']}
    W=[w for w in t if all(atom(d['measurements'][q][w])==atom(v) for q,v in d.get('observations',{}).items())]
    names=sorted(set(d['measurements'])-set(d.get('observations',{})))
    result=[]
    if not W:return W,result
    for k in range(len(names)+1):
        opt=None;ties=0
        for s in itertools.combinations(names,k):
            groups={}
            for w in W:
                key=tuple(atom(d['measurements'][q][w]) for q in s)
                groups.setdefault(key,[]).append(t[w])
            width=max(max(v)-min(v) for v in groups.values())
            if opt is None or width<opt:opt=width;ties=1
            elif width==opt:ties+=1
        result.append((opt,ties))
    return W,result

class PrecisionTests(unittest.TestCase):
    def check(self,d):
        a=analyze(d);W,front=direct(d)
        if not W:self.assertEqual(a['status'],'INCONSISTENT_DATA');return
        self.assertEqual([(r['worst_width'],r['optimal_panel_count']) for r in a['frontier']],front)
        t={m['id']:m['target'] for m in d['models']}
        for row in a['frontier']:
            x,y=row['witness'];self.assertIn(x,W);self.assertIn(y,W)
            self.assertEqual(abs(t[x]-t[y]),row['worst_width'])
            self.assertEqual(len(row['measurements']),row['count'])
            self.assertTrue(all(atom(d['measurements'][q][x])==atom(d['measurements'][q][y]) for q in row['measurements']))
            cells={}
            for w in W:
                cells.setdefault(tuple(atom(d['measurements'][q][w]) for q in row['measurements']),[]).append(t[w])
            self.assertEqual(max(max(v)-min(v) for v in cells.values()),row['worst_width'])
        if 'tolerance' in d:
            self.assertEqual(a['minimum_count_for_tolerance'],next((i for i,(v,_) in enumerate(front) if v<=d['tolerance']),None))

    def test_xor(self):
        d={'models':[dict(id=str(i),target=10*(i//2 ^ i%2)) for i in range(4)],
           'measurements':{'x':{str(i):i//2 for i in range(4)},'y':{str(i):i%2 for i in range(4)}},'tolerance':0}
        self.check(d);a=analyze(d)
        self.assertEqual([r['worst_width'] for r in a['frontier']],[10,10,0])
        d['measurements']['direct']={m['id']:m['target'] for m in d['models']}
        self.check(d);self.assertEqual(analyze(d)['minimum_count_for_tolerance'],1)

    def test_partial_and_irreducible(self):
        d={'models':[dict(id=str(i),target=v) for i,v in enumerate([0,2,10,13])],
           'measurements':{'cluster':{str(i):i//2 for i in range(4)}},'tolerance':3}
        self.check(d);a=analyze(d)
        self.assertEqual([r['worst_width'] for r in a['frontier']],[13,3])
        self.assertEqual(a['frontier'][1]['minimax_absolute_error'],{'numerator':3,'denominator':2})
        d['tolerance']=2;self.assertIsNone(analyze(d)['minimum_count_for_tolerance'])

    def test_random_direct_oracle(self):
        rng=random.Random(9001)
        for i in range(512):
            n=1+rng.randrange(7);m=rng.randrange(6)
            d={'models':[dict(id=str(j),target=rng.randrange(-8,9)) for j in range(n)],
               'measurements':{str(q):{str(j):rng.choice([True,1,0,'x']) for j in range(n)} for q in range(m)},'tolerance':rng.randrange(12)}
            if m and rng.randrange(3)==0:d['observations']={'0':rng.choice([True,1,0,'x','absent'])}
            self.check(d)

    def test_typed_and_observed(self):
        d={'models':[dict(id='a',target=-3),dict(id='b',target=4)],
           'measurements':{'q':{'a':True,'b':1}},'observations':{'q':True},'tolerance':0}
        self.check(d);self.assertEqual(analyze(d)['feasible_models'],['a'])
        d['observations']={'q':'absent'};self.check(d)

    def test_invalid_and_limits(self):
        d={'models':[dict(id='a',target=True)],'measurements':{}}
        self.assertRaises(ValueError,analyze,d)
        d['models'][0]['target']=1;d['tolerance']=-1
        self.assertRaises(ValueError,analyze,d);del d['tolerance']
        d['measurements']={str(q):{'a':0} for q in range(17)}
        self.assertEqual(analyze(d)['status'],'SEARCH_LIMIT')

    def test_16_feature_frontier(self):
        d={'models':[dict(id='a',target=0),dict(id='b',target=7)],
           'measurements':{str(q):{'a':0,'b':int(q==15)} for q in range(16)},'tolerance':0}
        a=analyze(d)
        self.assertEqual(a['minimum_count_for_tolerance'],1)
        self.assertEqual(a['frontier'][8]['optimal_panel_count'],6435)
