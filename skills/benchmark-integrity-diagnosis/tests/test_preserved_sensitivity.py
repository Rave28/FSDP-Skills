"""Independent finite endpoint enumeration for the unchanged sensitivity helper."""
import itertools
import sys
import unittest
from fractions import Fraction as F
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from paired_sensitivity import parse, curve

class PreservedSensitivity(unittest.TestCase):
    def test_exact_endpoint_extrema(self):
        d,k,lim=parse({'intervals':[['1/4','1/2'],['0','1/3'],['-1/4','1/4']],'k':2})
        n=len(d)
        for j,(deleted,replaced) in enumerate(curve(d,k,lim)):
            a=[];b=[]
            for remove in itertools.combinations(range(n),j):
                kept=[t for i,t in enumerate(d) if i not in remove]
                for v in itertools.product(*kept):
                    a.append(sum(v,F(0))/(n-j))
                    for z in itertools.product(lim,repeat=j):b.append((sum(v,F(0))+sum(z,F(0)))/n)
            self.assertEqual(deleted,(min(a),max(a)));self.assertEqual(replaced,(min(b),max(b)))
    def test_validation(self):
        for x in ({'intervals':[[1,0]],'k':0},{'intervals':[[0,1]],'k':1},{'intervals':[[0.0,1]],'k':0}):self.assertRaises(ValueError,parse,x)
