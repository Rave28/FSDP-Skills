import itertools,json,unittest
from edar_wait_view import project,STATES,FIELDS

def fixture():
    b=dict(zip(FIELDS,('sample','verify-ci','CI-G7','a'*40,'repo:42/workflow:5/run:100/attempt:1','required-v1','next-review')))
    return dict(locale='en',gate=b['gate'],binding=b,state='AWAITING_EXTERNAL_RESULT',native_supported=True,plain_text=False,protected=False,independent_ready=False)
class WaitViewTests(unittest.TestCase):
    def test_language_binding_and_fallback(self):
        for lang in ['en','ar','fr','en-US','ar-DZ','fr_FR']:
            d=fixture();d['locale']=lang;r=project(d);self.assertEqual(r['mode'],'NATIVE_ELIGIBLE');self.assertEqual(r['request'],r['fallback']);self.assertEqual(json.loads(r['request'].split('EDAR.1 ',1)[1]),d['binding']);self.assertNotEqual(r['request'],r['status_request']);d['native_supported']=False;f=project(d);self.assertEqual(f['mode'],'TEXT_EQUIVALENT');self.assertEqual(f['request'],r['request'])
    def test_excluded_states_do_not_emit_card(self):
        for state in ['ACCEPTED','ALREADY_COMPLETED','FAILED','RECOVERY_REQUIRED','BINDING_CHANGED','AUTHORITY_HOLD']:
            d=fixture();d['state']=state;r=project(d);self.assertEqual(r['mode'],'ROUTE_CURRENT_STATE');self.assertNotIn('request',r)
    def test_missing_identity(self):
        d=fixture();d['binding']=None;r=project(d);self.assertEqual(r['binding'],{'gate':'CI-G7'});self.assertNotIn('run:100',r['request']);self.assertIsNone(r['status_request']);self.assertEqual(r['label'],'Provide result evidence')
    def test_no_unobserved_completion_claim(self):
        d=fixture();d['state']='VERIFICATION_REQUIRED';r=project(d);self.assertEqual(r['title'],'Verification pending');self.assertNotIn('I report',r['request'])
    def test_no_forced_interaction(self):
        d=fixture();d['independent_ready']=True;self.assertEqual(project(d)['mode'],'CONTINUE_INDEPENDENT');d['protected']=True;self.assertEqual(project(d)['mode'],'PROTECTED_FORMAT')
    def test_consumer_disposition_overrides_provider(self):
        for action,state in [("AUTHORITY_HOLD","AUTHORITY_HOLD"),("RECONCILE_PRIOR_EFFECT","RECOVERY_REQUIRED"),("ALREADY_COMPLETED","ALREADY_COMPLETED"),("RECONCILE_BINDING","BINDING_CHANGED")]:
            d=fixture();d["state"]="AWAITING_EXTERNAL_RESULT";d["consumer_action"]=action;r=project(d);self.assertEqual(r["state"],state);self.assertEqual(r["mode"],"ROUTE_CURRENT_STATE");self.assertNotIn("request",r)
        d=fixture();d["consumer_action"]="RESUME_ELIGIBLE"
        with self.assertRaises(ValueError):project(d)
    def test_invalid(self):
        for k,v in [('locale','xx'),('gate','other'),('native_supported',1),('state','FAKE_SUCCESS'),('binding',{})]:
            d=fixture();d[k]=v
            with self.assertRaises(ValueError):project(d)
    def test_finite_locale_mode_parity(self):
        count=0
        for state,native,plain,protected,independent,bound,locale in itertools.product(STATES,(False,True),(False,True),(False,True),(False,True),(False,True),('en','ar','fr')):
            d=fixture();d.update(state=state,native_supported=native,plain_text=plain,protected=protected,independent_ready=independent,locale=locale)
            if not bound:d['binding']=None
            r=project(d);expected='PROTECTED_FORMAT' if protected else 'CONTINUE_INDEPENDENT' if independent else 'ROUTE_CURRENT_STATE' if state not in STATES[:3] else 'NATIVE_ELIGIBLE' if native and not plain else 'TEXT_EQUIVALENT'
            self.assertEqual(r['mode'],expected)
            if expected in ('NATIVE_ELIGIBLE','TEXT_EQUIVALENT'):
                self.assertEqual(r['request'],r['fallback']);self.assertEqual(json.loads(r['request'].split('EDAR.1 ',1)[1]),d['binding'] or {'gate':d['gate']});self.assertEqual(r['effect'],'REQUEST_VERIFICATION_OR_EVIDENCE_ONLY')
            else:self.assertNotIn('request',r)
            count+=1
        self.assertEqual(count,864)
if __name__=='__main__':unittest.main()
