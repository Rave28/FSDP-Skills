import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from quantum import *
class Test(unittest.TestCase):
    def test_identity(self):self.assertEqual(solve({'mode':'channel','input_dim':2,'output_dim':2,'kraus':[[[1,0],[0,1]]]})['status'],'CPTP')
    def test_loss(self):self.assertFalse(solve({'mode':'channel','input_dim':2,'output_dim':2,'kraus':[[[1,0],[0,0]]]})['trace_preserving'])
    def test_transpose(self):
        F=s.Matrix([[1,0,0,0],[0,0,1,0],[0,1,0,0],[0,0,0,1]]);r=channel({'input_dim':2,'output_dim':2,'choi':[[str(x) for x in row] for row in F.tolist()]});self.assertFalse(r['complete_positive']);self.assertTrue(r['trace_preserving'])
    def test_threshold(self):
        for d in range(2,7):
            self.assertEqual(transpose_mix({'dimension':d,'p':f'1/{d+1}'})['status'],'CPTP');self.assertEqual(transpose_mix({'dimension':d,'p':f'1/{d}'})['status'],'POSITIVE_NOT_COMPLETELY_POSITIVE')
    def test_choi_formula(self):
        for p in [s.Rational(0),s.Rational(1,3),s.Rational(1,2),s.Rational(1)]:
            F=s.Matrix([[1,0,0,0],[0,0,1,0],[0,1,0,0],[0,0,0,1]]);J=p*F+(1-p)*s.eye(4)/2;r=channel({'input_dim':2,'output_dim':2,'choi':[[str(x) for x in row] for row in J.tolist()]});self.assertEqual(r['status'],transpose_mix({'dimension':2,'p':str(p)})['status'] if p<=s.Rational(1,3) else 'NOT_CPTP')
    def test_threshold_kraus(self):
        d=3;Ks=[]
        for i in range(d):
            E=s.zeros(d);E[i,i]=s.sqrt(s.Rational(2,d+1));Ks.append(E)
            for j in range(i+1,d):
                E=s.zeros(d);E[i,j]=E[j,i]=1/s.sqrt(d+1);Ks.append(E)
        self.assertEqual(simp(sum((K.H*K for K in Ks),s.zeros(d))),s.eye(d));self.assertEqual(choi(Ks,d,d),s.Matrix(d*d,d*d,lambda i,j:s.Rational(int(i==j)+int(i//d==j%d and i%d==j//d),d+1)))
    def test_complex(self):
        r=channel({'input_dim':2,'output_dim':2,'kraus':[[[[0,1],0],[0,1]]]});self.assertEqual(r['status'],'CPTP')
    def test_bell(self):self.assertEqual(ppt({'input_dim':2,'output_dim':2,'rho':[['1/2',0,0,'1/2'],[0,0,0,0],[0,0,0,0],['1/2',0,0,'1/2']]})['status'],'ENTANGLED_NPT')
    def test_ppt_only(self):self.assertEqual(ppt({'input_dim':2,'output_dim':2,'rho':[[1,0,0,0],[0,0,0,0],[0,0,0,0],[0,0,0,0]]})['status'],'PPT_ONLY')
    def test_helstrom(self):
        r=discriminate({'rho0':[[1,0],[0,0]],'rho1':[['1/2','1/2'],['1/2','1/2']],'prior0':'1/2'});self.assertEqual(s.simplify(r['success']-(2+s.sqrt(2))/4),0);E=r['effect_guess0'];self.assertEqual(simp(E*E),E);self.assertEqual(simp(E+r['effect_guess1']),s.eye(2))
    def test_equal_states(self):self.assertEqual(discriminate({'rho0':[[1,0],[0,0]],'rho1':[[1,0],[0,0]],'prior0':'1/4'})['success'],s.Rational(3,4))
    def test_invalid_density(self):
        with self.assertRaises(ValueError):density(s.diag(2,-1))
    def test_no_symbolic_eval(self):
        with self.assertRaises(ValueError):z('__import__("os")')
    def test_reject_exponent(self):
        with self.assertRaises(ValueError):z('1e999999999')
    def test_duplicate_key(self):
        with self.assertRaises(ValueError):json.loads('{"mode":"x","mode":"y"}',object_pairs_hook=unique)
if __name__=='__main__':unittest.main()
