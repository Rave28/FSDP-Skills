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
