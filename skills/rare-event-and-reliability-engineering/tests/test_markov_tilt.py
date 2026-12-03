import json,sys,unittest
from fractions import Fraction as F
from itertools import product
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from markov_tilt import compile_model,path,distributions
BASE=Path(__file__).resolve().parents[1]
def original():return {'P':[['3/4','1/4'],['1/2','1/2']],'rewards':[[0,1],[0,1]],'z':'10/3','h':['1','3/2'],'lambda':2}
def other():return {'P':[['1/3','1/6','1/2']]*3,'rewards':[[-1,0,-2],[0,1,-1],[1,2,0]],'z':2,'h':[1,2,4],'lambda':1}
class MarkovTilt(unittest.TestCase):
    def test_original(self):
        m=compile_model(original());self.assertEqual(m[-1],((F(3,8),F(5,8)),(F(1,6),F(5,6))));self.assertEqual(distributions(m,0,1)['omitting_terminal_factor_mass'],'9/8');self.assertEqual(distributions(m,0,6)['exact_mass'],'1')
    def test_distinct_signed_edge_reward_family(self):
        m=compile_model(other());self.assertEqual(m[-1],((F(1,6),F(1,3),F(1,2)),)*3)
        for n in range(5):
            for s in range(3):
                brute={}
                for seq in product(range(3),repeat=n):
                    r=path(m,s,list(seq));self.assertEqual(r['P'],r['Q']*r['L']);key=(r['endpoint'],r['reward']);brute[key]=brute.get(key,0)+r['P']
                actual={(j,k):F(p) for j,k,p in distributions(m,s,n)['joint']};self.assertEqual(brute,actual);self.assertEqual(sum(brute.values()),1)
    def test_bounded_stopping_prefix_partition(self):
        m=compile_model(other());prefixes=[]
        def visit(seq):
            if len(seq)==4 or (seq and seq[-1]==2):prefixes.append(seq);return
            for j in range(3):visit(seq+[j])
        visit([]);p=q=w=F(0)
        for seq in prefixes:
            row=path(m,0,seq);p+=row['P'];q+=row['Q'];w+=row['Q']*row['L']
        self.assertEqual((p,q,w),(1,1,1))
    def test_sparse_support(self):
        m=compile_model({'P':[[1,0],[0,1]],'rewards':[[0,-1],[1,0]],'z':2,'h':[1,2],'lambda':1});self.assertFalse(path(m,0,[1])['in_support']);self.assertEqual(distributions(m,0,5)['joint'],[[0,0,'1']])
    def test_invalid_eigenpair_and_input(self):
        for field,value in [('lambda',3),('h',[1,0]),('z',0),('P',[[1,1],[0,1]]),('rewards',[[False,1],[0,1]])]:
            x=original();x[field]=value
            with self.assertRaises(ValueError):compile_model(x)
    def test_example_files(self):
        for n,fn in [(2,'markov-tilt.json'),(3,'markov-edge-tilt.json')]:
            m=compile_model(json.loads((BASE/'examples'/fn).read_text()));self.assertEqual(len(m[0]),n);self.assertEqual(distributions(m,0,4)['exact_mass'],'1')
if __name__=='__main__':unittest.main()
