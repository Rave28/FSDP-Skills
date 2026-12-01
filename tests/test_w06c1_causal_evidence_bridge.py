"""Fresh public synthetic cases; no protected method comparison or actual experiments."""
import copy,itertools,json,sys,unittest
from pathlib import Path
from fractions import Fraction as F
ROOT=Path(__file__).resolve().parents[1]
for n in ['causal-effect-identification','causal-structure-discovery','statistical-design-and-randomization','scientific-evidence-synthesis']:
    sys.path.insert(0,str(ROOT/'skills'/n/'scripts'))
from finite_binary import support
from binary_schedules import solve as infer,digest
from finite_regions import project,from_design_result
from target_design import solve as graph_design
from conditional_reopening import evaluate as reopen,digest as graph_digest
from causal_bounds import solve as causal_solve
from synthesize_evidence import solve as affine_solve
from mixed_evidence import solve as mixture_solve,verify_witness

def load(n,p):return json.loads((ROOT/'skills'/n/p).read_text())
def design(n,groups,alpha,weights=None):
    u=[f'u{i}' for i in range(n)];a=[list(x) for x in itertools.product((0,1),repeat=n) if sum(x)==n//2];weights=weights or [1]*len(a)
    return {'scope':{'population_id':'synthetic-P','intervention_id':'T','comparator_id':'C','outcome_id':'binary-Y','horizon_id':'H'},'units':u,'strata':[{'id':f'g{i}','units':[u[j] for j in g]} for i,g in enumerate(groups)],'assignments':[{'assignment':z,'probability':str(F(w,sum(weights)))} for z,w in zip(a,weights)],'alpha':alpha,'statistic':'MAX_STRATUM_HT_DEVIATION'}
def infer_observed(d,z,y):return infer(d,{'design_sha256':digest(d),'assignment':z,'outcomes':y},digest(d))
class Composition(unittest.TestCase):
    def test_missingness_changes_conclusion_not_estimand(self):
        d=design(8,[list(range(8))],'1/20');z=[0]*4+[1]*4;y=z.copy();r=infer_observed(d,z,y)
        self.assertEqual(support(z,y,[list(range(8))])['population_total_range'],[0,8]);self.assertEqual(r['ate_values'],['1/4','3/8','1/2','5/8','3/4','7/8','1'])
        y[0]=None;p=infer_observed(d,z,y);self.assertEqual(support(z,y,[list(range(8))])['population_total_range'],[-1,8]);self.assertIn('0',p['ate_values']);self.assertNotIn('0',r['ate_values'])
    def test_weighted_assignment_changes_evidence_not_support(self):
        z=[0,0,1,1];y=[0]*4;d=design(4,[list(range(4))],'1/5',[1,1,1,1,1,15]);u=design(4,[list(range(4))],'1/5');r=infer_observed(d,z,y);s=infer_observed(u,z,y)
        self.assertEqual([x['totals'] for x in r['rows']],[x['totals'] for x in s['rows']]);self.assertEqual(r['ate_values'],['0']);self.assertEqual(s['ate_values'],['-1/2','-1/4','0','1/4','1/2'])
    def test_joint_projection_of_actual_producer(self):
        d=design(6,[[0,1,2],[3,4,5]],'1/5');z=[0,0,0,1,1,1];y=[0,0,0,0,0,1];r=infer_observed(d,z,y);rg=from_design_result(r,digest(r),'experiment','actual synthetic helper output')
        self.assertIn([3,-1],rg['total_vectors']);self.assertNotIn([3,0],rg['total_vectors']);self.assertNotIn([3,1],rg['total_vectors']);self.assertIn(0,{x[1] for x in rg['total_vectors']})
        # Hypothetical exact complementary observation of the first total, under the same stable target.
        hard={'source_id':'extra','source_sha256':'c'*64,'basis':'hypothetical independently justified exact first-stratum total','scope':d['scope'],'strata':[d['strata'][0]],'total_vectors':[[3]],'kind':'HARD_CONDITIONAL','risk':'0'}
        m={'scope':d['scope'],'strata':d['strata'],'target_coefficients':['1/6']*2,'regions':[rg,hard]};q=project(m)
        self.assertEqual(q['compatible_total_vectors'],[[3,-1]]);self.assertEqual(q['target_values'],['1/3']);self.assertEqual(q['coverage_lower'],'4/5')
        # Adversarial re-signed lossy Cartesian marginal product is not the producer projection.
        changed=copy.deepcopy(r);changed['accepted_total_vectors'].append([3,1]);
        with self.assertRaises(ValueError):from_design_result(changed,digest(changed),'experiment','altered synthetic result')
        stale=copy.deepcopy(hard);stale['strata']=[{'id':'g0','units':['u0','u1','u3']}];m['regions']=[rg,stale]
        with self.assertRaises(ValueError):project(m)
    def test_causal_effect_does_not_imply_direct_edge(self):
        d=design(8,[list(range(8))],'1/20');z=[0]*4+[1]*4;r=infer_observed(d,z,z);self.assertNotIn('0',r['ate_values'])
        # Two deterministic SCMs on binary T,M,Y, T randomized: direct vs mediated. All observed T,M,Y equal.
        worlds=[lambda t,m:t,lambda t,m:m]
        self.assertEqual([[(t,t,f(t,t)) for t in (0,1)] for f in worlds], [[(0,0,0),(1,1,1)]]*2)
        self.assertEqual([f(1,0)-f(0,0) for f in worlds],[1,0])
        # Actual graph owner returns effect review, never edge identification.
        p={'discovery_id':'D','confirmation_id':'C','alpha':'1/20','candidates':[{'id':'T-Y','prior':'DELETED','design':'BLOCKED_RANDOMIZED','timing':'PRE_TREATMENT','blocks':['b']}]}
        observed={'confirmation_id':'C','tables':{'T-Y':{'b':[4,0,0,4]}}};q=reopen(p,observed,graph_digest(p))['results']['T-Y'];self.assertEqual(q['status'],'REOPEN_CAUSAL_EFFECT_REVIEW');self.assertEqual(q['edge_status'],'NOT_IDENTIFIED')
    def test_preserved_causal_examples(self):
        for f,exp in [('iv.json',['-1/5','2/5']),('bridge.json',['7/40','13/40']),('observational.json',['0','1'])]:
            q=causal_solve(load('causal-effect-identification','references/examples/'+f));self.assertEqual(q['status'],'EXACT_MODEL_BOUNDS');self.assertEqual(q.get('ate',q.get('bounds',{}).get('ate'))['interval'],exp)
    def test_preserved_graph_oracle_examples(self):
        for f,s in [('chain.json','EXACT_MINIMUM_NONADAPTIVE_PLAN'),('two-neighbors.json','EXACT_MINIMUM_NONADAPTIVE_PLAN'),('uncuttable.json','IMPOSSIBLE_WITH_OFFERED_ACTIONS')]:
            self.assertEqual(graph_design(load('causal-structure-discovery','references/examples/'+f))['status'],s)
    def test_preserved_affine_and_mixed_examples(self):
        n='scientific-evidence-synthesis'
        for f in ['shared_bias_mixture.json','separate_bias_mixture.json']:
            q=affine_solve(load(n,'references/examples/'+f));self.assertEqual(q['targets']['T']['interval'],['-1/10','3/10'])
        self.assertEqual(affine_solve(load(n,'references/examples/indirect_conflict.json'))['status'],'INCONSISTENT_MODEL')
        self.assertEqual(affine_solve(load(n,'references/examples/interior_worst_reading.json'))['targets']['T']['candidates']['q']['worst_remaining_width'],'1')
        for f,expected in [('mixed_sign_gap.json',[['-2','-5/4'],['5/4','2']]),('mixed_order_hypothesis.json',[['5/4','2']]),('mixed_tie.json',[['0','0']])]:
            m=load(n,'references/examples/'+f);q=mixture_solve(m)['targets']['gap'];self.assertEqual(q['interval_union'],expected);verify_witness(m,q['lower_witness']);verify_witness(m,q['upper_witness'])
if __name__=='__main__':unittest.main()
