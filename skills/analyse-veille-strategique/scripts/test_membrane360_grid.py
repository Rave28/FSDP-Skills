import unittest, random, itertools
from membrane360 import I, joint_salt_range

class JointGrid(unittest.TestCase):
    def test_integer_box_against_enumeration(self):
        rng=random.Random(302)
        for _ in range(600):
            bounds={k:sorted([rng.randrange(1,8),rng.randrange(1,8)]) for k in ('qf','qp','qc','cf','cp','cc')}
            box={k:I(v) for k,v in bounds.items()}
            ranges=[range(a,b+1) for a,b in bounds.values()]
            values=[f*cf-p*cp-c*cc for f,p,c,cf,cp,cc in itertools.product(*ranges) if f==p+c]
            result=joint_salt_range(box)
            if not values: self.assertIsNone(result)
            else: self.assertEqual((result.lo,result.hi),(min(values),max(values)))
    def test_fractional_degenerate_polygon(self):
        x={k:I(v) for k,v in dict(qf='3/2',qp=['1/2','1'],qc=['1/2','1'],cf=2,cp=1,cc=3).items()}
        a=joint_salt_range(x); self.assertEqual(a.exact(),['-1/2','1/2'])
