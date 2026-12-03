import copy,itertools,json,os,subprocess,sys,tempfile,unittest
from pathlib import Path
from edar_resume import assess

def fixture():
    key=dict(project='sample',task='verify-ci',gate='CI-G7',target_revision='a'*40,attempt_key='repo:42/workflow:5/run:100/attempt:1',acceptance_id='required-v1',consumer_id='next-review')
    return dict(expected=key,current=copy.deepcopy(key),observation=dict(binding=copy.deepcopy(key),state='accepted',evidence_kind='EXTERNAL_OBSERVED',evidence_ref='fixture:provider-review',fresh=True),authority='valid',effect='not_started',prior_reconciliation=False,independent_ready=['docs'])

class ResumeTests(unittest.TestCase):
    def test_named_transitions(self):
        cases=[('admitted',{},'ACCEPTED','RESUME_ELIGIBLE'),('pending',{'state':'pending'},'AWAITING_EXTERNAL_RESULT','WAIT_FOR_SIGNAL'),('failure',{'state':'failed'},'FAILED','DIAGNOSE_FAILURE'),('cancelled',{'state':'recovery'},'RECOVERY_REQUIRED','RECONCILE_PRODUCER'),('unknown',{'state':'unknown'},'VERIFICATION_REQUIRED','VERIFY_RESULT'),('reported',{'state':'reported_complete','evidence_kind':'SOURCE_REPORTED'},'VERIFICATION_REQUIRED','VERIFY_RESULT'),('reported_green',{'evidence_kind':'SOURCE_REPORTED'},'VERIFICATION_REQUIRED','VERIFY_RESULT'),('no_evidence',{'evidence_ref':''},'VERIFICATION_REQUIRED','VERIFY_RESULT'),('stale',{'fresh':False},'VERIFICATION_REQUIRED','VERIFY_RESULT'),('inaccessible',{'state':'unavailable','evidence_kind':'UNVERIFIED'},'SOURCE_UNAVAILABLE','REQUEST_EVIDENCE')]
        for name,changes,dep,action in cases:
            with self.subTest(name=name):
                d=fixture();d['observation'].update(changes);r=assess(d);self.assertEqual((r['dependency'],r['consumer_action']),(dep,action));self.assertEqual(r['independent_ready'],['docs'])
    def test_every_binding_field_matters(self):
        for field in fixture()['expected']:
            with self.subTest(field=field):
                d=fixture();d['current'][field]+='-changed';r=assess(d);self.assertEqual(r['dependency'],'BINDING_CHANGED');self.assertEqual(r['consumer_action'],'RECONCILE_BINDING')
                d=fixture();d['observation']['binding'][field]+='-changed';self.assertEqual(assess(d)['consumer_action'],'RECONCILE_BINDING')
    def test_missing_binding_and_observation(self):
        d=fixture();d['current']=None;self.assertEqual(assess(d)['consumer_action'],'RECONCILE_BINDING');d=fixture();d['observation']=None;self.assertEqual(assess(d)['consumer_action'],'VERIFY_RESULT')
    def test_prior_effect_survives_staleness_and_revocation(self):
        d=fixture();d['current']['target_revision']='b'*40;d['authority']='revoked';d['effect']='unknown';r=assess(d);self.assertEqual(r['dependency'],'BINDING_CHANGED');self.assertEqual(r['consumer_action'],'RECONCILE_PRIOR_EFFECT');self.assertTrue(r['prior_reconciliation_required']);self.assertEqual(r['independent_ready'],['docs'])
    def test_duplicate_does_not_replay(self):
        d=fixture();d['effect']='verified_done';self.assertEqual(assess(d)['consumer_action'],'ALREADY_COMPLETED');d['effect']='in_progress';self.assertEqual(assess(d)['consumer_action'],'CHECK_EXISTING_EFFECT')
    def test_revoked_and_unknown_authority(self):
        for a in ['revoked','unknown']:
            d=fixture();d['authority']=a;self.assertEqual(assess(d)['consumer_action'],'AUTHORITY_HOLD');self.assertEqual(assess(d)['dependency'],'ACCEPTED')
    def test_unrelated_change_is_not_in_binding(self):
        d=fixture();d['unrelated_notes']='changed';self.assertEqual(assess(d)['consumer_action'],'RESUME_ELIGIBLE')
    def test_invalid(self):
        changes=[('authority','approved-by-click'),('prior_reconciliation',1),('effect','assumed_done'),('independent_ready',['verify-ci']),('independent_ready',['docs','docs']),('expected',{}),('current',{}),('observation',{'state':'accepted'})]
        for field,value in changes:
            with self.subTest(field=field,value=value):
                d=fixture();d[field]=value;self.assertEqual(assess(d)['dependency'],'INVALID_INPUT')
    def test_finite_admission_invariant(self):
        # Independent oracle: admission iff every necessary predicate holds, including no unresolved prior effect.
        count=0
        for binding_ok,obs_ok,fresh,kind,state,auth,effect,prior in itertools.product((False,True),(False,True),(False,True),('EXTERNAL_OBSERVED','LOCAL_CHECKED','SOURCE_REPORTED','UNVERIFIED'),('pending','accepted','failed','recovery','reported_complete','unavailable','unknown'),('valid','revoked','unknown'),('not_started','in_progress','unknown','verified_done'),(False,True)):
            d=fixture();d['authority']=auth;d['effect']=effect;d['prior_reconciliation']=prior;d['observation'].update(state=state,evidence_kind=kind,fresh=fresh)
            if not binding_ok:d['current']['target_revision']='b'*40
            if not obs_ok:d['observation']['binding']['attempt_key']='different'
            r=assess(d);expected=(binding_ok and obs_ok and fresh and kind in ('EXTERNAL_OBSERVED','LOCAL_CHECKED') and state=='accepted' and auth=='valid' and effect=='not_started' and not prior)
            self.assertEqual(r['consumer_action']=='RESUME_ELIGIBLE',expected);self.assertEqual(r['prior_reconciliation_required'],prior or effect=='unknown');self.assertEqual(r['independent_ready'],['docs']);count+=1
        self.assertEqual(count,5376)
    def test_local_interruption_and_resume(self):
        with tempfile.TemporaryDirectory() as t:
            path=Path(t)/'wait.json';d=fixture();d['observation']['state']='pending'
            # A separate process writes/fsyncs the capsule and exits abruptly, then a fresh process reads it.
            writer="import os,sys; f=open(sys.argv[1],'wb'); f.write(sys.argv[2].encode()); f.flush(); os.fsync(f.fileno()); os._exit(17)"
            cp=subprocess.run([sys.executable,'-B','-c',writer,str(path),json.dumps(d)],capture_output=True);self.assertEqual(cp.returncode,17)
            cli=Path(__file__).with_name('edar_resume.py')
            def read():return json.loads(subprocess.check_output([sys.executable,'-B',str(cli),str(path)]))
            self.assertEqual(read()['consumer_action'],'WAIT_FOR_SIGNAL')
            d=json.loads(path.read_text());d['observation']['state']='accepted';d['effect']='unknown';path.write_text(json.dumps(d));self.assertEqual(read()['consumer_action'],'RECONCILE_PRIOR_EFFECT')
            d['effect']='verified_done';path.write_text(json.dumps(d));self.assertEqual(read()['consumer_action'],'ALREADY_COMPLETED');self.assertEqual(read()['consumer_action'],'ALREADY_COMPLETED')
            d['effect']='not_started';path.write_text(json.dumps(d));self.assertEqual(read()['consumer_action'],'RESUME_ELIGIBLE')
if __name__=='__main__':unittest.main()
