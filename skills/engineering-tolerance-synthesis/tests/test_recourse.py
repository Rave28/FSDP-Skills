import itertools, random, unittest, sys, pathlib
from fractions import Fraction as F
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]/'scripts'))
from recourse import run, evaluate
from tolerance import run as fixed


def case(observed):
    return {'design_interval':[-1,1], 'nominal':[0], 'adjustment':[1],
            'sensitivity':[[1,1]], 'limits':[[-1,1]],
            'tiers':[[0,1],[0,1]], 'observed':observed}


def oracle(d):
    # Explicit nested universal quantifiers over observed and hidden vertices.
    O=d['observed']; H=[j for j in range(len(d['tiers'])) if j not in O]
    best=None; count=ties=0
    for r in itertools.product(*[sorted(set(map(F,t))) for t in d['tiers']]):
        ok=True
        for x in itertools.product(*[[-r[j],r[j]] for j in O]):
            l,u=map(F,d['design_interval'])
            for h in itertools.product(*[[-r[j],r[j]] for j in H]):
                e=dict(zip(O,x)); e.update(zip(H,h))
                for b,c,A,(L,U) in zip(d['nominal'],d['adjustment'],d['sensitivity'],d['limits']):
                    f=F(b)+sum(F(a)*e[j] for j,a in enumerate(A))
                    if c==0:
                        if not F(L)<=f<=F(U): ok=False
                    else:
                        p,q=sorted(((F(L)-f)/F(c),(F(U)-f)/F(c)))
                        l=max(l,p);u=min(u,q)
            if l>u:ok=False
        if ok:
            count+=1;score=sum(F(w)*v for w,v in zip(d.get('weights',[1]*len(r)),r))
            if best is None or score>best: best=score;ties=1
            elif score==best:ties+=1
    return best,count,ties


class RecourseTests(unittest.TestCase):
    def test_information_gain(self):
        a=case([]);b=case([0]);c=case([0,1])
        self.assertEqual([run(d)['objective'] for d in (a,b,c)],[1,2,2])
        out=run(b)
        self.assertEqual(evaluate(out,[F(1,3)])['adjustment'],F(-1,3))
    def test_hidden_error_cannot_be_used(self):
        d=case([]);d['tiers']=[[1],[1]]
        self.assertEqual(run(d)['status'],'NO_FEASIBLE_OFFERED_TIERS')
        self.assertEqual(run(d)['example_rejection']['kind'],'PAIR_GAP')
    def test_two_rows_conflict_despite_individual_feasibility(self):
        d=case([0]);d.update(nominal=[0,0],adjustment=[1,1],sensitivity=[[1,0],[-1,0]],limits=[[0,0],[0,0]],tiers=[[1],[0]])
        r=run(d);self.assertEqual(r['status'],'NO_FEASIBLE_OFFERED_TIERS')
        self.assertEqual(r['example_rejection']['gap'],2)
    def test_constant_row_obstruction(self):
        d=case([0]);d.update(adjustment=[0],limits=[[0,0]],tiers=[[1],[0]])
        r=run(d);self.assertEqual(r['example_rejection']['kind'],'CONSTANT_ROW');self.assertEqual(r['example_rejection']['gap'],1)
    def test_negative_c_and_fraction(self):
        d=case([0]);d.update(adjustment=[-2],limits=[[0,0]],tiers=[['1/2'],[0]])
        r=run(d);self.assertEqual(evaluate(r,['1/3'])['adjustment'],F(1,6))
    def test_outside_observation_and_failed_policy(self):
        with self.assertRaises(ValueError):evaluate(run(case([0])),[2])
        with self.assertRaises(ValueError):evaluate(run(case([0])),[])
        d=case([]);d['tiers']=[[1],[1]]
        with self.assertRaises(ValueError):evaluate(run(d),[])
    def test_bad_observation_indices(self):
        for x in ([0,0],[-1],[2],[True],['0']):
            with self.subTest(x=x),self.assertRaises(ValueError):run(case(x))
    def test_fixed_scope_agreement(self):
        d=case([]);old=dict(d);old.pop('observed');a=fixed(old);b=run(d)
        self.assertEqual(a['selected_halfwidths'],b['selected_halfwidths'])
        self.assertEqual(a['objective'],b['objective'])
        self.assertEqual(a['optimal_tier_combinations'],b['optimal_tier_combinations'])
        self.assertEqual(a['nominal_adjustment_interval'],evaluate(b,[])['interval'])
    def test_generated_corner_oracle(self):
        rng=random.Random(602)
        for _ in range(120):
            d={'design_interval':[-2,2], 'nominal':[rng.randint(-2,2) for _ in range(3)],
               'adjustment':[rng.randint(-2,2) for _ in range(3)],
               'sensitivity':[[rng.randint(-2,2) for _ in range(3)] for _ in range(3)],
               'limits':[[-2,2]]*3,'tiers':[[0,'1/2',1]]*3,
               'weights':[1,2,1],'observed':[i for i in range(3) if rng.randrange(2)]}
            ref=oracle(d);r=run(d)
            self.assertEqual((r.get('objective'),r['feasible_tier_combinations'],r.get('optimal_tier_combinations',0)),ref)
            if ref[0] is not None:
                t=r['selected_halfwidths']; O=d['observed']; H=[j for j in range(3) if j not in O]
                # Check the returned policy also at interior observations.
                for x in itertools.product(*[[-t[j],t[j]/3,t[j]] for j in O]):
                    s=evaluate(r,list(x))['adjustment']
                    self.assertTrue(-2<=s<=2)
                    for h in itertools.product(*[[-t[j],t[j]] for j in H]):
                        e=dict(zip(O,x));e.update(zip(H,h))
                        for b,c,A in zip(d['nominal'],d['adjustment'],d['sensitivity']):
                            y=b+c*s+sum(a*e[j] for j,a in enumerate(A));self.assertTrue(-2<=y<=2)
    def test_observation_order_and_monotonicity(self):
        self.assertEqual(run(case([1,0]))['observed'],[1,0])
        self.assertEqual(run(case([1,0]))['objective'],run(case([0,1]))['objective'])
    def test_rational_wire_output(self):
        from exact_io import serial
        r=serial(run(case([0])))
        self.assertEqual(evaluate(r,['1/2'])['adjustment'],F(-1,2))

if __name__=='__main__':unittest.main()
