import sys, unittest
from pathlib import Path
from fractions import Fraction as F
from math import comb
import sympy as sp
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from affine_error_moment import solve
from raw_moment_envelope import solve as exact_solve

def cie():return {'order':1,'readings':['1','1/2','5/16','7/32'],'correction_coefficients':['9/4','9/4','9/4','5/4'],'support':['1/8','7/8'],'h_interval':['-1/64','1/64']}
def val(s):return sp.sympify(s)
class AffineMomentTests(unittest.TestCase):
    def test_cie03_closed(self):
        r=solve(cie());self.assertEqual(r['status'],'COMPATIBLE_CLOSED');self.assertEqual(r['lower']['value'],'633/4096');self.assertEqual(r['upper']['value'],'343/2048');self.assertEqual(r['upper']['h'],'0')
    def test_exact_recovers_old_for_orders(self):
        for m in range(5):
            raw=[sum(F(j+1)*(F(i)**j) for j in range(m))+2*F(1,4)**i+3*F(2,3)**i for i in range(m+3)]
            p={'order':m,'readings':list(map(str,raw)),'support':['1/8','7/8'],'correction_coefficients':['0']*(m+3),'h_interval':['0','0']}
            r=solve(p);a=exact_solve({'order':m,'readings':p['readings'],'support':p['support'],'indices':[m+3],'boundary':'closed'})['bounds'][0]
            self.assertEqual(r['lower']['value'],a['lower']);self.assertEqual(r['upper']['value'],a['upper'])
    def test_irrational_feasible_endpoint(self):
        p={'order':0,'readings':['1','0','1/3'],'correction_coefficients':['0','1','0'],'support':['1/8','7/8'],'h_interval':['0','1']};r=solve(p)
        self.assertEqual(r['feasible_h'][0][0],'85/192');self.assertEqual(sp.simplify(val(r['feasible_h'][0][1])-sp.sqrt(3)/3),0)
    def test_atoms_at_both_boundary_points(self):
        for x in ['1/8','7/8']:
            a=F(x);p={'order':0,'readings':['1',x,str(a*a)],'correction_coefficients':['0']*3,'support':['1/8','7/8'],'h_interval':['-1','1']};r=solve(p);self.assertEqual(r['lower']['value'],str(a**3));self.assertEqual(r['upper']['value'],str(a**3))
    def test_nuisance_cancels_for_moments_but_raw_shifts(self):
        p=cie();p['correction_coefficients']=['1']*4;r=solve(p)
        old=exact_solve({'order':1,'readings':p['readings'],'support':p['support'],'indices':[4],'boundary':'closed'})['bounds'][0]
        self.assertEqual(F(r['lower']['value']),F(old['lower'])-F(1,64));self.assertEqual(F(r['upper']['value']),F(old['upper'])+F(1,64))
    def test_incompatible_record(self):
        p={'order':0,'readings':['1','1/2','0'],'correction_coefficients':['0']*3,'support':['1/8','7/8'],'h_interval':['0','1']};self.assertEqual(solve(p)['status'],'INCONSISTENT')
    def test_fail_closed_unsupported(self):
        for change in [{'support':['0','1']},{'boundary':'open'},{'h_interval':['1','0']},{'readings':['0','0','0','0']},{'order':True},{'correction_coefficients':[0.0]*4},{'correction_coefficients':['0']}]:
            p=cie();p.update(change)
            with self.assertRaises(ValueError):solve(p)
    def test_conditional_exact_bounds_inside_global(self):
        p=cie();r=solve(p)
        for i in range(-8,9):
            h=F(i,512);y=[str(F(x)+h*F(a)) for x,a in zip(p['readings'],p['correction_coefficients'])]
            b=exact_solve({'order':1,'readings':y,'support':p['support'],'indices':[4],'boundary':'closed'})['bounds'][0]
            self.assertLessEqual(F(r['lower']['value']),F(b['lower']));self.assertGreaterEqual(F(r['upper']['value']),F(b['upper']))
    def test_singleton_feasible_h(self):
        # s0=1,s1=1/2, s2=h and h fixed at variance-zero boundary via interval.
        p={'order':0,'readings':['1','1/2','0'],'correction_coefficients':['0','0','1'],'support':['1/8','7/8'],'h_interval':['0','1/4']};r=solve(p);self.assertEqual(r['feasible_h'],[['1/4','1/4']]);self.assertEqual(r['lower']['value'],'1/8');self.assertEqual(r['upper']['value'],'1/8')
if __name__=='__main__':unittest.main()
