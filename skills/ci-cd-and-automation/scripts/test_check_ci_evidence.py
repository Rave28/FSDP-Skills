import copy,itertools,unittest
from check_ci_evidence import assess,IDENTITY

def fixture():
    e=dict(repository_id=42,workflow_id=5,run_id=100,run_attempt=1,event='pull_request',ref='refs/pull/7/merge',head_sha='a'*40,tested_sha='b'*40,target_sha='a'*40,workflow_revision='c'*40,acceptance_id='required-v1',required_jobs={'test/linux':['pytest'],'test/windows':['pytest']},required_artifacts={'report':{'attestation_required':True,'expected_sha256':'d'*64}})
    def job(k):return dict(key=k,run_id=100,run_attempt=1,tested_sha='b'*40,status='completed',conclusion='success',executed=True,steps={'pytest':dict(status='completed',conclusion='success',executed=True,outcome='success')})
    o=dict(evidence_kind='EXTERNAL_OBSERVED',evidence_ref='fixture:provider-review',fresh=True,current_target_sha=e['target_sha'],latest_attempt=1,run={**{k:e[k] for k in IDENTITY},'status':'completed','conclusion':'success'},jobs_complete=True,jobs=[job(k) for k in e['required_jobs']],artifacts=[dict(key='report',run_id=100,run_attempt=1,tested_sha='b'*40,sha256='d'*64,bytes_match=True,origin_match=True,attestation_verified=True)])
    return dict(expected=e,observed=o)

class CITests(unittest.TestCase):
    def assert_status(self,d,status):
        r=assess(d);self.assertEqual(r['status'],status,r);self.assertIs(r['verified_ci_success'],False)
    def test_success_with_distinct_pr_and_checkout_sha(self): self.assert_status(fixture(),'CONTRACT_MATCH')
    def test_pending_statuses(self):
        for s in ('queued','in_progress','requested','waiting','pending'):
            d=fixture();d['observed']['run'].update(status=s,conclusion=None);self.assert_status(d,'AWAITING_EXTERNAL_RESULT')
    def test_failed_and_recovery(self):
        for c,expected in [('failure','FAILED'),('cancelled','RECOVERY_REQUIRED'),('timed_out','RECOVERY_REQUIRED'),('action_required','RECOVERY_REQUIRED'),('stale','RECOVERY_REQUIRED'),('skipped','REQUIRED_CHECK_NOT_PASSED'),('neutral','REQUIRED_CHECK_NOT_PASSED'),(None,'EVIDENCE_INCOMPLETE')]:
            d=fixture();d['observed']['run']['conclusion']=c;self.assert_status(d,expected)
    def test_reported_not_verified(self):
        for k,v in [('evidence_kind','SOURCE_REPORTED'),('fresh',False),('evidence_ref','')]:
            d=fixture();d['observed'][k]=v;self.assert_status(d,'VERIFICATION_REQUIRED')
        d=fixture();d['observed']=None;self.assert_status(d,'SOURCE_UNAVAILABLE')
    def test_binding_changes(self):
        for k in IDENTITY:
            d=fixture();v=d['observed']['run'][k];d['observed']['run'][k]=v+1 if isinstance(v,int) else 'f'*40 if k in ('head_sha','workflow_revision') else v+'-other';self.assert_status(d,'BINDING_CHANGED')
        for k,v in [('current_target_sha','f'*40),('latest_attempt',2)]:
            d=fixture();d['observed'][k]=v;self.assert_status(d,'BINDING_CHANGED')
    def test_same_attempt_and_sha(self):
        for key,val in [('run_id',101),('run_attempt',2),('tested_sha','f'*40)]:
            for field in ('jobs','artifacts'):
                d=fixture();d['observed'][field][0][key]=val;self.assert_status(d,'BINDING_CHANGED')
    def test_partial_rerun_carryover_not_implicitly_admitted(self):
        d=fixture();d['expected']['run_attempt']=2;d['observed']['latest_attempt']=2;d['observed']['run']['run_attempt']=2;d['observed']['jobs'][0]['run_attempt']=2;self.assert_status(d,'BINDING_CHANGED')
        d['observed']['jobs'].pop();self.assert_status(d,'EVIDENCE_INCOMPLETE')
        d=fixture();d['expected']['run_attempt']=2;d['observed']['latest_attempt']=2;d['observed']['run']['run_attempt']=2
        for j in d['observed']['jobs']+d['observed']['artifacts']: j['run_attempt']=2
        self.assert_status(d,'CONTRACT_MATCH')
    def test_required_execution_and_masked_failure(self):
        for k,v in [('conclusion','skipped'),('conclusion','failure'),('executed',False)]:
            d=fixture();d['observed']['jobs'][0][k]=v;self.assert_status(d,'REQUIRED_CHECK_NOT_PASSED')
        for k,v in [('outcome','failure'),('conclusion','skipped'),('executed',False)]:
            d=fixture();d['observed']['jobs'][0]['steps']['pytest'][k]=v;self.assert_status(d,'REQUIRED_CHECK_NOT_PASSED')
        d=fixture();del d['observed']['jobs'][0]['steps']['pytest']['outcome'];self.assert_status(d,'EVIDENCE_INCOMPLETE')
    def test_coverage_and_missing_evidence(self):
        for k,v in [('jobs_complete',False),('jobs',[]),('artifacts',[]),('current_target_sha',None),('latest_attempt',None)]:
            d=fixture();d['observed'][k]=v;self.assert_status(d,'EVIDENCE_INCOMPLETE')
        for k in ('jobs','artifacts'):
            d=fixture();d['observed'][k].append(copy.deepcopy(d['observed'][k][0]));self.assert_status(d,'EVIDENCE_INCOMPLETE')
    def test_artifact_requirements(self):
        for k,v in [('bytes_match',False),('origin_match',False),('attestation_verified',False)]:
            d=fixture();d['observed']['artifacts'][0][k]=v;self.assert_status(d,'EVIDENCE_INCOMPLETE')
        d=fixture();d['observed']['artifacts'][0]['sha256']='f'*64;self.assert_status(d,'REQUIRED_CHECK_NOT_PASSED')
        d=fixture();d['expected']['required_artifacts']['report']['attestation_required']=False;d['observed']['artifacts'][0]['attestation_verified']=False;self.assert_status(d,'CONTRACT_MATCH')
        d=fixture();d['expected']['required_artifacts']={};d['observed']['artifacts']=[];self.assert_status(d,'CONTRACT_MATCH')
    def test_invalid(self):
        for k,v in [('required_jobs',{}),('required_jobs',{'test':['a','a']}),('run_id',True),('target_sha','short'),('acceptance_id',''),('required_artifacts',{'report':{'attestation_required':1}})]:
            d=fixture();d['expected'][k]=v;self.assert_status(d,'INVALID_INPUT')
    def test_finite_admission_invariant(self):
        count=0
        # Independent conjunctive oracle for a restricted, jointly valid declaration family.
        for source,fresh,rev,attempt,terminal,run_success,job_ok,step_ok,artifact_ok,coverage in itertools.product((False,True),repeat=10):
            d=fixture();o=d['observed'];o['evidence_kind']='EXTERNAL_OBSERVED' if source else 'SOURCE_REPORTED';o['fresh']=fresh;o['current_target_sha']=d['expected']['target_sha'] if rev else 'f'*40;o['latest_attempt']=1 if attempt else 2
            o['run']['status']='completed' if terminal else 'in_progress';o['run']['conclusion']=('success' if run_success else 'failure') if terminal else None;o['jobs'][0]['executed']=job_ok;o['jobs'][0]['steps']['pytest']['outcome']='success' if step_ok else 'failure';o['artifacts'][0]['origin_match']=artifact_ok;o['jobs_complete']=coverage
            r=assess(d);expected=all((source,fresh,rev,attempt,terminal,run_success,job_ok,step_ok,artifact_ok,coverage));self.assertEqual(r['status']=='CONTRACT_MATCH',expected);self.assertFalse(r['verified_ci_success']);count+=1
        self.assertEqual(count,1024)
if __name__=='__main__':unittest.main()
