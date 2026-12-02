import unittest,sys,json,subprocess,builtins
from unittest.mock import patch
from fractions import Fraction as F
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from goal_certificate import Model,prepare,verify,query,prepare_fast

class FastTests(unittest.TestCase):
    def test_fast_matches(self):
        m=Model([1,2,3],[(0,1,4),(1,2,8)]);c=[1,-4,5];z=[10,-20,30]
        v,method=prepare_fast(m,c,z,64,8)
        self.assertEqual(v.certificate,prepare(m,c,z,64,8))
        try:
            import numpy, scipy.sparse
        except ImportError:
            self.assertEqual(method,'PYTHON_INTEGER_FALLBACK')
        else:
            self.assertEqual(method,'VECTORIZED_INT64')
        self.assertEqual(verify(m,c,v.certificate),v)
    def test_overflow_fallback(self):
        m=Model([10**20],[]);v,method=prepare_fast(m,[10**40],[10**30],10**10,4)
        self.assertEqual(method,'PYTHON_INTEGER_FALLBACK');self.assertEqual(query(v,{0:1}),(F(10**20),F(10**20)))
    def test_residual_overflow(self):
        m=Model([1,1],[(0,1,1)]);v,method=prepare_fast(m,[1,0],[2**62,-2**62],1,1)
        self.assertEqual(method,'PYTHON_INTEGER_FALLBACK');self.assertEqual(v.certificate,prepare(m,[1,0],[2**62,-2**62],1,1))
    def test_barrier_overflow(self):
        m=Model([1,1],[(0,1,10**12)]);v,method=prepare_fast(m,[10**12,0],[0,0],1,2)
        self.assertEqual(method,'PYTHON_INTEGER_FALLBACK');self.assertEqual(v.certificate,prepare(m,[10**12,0],[0,0],1,2))
    def test_min_int(self):
        m=Model([1],[]);v,method=prepare_fast(m,[-2**63],[0],1,1)
        self.assertEqual(method,'PYTHON_INTEGER_FALLBACK');self.assertEqual(v.certificate,prepare(m,[-2**63],[0],1,1))
    def test_invalid_input(self):
        with self.assertRaises(ValueError):prepare_fast(Model([1],[]),[True],[0],1,1)
    def test_missing_dependency(self):
        m=Model([1,1],[(0,1,1)]);c=[1,0];z=[7,3];orig=builtins.__import__
        def controlled_import(name,*args,**kwargs):
            if name=='numpy':raise ImportError('simulated optional dependency absence')
            return orig(name,*args,**kwargs)
        with patch('builtins.__import__',side_effect=controlled_import):
            v,method=prepare_fast(m,c,z,10,3)
        self.assertEqual(method,'PYTHON_INTEGER_FALLBACK');self.assertEqual(v.certificate,prepare(m,c,z,10,3))
    def test_cancelled_bad_index(self):
        p=Path(__file__).resolve().parents[1]/'scripts'/'goal_certificate.py'
        bad={'d':[1],'edges':[],'c':[1],'z_numerator':[1],'scale':1,'b':[[7,1]],'subtract':[[7,1]],'tolerance':'0'}
        r=subprocess.run([sys.executable,'-B',str(p)],input=json.dumps(bad),text=True,capture_output=True)
        self.assertEqual(r.returncode,2)
if __name__=='__main__':unittest.main()
