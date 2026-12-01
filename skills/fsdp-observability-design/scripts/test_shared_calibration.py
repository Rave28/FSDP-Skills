import unittest
from fractions import Fraction as F
from itertools import combinations
from shared_calibration import model, pair_overlap, classify, design, feasible_reading

def mk(rows,labels=None,eps=0,gain=(1,2),offset=(-2,2)):
    return model({'signals':rows,'targets':labels or list(range(len(rows))), 'gain':list(gain),'offset':list(offset),'epsilon':[eps]*len(rows[0])})

class Tests(unittest.TestCase):
    def test_three_sharp(self):
        m=mk([[0,1,2],[0,1,3]])
        self.assertIsNone(pair_overlap(m,0,1,[0,1,2]))
        for s in combinations(range(3),2): self.assertIsNotNone(pair_overlap(m,0,1,s))
        self.assertEqual(design(m)['minimum'],3)
    def test_boundary(self):
        for e,status in [('1/9',False),('1/8',True),('1/7',True)]:
            m=mk([[0,1,2],[0,1,3]],eps=e)
            self.assertEqual(pair_overlap(m,0,1,range(3)) is not None,status)
    def test_empty_design(self):
        self.assertEqual(design(mk([[0,1],[3,4]],['same','same']))['minimum'],0)
    def test_no_design(self):
        self.assertEqual(design(mk([[1,2],[2,4]]))['status'],'IMPOSSIBLE_IN_DECLARED_CLASS')
    def test_inference(self):
        m=mk([[1,4],[2,5],[4,1]],['up','up','down'],eps='1/10')
        r=classify(m,{'0':1,'1':4})
        self.assertEqual(r['status'],'IDENTIFIED'); self.assertEqual(r['target'],'up');self.assertEqual(r['compatible'],[0,1])
    def test_inconsistency(self):
        self.assertEqual(classify(mk([[0,1],[1,0]]),{'0':100})['status'],'INCONSISTENT_DATA')
    def test_ambiguous(self):
        self.assertEqual(classify(mk([[1,2],[2,4]]),{'0':2,'1':4})['status'],'AMBIGUOUS')
    def test_reference(self):
        m=mk([[1,2,0,3],[2,4,0,3]],eps='1/20')
        self.assertIsNotNone(pair_overlap(m,0,1,[0,1,2]))
        self.assertIsNone(pair_overlap(m,0,1,[0,1,3]))
        self.assertEqual(design(m,[0,1])['minimum'],1)
    def test_fixed_calibration(self):
        m=mk([[0,0],[0,1]],eps='1/2',gain=(1,1),offset=(0,0))
        self.assertIsNotNone(pair_overlap(m,0,1,[1]))
        self.assertIsNone(pair_overlap(mk([[0,0],[0,1]],eps='1/3',gain=(1,1),offset=(0,0)),0,1,[1]))
    def test_offset_confounds(self):
        self.assertIsNotNone(pair_overlap(mk([[0,1],[2,3]]),0,1,[0,1]))
        self.assertIsNone(pair_overlap(mk([[0,1],[2,3]],offset=(0,0)),0,1,[0,1]))
    def test_invalid(self):
        for kwargs in [{'gain':(0,1)},{'offset':(2,1)},{'eps':'-1'},{'eps':.1}]:
            with self.assertRaises(ValueError): mk([[0,1],[1,0]],**kwargs)
        with self.assertRaises(ValueError): mk([[1,2],[1]])
    def test_typed_target(self):
        self.assertEqual(design(mk([[0],[5]],[True,1],gain=(1,1),offset=(0,0)))['minimum'],1)
    def test_witness(self):
        m=mk([[0,1,2],[0,1,3]],eps='1/8'); w=pair_overlap(m,0,1,range(3))
        for j,y in zip(range(3),w['record']):
            self.assertLessEqual(abs(y-(w['a']*m['signals'][0][j]+w['b'])),m['epsilon'][j]); self.assertLessEqual(abs(y-(w['ap']*m['signals'][1][j]+w['bp'])),m['epsilon'][j])
    def test_observed_exact_boundary(self):
        m=mk([[1,2],[2,4]],eps='1/20',gain=(1,1),offset=(0,0))
        self.assertIsNotNone(feasible_reading(m,0,{0:F(21,20),1:F(39,20)}))
        self.assertIsNone(feasible_reading(m,0,{0:F(22,20)}))
    def test_indices(self):
        m=mk([[0,1],[1,0]])
        for s in [[0,0],[2],[-1],[True]]:
            with self.assertRaises(ValueError): pair_overlap(m,0,1,s)

if __name__=='__main__': unittest.main()
