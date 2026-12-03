import copy,itertools,json,sys,unittest
from fractions import Fraction
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from clock_bounds import analyze
EX=json.loads((Path(__file__).resolve().parents[1]/'examples/shared-clock.json').read_text())
class SharedClock(unittest.TestCase):
 def test_common_offset_cancels_but_processing_late(self):
  r=analyze(EX);self.assertEqual(r['stages']['publication']['range'],['-2','-2']);self.assertEqual(r['stages']['receipt']['timing'],'ON_TIME');self.assertEqual(r['verdict'],'INELIGIBLE_LATE')
 def test_independent_offset_not_common(self):
  m=copy.deepcopy(EX);m['parameters']['other']=['-2','2'];m['times']['decision']['coefficients']={'other':-1};m['required_stage']='publication';r=analyze(m);self.assertEqual(r['stages']['publication']['range'],['-6','2']);self.assertEqual(r['verdict'],'HOLD_TIMING_AMBIGUITY')
 def test_inclusive_cutoff_and_semantic_gate(self):
  m=copy.deepcopy(EX);m['times']['decision']['constant']=13;self.assertEqual(analyze(m)['verdict'],'ELIGIBLE_WITH_SOURCE');m['semantic_match']=False;self.assertEqual(analyze(m)['verdict'],'HOLD_SEMANTIC_MISMATCH')
 def test_missing_ready_and_content(self):
  m=copy.deepcopy(EX);del m['times']['ready'];self.assertEqual(analyze(m)['verdict'],'HOLD_REQUIRED_STAGE');m['required_stage']='publication';m['content_bound']=None;self.assertEqual(analyze(m)['verdict'],'HOLD_PUBLICATION_EVIDENCE')
 def test_noncausal_box_fails_closed(self):
  m=copy.deepcopy(EX);m['times']['receipt']['constant']=8;self.assertEqual(analyze(m)['verdict'],'REVIEW_CLOCK_MODEL')
 def test_extrema_witness_against_corner_oracle(self):
  for a,b in itertools.product(range(-2,3),repeat=2):
   m={'parameters':{'u':['-1/2','2'],'v':['0','3']},'times':{'publication':{'constant':'1/3','coefficients':{'u':a,'v':b}},'decision':{'constant':1,'coefficients':{'u':1,'v':-1}}},'required_stage':'publication','content_bound':True,'semantic_match':True,'policy_admitted':True}
   r=analyze(m)['stages']['publication'];d=lambda u,v:Fraction(-2,3)+(a-1)*u+(b+1)*v;vals=[d(u,v) for u,v in itertools.product([Fraction(-1,2),Fraction(2)],[Fraction(0),Fraction(3)])];self.assertEqual(list(map(Fraction,r['range'])),[min(vals),max(vals)]);self.assertEqual(d(**{k:Fraction(v) for k,v in r['min_witness'].items()}),min(vals));self.assertEqual(d(**{k:Fraction(v) for k,v in r['max_witness'].items()}),max(vals))
 def test_bad_interval_rejected(self):
  m=copy.deepcopy(EX);m['parameters']['offset']=[2,-2];self.assertRaises(ValueError,analyze,m)
