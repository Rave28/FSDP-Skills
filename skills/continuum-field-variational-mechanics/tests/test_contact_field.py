"""Contact-aware admissibility and exact complementary-gap checks."""
import unittest, sys, random, json, subprocess
from pathlib import Path
from fractions import Fraction as F
P=Path(__file__).resolve().parents[1];sys.path.insert(0,str(P/'scripts'))
from fields import field
try:
    from contact_field import solve
except ModuleNotFoundError:
    solve=None
D=lambda v:dict(kind='dirichlet',value=v)
N=lambda h,g:dict(kind='natural',h=h,g=g)

def case(r=3):
    return dict(lengths=[1,1],conductivity=[1,1],source=[0,0],contact_resistance=[r],left=D(1),right=D(0))

class ContactTests(unittest.TestCase):
    def go(self,d):
        self.assertIsNotNone(solve,'contact-aware certificate absent');return solve(d)
    def test_series_contact_jump(self):
        z=self.go(case());self.assertEqual(z['physical_nodes'],[0,1,2]);self.assertEqual(z['flux_nodes'],[F(1,5)]*3)
        self.assertEqual(z['exact_traces'],[[1,F(4,5)],[F(1,5),0]])
        self.assertEqual(z['contact_jumps'],[F(3,5)]);self.assertEqual(z['exact_functional'],F(1,10))
        self.assertEqual(z['primal_dual_gap'],0)
    def test_forced_continuity_is_not_exact_contact_solution(self):
        d=case();d['trial_traces']=[[1,'1/2'],['1/2',0]];z=self.go(d)
        self.assertEqual(z['primal_upper'],F(1,4));self.assertEqual(z['dual_lower'],F(1,10))
        self.assertEqual(z['gap_terms']['contact'],F(3,50));self.assertEqual(z['primal_dual_gap'],F(3,20))
    def test_nonoptimal_equilibrated_flux_bounds(self):
        d=case();d['equilibrated_q0']=0;z=self.go(d)
        self.assertEqual(z['dual_lower'],0);self.assertEqual(z['primal_upper'],F(1,10));self.assertEqual(z['energy_error_squared_bound'],F(1,5))
    def test_mixed_source_robin_signs_and_exact_gap(self):
        d=dict(lengths=[1,2],conductivity=[2,1],source=[3,-1],contact_resistance=['1/2'],left=D(0),right=N(2,1));z=self.go(d)
        self.assertEqual(z['flux_nodes'],[F(-29,14),F(13,14),F(-15,14)]);self.assertEqual(z['exact_traces'][-1][-1],F(-1,28))
        self.assertEqual(z['contact_jumps'],[F(13,28)]);self.assertEqual(z['primal_dual_gap'],F(25,48));self.assertEqual(z['gap_terms']['contact'],0);self.assertEqual(z['gap_terms']['boundary'],0)
    def test_zero_contact_preserves_continuous_solution(self):
        d=case(0);d['source']=[2,-3];z=self.go(d);a=field(dict(mode='field',**{k:v for k,v in d.items() if k!='contact_resistance'}))
        self.assertEqual(z['exact_traces'],[a['nodal_values'][i:i+2] for i in range(2)]);self.assertEqual(z['exact_functional'],a['exact_functional']);self.assertEqual(z['primal_dual_gap'],a['p1_energy_gap'])
    def test_neumann_compatibility_and_flux_admissibility(self):
        d=case();d['source']=[1,0];d.update(left=N(0,0),right=N(0,-1));z=self.go(d)
        self.assertIn('gauge',z['uniqueness']);self.assertEqual(z['flux_nodes'],[0,1,1]);self.assertEqual(z['dual_lower'],z['exact_functional'])
        d['equilibrated_q0']=1
        with self.assertRaises(ValueError):self.go(d)
        del d['equilibrated_q0'];d['right']=N(0,0);self.assertEqual(self.go(d)['status'],'INCOMPATIBLE_NEUMANN_DATA')
    def test_robin_residual_is_boundary_gap_not_trial_rejection(self):
        d=case();d['right']=N(1,0);d['trial_traces']=[[1,1],[1,1]];z=self.go(d)
        self.assertEqual(z['gap_terms']['boundary'],F(25,72));self.assertLessEqual(z['dual_lower'],z['exact_functional']);self.assertGreaterEqual(z['primal_upper'],z['exact_functional'])
    def test_independent_dirichlet_transfer_oracle(self):
        rng=random.Random(483)
        for _ in range(80):
            n=rng.randrange(1,6);L=[rng.randrange(1,5) for i in range(n)];K=[rng.randrange(1,6) for i in range(n)];G=[rng.randrange(-3,4) for i in range(n)];R=[rng.randrange(4) for i in range(n-1)]
            a,b=rng.randrange(-3,4),rng.randrange(-3,4)
            S=sum((sum(G[j]*L[j] for j in range(i))*L[i]+F(G[i]*L[i]**2,2))/K[i] for i in range(n))+sum(R[i]*sum(G[j]*L[j] for j in range(i+1)) for i in range(n-1))
            q0=(a-b-S)/(sum(F(l,k) for l,k in zip(L,K))+sum(R))
            z=self.go(dict(lengths=L,conductivity=K,source=G,contact_resistance=R,left=D(a),right=D(b),equilibrated_q0=str(q0+1)))
            self.assertEqual(z['flux_nodes'][0],q0);self.assertEqual(z['exact_traces'][-1][-1],b)
            self.assertEqual(z['contact_jumps'],[R[i]*z['flux_nodes'][i+1] for i in range(n-1)])
            self.assertEqual(z['primal_dual_gap'],sum(F(g*g*l**3,24*k) for g,l,k in zip(G,L,K))+sum(F(l,k)/2 for l,k in zip(L,K))+F(sum(R),2))
    def test_reject_invalid_contact_and_trial(self):
        for d in [dict(case(),contact_resistance=[-1]),dict(case(),contact_resistance=[]),dict(case(0),trial_traces=[[1,1],[0,0]]),dict(case(),trial_traces=[[2,1],[0,0]]),dict(case(),contact_resistance=[0.5]),dict(case(),contact_storage=1)]:
            with self.assertRaises(ValueError):self.go(d)
    def test_cli_example(self):
        p=subprocess.run([sys.executable,'-B',str(P/'scripts'/'contact_field.py'),str(P/'examples'/'contact.json')],capture_output=True,text=True)
        self.assertEqual(p.returncode,0,p.stderr);self.assertEqual(json.loads(p.stdout)['status'],'EXACT_CONTACT_FIELD_CERTIFICATE')
