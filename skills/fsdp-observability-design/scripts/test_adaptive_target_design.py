import itertools
import unittest
from unittest.mock import patch
from adaptive_target_design import analyze


def selector(branch_limited=False, deadline=2):
    ids=[''.join(map(str,bits)) for bits in itertools.product((0,1),repeat=3)]
    measurements={name:{'outcomes':{i:int(i[j]) for i in ids},'duration':1}
                  for j,name in enumerate(('gate','left','right'))}
    if branch_limited:
        for name,g in [('left','0'),('right','1')]:
            measurements[name]['outcomes']={i:v for i,v in measurements[name]['outcomes'].items() if i[0]==g}
    return {'models':[{'id':i,'target':int(i[1] if i[0]=='0' else i[2])} for i in ids],
            'measurements':measurements,'start_time':0,'deadline':deadline}


def replay(test,p,result):
    targets={m['id']:m['target'] for m in p['models']}
    depths=[]
    for w in targets:
        node=result['tree']; t=p['start_time']; used=set(); C=set(targets)
        while 'measurement' in node:
            name=node['measurement']; spec=p['measurements'][name]
            test.assertNotIn(name,used); used.add(name)
            test.assertTrue(C <= set(spec['outcomes']))
            t=max(t,spec.get('ready_at',0))+spec['duration']
            test.assertEqual(t,node['available_at']); test.assertLessEqual(t,p['deadline'])
            y=spec['outcomes'][w]
            C={x for x in C if type(spec['outcomes'][x]) is type(y) and spec['outcomes'][x]==y}
            node=next(b['next'] for b in node['branches'] if type(b['outcome']) is type(y) and b['outcome']==y)
        test.assertIs(type(node['target']),type(targets[w])); test.assertEqual(node['target'],targets[w])
        test.assertEqual(set(node['compatible_models']),C)
        test.assertEqual(node['decision_time'],t)
        depths.append(len(used))
    test.assertEqual(max(depths),result['minimum_worst_count'])


class AdaptiveTests(unittest.TestCase):
    def test_selector_strictly_improves_fixed_design(self):
        from finite_target_design import analyze as fixed
        p=selector(); r=analyze(p)
        self.assertEqual(r['status'],'MINIMUM_FOUND'); self.assertEqual(r['minimum_worst_count'],2)
        self.assertEqual(fixed({'models':p['models'],'measurements':{k:v['outcomes'] for k,v in p['measurements'].items()}})['design']['minimum_count'],3)
        replay(self,p,r)

    def test_branch_eligibility_is_information_conditioned(self):
        p=selector(True); r=analyze(p)
        self.assertEqual(r['tree']['measurement'],'gate'); self.assertEqual(r['minimum_worst_count'],2)
        replay(self,p,r)

    def test_one_late_branch_blocks_guarantee(self):
        p=selector(True); p['measurements']['right']['ready_at']=2
        self.assertEqual(analyze(p)['status'],'IMPOSSIBLE_IN_DECLARED_CLASS')

    def test_exact_deadline_and_waiting(self):
        p=selector(True,3); p['measurements']['right']['ready_at']=2
        r=analyze(p); self.assertEqual(r['minimum_worst_count'],2); replay(self,p,r)

    def test_inconsistency_and_already_identified(self):
        self.assertEqual(analyze({'models':[],'measurements':{},'start_time':0,'deadline':0})['status'],'INCONSISTENT_DATA')
        p=selector(); p['models']=[dict(m,target=0) for m in p['models']]
        r=analyze(p); self.assertEqual(r['minimum_worst_count'],0); replay(self,p,r)

    def test_typed_labels(self):
        p={'models':[{'id':'a','target':1},{'id':'b','target':True}],
           'measurements':{'m':{'outcomes':{'a':1,'b':True},'duration':1}},'start_time':0,'deadline':1}
        r=analyze(p); self.assertEqual(r['minimum_worst_count'],1); replay(self,p,r)

    def test_no_legal_measurement(self):
        p=selector(True); del p['measurements']['gate']
        self.assertEqual(analyze(p)['status'],'IMPOSSIBLE_IN_DECLARED_CLASS')

    def test_search_limit_not_impossibility(self):
        with patch('adaptive_target_design.MAX_STATES',0):
            self.assertEqual(analyze(selector())['status'],'SEARCH_LIMIT')

    def test_input_validation(self):
        for value in [0,-1,True,1.2]:
            p=selector(); p['measurements']['gate']['duration']=value
            with self.assertRaises(ValueError): analyze(p)
        p=selector(); p['measurements']['gate']['outcomes']['bad']=0
        with self.assertRaises(ValueError): analyze(p)
        p=selector(); p['models'].append(p['models'][0])
        with self.assertRaises(ValueError): analyze(p)
        p=selector(); p['deadline']=-1
        with self.assertRaises(ValueError): analyze(p)

    def test_against_depth_bounded_tree_feasibility(self):
        # Separate existential tree enumeration by allowed depth, without DP scores.
        ids=('a','b','c'); bits=list(itertools.product((0,1),repeat=3))
        def can(C,remaining,t,depth,targets,ms,deadline):
            if len({targets[w] for w in C})==1: return True
            if depth==0: return False
            for m in remaining:
                spec=ms[m]; end=max(t,spec.get('ready_at',0))+spec['duration']
                if end>deadline or not C<=set(spec['outcomes']): continue
                vals={spec['outcomes'][w] for w in C}
                if all(can({w for w in C if spec['outcomes'][w]==v},remaining-{m},end,depth-1,targets,ms,deadline) for v in vals): return True
            return False
        for target in bits:
            for col0 in bits:
                for col1 in bits:
                    ts=dict(zip(ids,target)); ms={k:{'outcomes':dict(zip(ids,col)),'duration':1} for k,col in [('A',col0),('B',col1)]}
                    for deadline in (1,2):
                        p={'models':[{'id':w,'target':ts[w]} for w in ids],'measurements':ms,'start_time':0,'deadline':deadline}
                        opt=next((d for d in range(3) if can(set(ids),set(ms),0,d,ts,ms,deadline)),None)
                        r=analyze(p)
                        if opt is None: self.assertEqual(r['status'],'IMPOSSIBLE_IN_DECLARED_CLASS')
                        else: self.assertEqual(r['minimum_worst_count'],opt); replay(self,p,r)

if __name__=='__main__': unittest.main()
