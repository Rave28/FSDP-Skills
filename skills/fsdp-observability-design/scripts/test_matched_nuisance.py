import copy
from fractions import Fraction as F
import unittest
from matched_nuisance import solve


def fixture(same=True, eps='0', q=('5','5')):
    return {
        'target_bounds':['9','11'], 'gain_bounds':['9/10','11/10'],
        'reference_bounds':list(q), 'lipschitz':'1',
        'records':[
            {'x':'4/5','r':'0','y':'7','error':eps},
            {'x':'6/5','r':'0','y':'11','error':eps},
            {'x':'6/5','r':'6/5','y':'17','error':eps}],
        'distances':[[0,0,0],[0,0,0],[0,0,0]] if same else [[0,'2/5','2/5'],['2/5',0,0],['2/5',0,0]]
    }


class MatchedNuisanceTests(unittest.TestCase):
    def interval(self,d,lo,hi):
        out=solve(d)
        self.assertEqual(out['status'],'COMPATIBLE')
        self.assertEqual([F(x) for x in out['target_interval']],[F(lo),F(hi)])
        return out

    def test_exact_matched_identifies_gain_and_target(self):
        o=self.interval(fixture(),10,10)
        self.assertEqual(F(o['lower_witness']['gain']),1)

    def test_unmatched_full_ambiguity(self):
        self.interval(fixture(False),9,11)

    def test_approximate_exact_distance(self):
        d=fixture(False)
        d['distances']=[[0,'1/50','1/50'],['1/50',0,0],['1/50',0,0]]
        self.interval(d,'199/20','201/20')

    def test_noise_and_reference_shared(self):
        o=solve(fixture(eps='1/50',q=('199/40','201/40')))
        lo,hi=map(F,o['target_interval'])
        self.assertLess(lo,10); self.assertGreater(hi,10)
        self.assertGreater(lo,9); self.assertLess(hi,11)
        for w in (o['lower_witness'],o['upper_witness']):
            g,a,q=map(F,(w['target'],w['gain'],w['reference']))
            for i,row in enumerate(fixture(eps='1/50')['records']):
                self.assertEqual(a*(g*F(row['x'])+q*F(row['r'])+F(w['nuisance'][i]))+F(w['errors'][i]),F(row['y']))
                self.assertLessEqual(abs(F(w['errors'][i])),F('1/50'))
            self.assertEqual(len(set(w['nuisance'])),1)

    def test_inconsistent_duplicate(self):
        d=fixture(); d['records'][1]['x']='4/5'
        self.assertEqual(solve(d)['status'],'INCONSISTENT')

    def test_fixed_bounds_and_single_record(self):
        d=fixture(); d['records']=d['records'][:1]; d['distances']=[[0]]
        d['gain_bounds']=['1','1']; d['target_bounds']=['10','10']
        self.interval(d,10,10)

    def test_no_reference_does_not_invent_gain(self):
        d=fixture(); d['records']=d['records'][:2]; d['distances']=[[0,0],[0,0]]
        self.interval(d,'100/11',11)

    def test_zero_target_coefficient(self):
        d=fixture(); d['records']=[{'x':'0','r':'0','y':'2','error':'0'}]; d['distances']=[[0]]
        self.interval(d,9,11)

    def test_negative_input_and_offset(self):
        d=fixture(); d['records']=[{'x':'-1','r':'0','y':'-5','error':0}, {'x':1,'r':0,'y':15,'error':0}, {'x':1,'r':1,'y':20,'error':0}]
        self.interval(d,10,10)

    def test_nonmetric_rejected(self):
        d=fixture(); d['distances']=[[0,1,3],[1,0,1],[3,1,0]]
        with self.assertRaises(ValueError):solve(d)

    def test_asymmetry_rejected(self):
        d=fixture(); d['distances'][0][1]=1
        with self.assertRaises(ValueError):solve(d)

    def test_zero_gain_rejected(self):
        d=fixture();d['gain_bounds']=[0,1]
        with self.assertRaises(ValueError):solve(d)

    def test_invalid_error_rejected(self):
        d=fixture();d['records'][0]['error']='-1'
        with self.assertRaises(ValueError):solve(d)

    def test_float_rejected(self):
        d=fixture();d['records'][0]['y']=7.0
        with self.assertRaises(ValueError):solve(d)

    def test_bool_rejected(self):
        d=fixture();d['records'][0]['x']=True
        with self.assertRaises(ValueError):solve(d)

    def test_unknown_field_rejected(self):
        d=fixture();d['extra']=0
        with self.assertRaises(ValueError):solve(d)

    def test_search_cap_rejected(self):
        d=fixture(); d['records']=[copy.deepcopy(d['records'][0]) for _ in range(9)];d['distances']=[[0]*9 for _ in range(9)]
        with self.assertRaises(ValueError):solve(d)

if __name__=='__main__':unittest.main()
