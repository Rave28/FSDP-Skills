import copy,unittest
from decision_frontier import analyze

def four():
    return {'models':[{'id':w,'acceptable_actions':a} for w,a in [('L0',['a','b']),('L1',['b','c']),('R0',['a']),('R1',['c'])]],'measurements':{'gate':{'outcomes':{'L0':'L','L1':'L','R0':'R','R1':'R'},'duration':1},'right':{'outcomes':{'R0':0,'R1':1},'duration':1}},'start_time':0,'deadline':2}
class Tests(unittest.TestCase):
    def test_adaptive(self):
        a=analyze(four());self.assertEqual(a['minimum_worst_count'],2);self.assertEqual(a['tree']['measurement'],'gate');l=next(b['next'] for b in a['tree']['branches'] if b['outcome']=='L');self.assertEqual(l['action'],'b');self.assertEqual(l['compatible_models'],['L0','L1'])
    def test_deadline(self):
        d=four();d['deadline']=1;self.assertEqual(analyze(d)['status'],'IMPOSSIBLE_IN_DECLARED_CLASS')
    def test_zero(self):
        d=four();d['models']=d['models'][:2];d['measurements']={};self.assertEqual(analyze(d)['minimum_worst_count'],0)
    def test_pairwise(self):
        d={'models':[{'id':str(i),'acceptable_actions':a} for i,a in enumerate([['a','b'],['b','c'],['a','c']])],'measurements':{},'start_time':0,'deadline':0};a=analyze(d);self.assertEqual(a['status'],'IMPOSSIBLE_IN_DECLARED_CLASS');self.assertEqual(len(a['root_conflict_core']),3)
    def test_empty_world(self):
        d=four();d['models']=[];d['measurements']={};self.assertEqual(analyze(d)['status'],'INCONSISTENT_DATA')
    def test_empty_action(self):
        d=four();d['models'][0]['acceptable_actions']=[];self.assertEqual(analyze(d)['status'],'IMPOSSIBLE_IN_DECLARED_CLASS')
    def test_ready(self):
        d=four();d['measurements']['gate']['ready_at']=1;self.assertEqual(analyze(d)['status'],'IMPOSSIBLE_IN_DECLARED_CLASS');d['deadline']=3;self.assertEqual(analyze(d)['tree']['available_at'],2)
    def test_illegal(self):
        d=four();del d['measurements']['gate']['outcomes']['L0'];self.assertEqual(analyze(d)['status'],'IMPOSSIBLE_IN_DECLARED_CLASS')
    def test_constant(self):
        d=four();d['measurements']['constant']={'outcomes':{m['id']:'same' for m in d['models']},'duration':1};self.assertEqual(analyze(d)['minimum_worst_count'],2)
    def test_xor(self):
        d={'models':[{'id':str(i),'acceptable_actions':['a' if i in (0,3) else 'b']} for i in range(4)],'measurements':{'x':{'outcomes':{str(i):i//2 for i in range(4)},'duration':1},'y':{'outcomes':{str(i):i%2 for i in range(4)},'duration':1}},'start_time':0,'deadline':2};self.assertEqual(analyze(d)['minimum_worst_count'],2)
    def test_typed(self):
        d={'models':[{'id':'1','acceptable_actions':['a']},{'id':'2','acceptable_actions':['b']}],'measurements':{'q':{'outcomes':{'1':True,'2':1},'duration':1}},'start_time':0,'deadline':1};self.assertEqual(analyze(d)['minimum_worst_count'],1)
    def test_duplicate_action(self):
        d=four();d['models'][0]['acceptable_actions']=['a','a'];self.assertRaises(ValueError,analyze,d)
    def test_duplicate_world(self):
        d=four();d['models'].append(copy.deepcopy(d['models'][0]));self.assertRaises(ValueError,analyze,d)
    def test_invalid_time(self):
        d=four();d['measurements']['gate']['duration']=True;self.assertRaises(ValueError,analyze,d)
    def test_null_outcome(self):
        d=four();d['measurements']['gate']['outcomes']['L0']=None;self.assertRaises(ValueError,analyze,d)

class ErasureTests(unittest.TestCase):
    def expand(self,d):
        # Direct alternative: encode every possible failed subset as a static world.
        import itertools,json
        q=list(d['measurements']); k=d.get('erasure_budget',0)
        e={'models':[],'measurements':{x:{**v,'outcomes':{}} for x,v in d['measurements'].items()},'start_time':d['start_time'],'deadline':d['deadline']}
        for m in d['models']:
            for i in range(min(k,len(q))+1):
                for bad in itertools.combinations(q,i):
                    wid=str(len(e['models']))
                    e['models'].append({'id':wid,'acceptable_actions':m['acceptable_actions']})
                    for x,v in d['measurements'].items():
                        if m['id'] in v['outcomes']:
                            e['measurements'][x]['outcomes'][wid]=json.dumps(['erasure'] if x in bad else ['value',v['outcomes'][m['id']]])
        return e

    def replay(self,d,a):
        import itertools,json
        for m in d['models']:
            for i in range(min(d['erasure_budget'],len(d['measurements']))+1):
                for bad in itertools.combinations(d['measurements'],i):
                    node=a['tree']; now=d['start_time']; seen=set()
                    while 'measurement' in node:
                        q=node['measurement'];v=d['measurements'][q]
                        self.assertNotIn(q,seen);seen.add(q)
                        self.assertIn(m['id'],node['compatible_models'])
                        self.assertIn(m['id'],v['outcomes'])
                        now=max(now,v.get('ready_at',0))+v['duration']
                        self.assertEqual(now,node['available_at']);self.assertLessEqual(now,d['deadline'])
                        matches=[b for b in node['branches'] if (b.get('erased') is True if q in bad else 'outcome' in b and json.dumps(b['outcome'])==json.dumps(v['outcomes'][m['id']]))]
                        self.assertEqual(len(matches),1);node=matches[0]['next']
                    self.assertIn(node['action'],m['acceptable_actions'])
                    self.assertLessEqual(len(seen),a['minimum_worst_count'])

    def duplicate(self):
        return {'models':[{'id':'0','acceptable_actions':['a']},{'id':'1','acceptable_actions':['b']}],
                'measurements':{q:{'duration':1,'outcomes':{'0':False,'1':True}} for q in ['first','second']},'start_time':0,'deadline':2,'erasure_budget':1}

    def test_redundant_reads(self):
        d=self.duplicate();a=analyze(d)
        self.assertEqual(a['minimum_worst_count'],2);self.replay(d,a)
        d['deadline']=1;self.assertEqual(analyze(d)['status'],'IMPOSSIBLE_IN_DECLARED_CLASS')
        d['deadline']=2;d['erasure_budget']=2
        self.assertEqual(analyze(d)['status'],'IMPOSSIBLE_IN_DECLARED_CLASS')

    def test_legality_survives_erasure(self):
        d=four();d['erasure_budget']=1;d['deadline']=4
        self.assertEqual(analyze(d)['status'],'IMPOSSIBLE_IN_DECLARED_CLASS')

    def test_invalid_budget(self):
        d=self.duplicate()
        for k in (-1,True,1.5):
            d['erasure_budget']=k;self.assertRaises(ValueError,analyze,d)

    def test_direct_expansion_and_replay(self):
        import random
        rng=random.Random(7107)
        for i in range(256):
            d={'models':[{'id':str(w),'acceptable_actions':[a for a in 'abc' if rng.randrange(2)]} for w in range(1+rng.randrange(4))],
               'measurements':{},'start_time':0,'deadline':rng.randrange(7),'erasure_budget':rng.randrange(3)}
            for q in range(1+rng.randrange(4)):
                d['measurements'][str(q)]={'duration':1+rng.randrange(2),'ready_at':rng.randrange(2),'outcomes':{m['id']:rng.choice([True,1,'x']) for m in d['models'] if rng.randrange(5)}}
            a=analyze(d);b=analyze(self.expand(d))
            self.assertNotEqual(a['status'],'SEARCH_LIMIT');self.assertNotEqual(b['status'],'SEARCH_LIMIT')
            self.assertEqual(a['status'],b['status'],(i,d))
            self.assertEqual(a.get('minimum_worst_count'),b.get('minimum_worst_count'),(i,d))
            if 'tree' in a:self.replay(d,a)

    def test_adaptive_eligibility_with_erasure_redundancy(self):
        d=four();d['deadline']=3;d['erasure_budget']=1
        d['measurements']['gate2']=copy.deepcopy(d['measurements']['gate'])
        d['measurements']['right2']=copy.deepcopy(d['measurements']['right'])
        a=analyze(d);self.assertEqual(a['minimum_worst_count'],3);self.replay(d,a)
        d['deadline']=2;self.assertEqual(analyze(d)['status'],'IMPOSSIBLE_IN_DECLARED_CLASS')

    def test_compressed_worlds_beyond_expansion_limit(self):
        d=self.duplicate();d['erasure_budget']=2;d['deadline']=3
        d['measurements']={str(i):copy.deepcopy(d['measurements']['first']) for i in range(12)}
        a=analyze(d);self.assertEqual(a['minimum_worst_count'],3)
        self.assertEqual(len(self.expand(d)['models']),158)
        self.assertEqual(analyze(self.expand(d))['status'],'SEARCH_LIMIT')
        self.replay(d,a)
