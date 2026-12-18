"""Claim identity, source snapshot and real-gate boundary tests."""
import copy
import hashlib
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from dynamic_policy import solve
from test_dynamic_policy import maintenance_model
from claim_witness import model_digest, verify_policy_claim, PinnedResourceLoader, qualify_gate

class ClaimTests(unittest.TestCase):
    def contract(self,m,kind='optimum',policy_class='adaptive'):
        return {'model_sha256':model_digest(m),'target':'minimize_total_admissible_cost','unit':'declared_cost_units','kind':kind,'policy_class':policy_class}
    def claim(self,m,kind='optimum',policy_class='adaptive'):
        c=self.contract(m,kind,policy_class);r=solve(m)
        return {'contract':c,'value':r['cost'],'policy':r['policy'],'witness_order':None}
    def test_bound_and_optimum_with_same_instance(self):
        m=maintenance_model();c=self.claim(m)
        self.assertEqual(verify_policy_claim(m,c,self.contract(m))['status'],'SUPPORTED_DECLARED_MODEL')
        c=self.claim(m,'upper_bound');c['value']=4
        self.assertEqual(verify_policy_claim(m,c,self.contract(m,'upper_bound'))['status'],'SUPPORTED_DECLARED_MODEL')
    def test_wrong_claim_not_rescued_by_correct_number(self):
        m=maintenance_model();c=self.claim(m);e=self.contract(m);e['target']='another decision'
        self.assertEqual(verify_policy_claim(m,c,e)['status'],'REJECTED')
        e=self.contract(m);e['unit']='minutes'
        self.assertEqual(verify_policy_claim(m,c,e)['status'],'REJECTED')
    def test_changed_model_invalidates_exact_receipt(self):
        m=maintenance_model();c=self.claim(m);e=self.contract(m);m['capacity']=1
        self.assertEqual(verify_policy_claim(m,c,e)['status'],'REJECTED')
    def test_nonoptimal_feasible_witness_not_optimality(self):
        m=maintenance_model();c=self.claim(m);c['value']=9;c['policy']={'terminal':'defer'}
        r=verify_policy_claim(m,c,self.contract(m));self.assertEqual(r['status'],'REJECTED')
        c['contract']=self.contract(m,'upper_bound')
        self.assertEqual(verify_policy_claim(m,c,c['contract'])['status'],'SUPPORTED_DECLARED_MODEL')
    def test_policy_class_is_material(self):
        m=maintenance_model();c=self.claim(m);c['contract']=self.contract(m,policy_class='direct');c['witness_order']=[]
        self.assertEqual(verify_policy_claim(m,c,c['contract'])['status'],'REJECTED')
    def test_budget_unknown_not_proof(self):
        m=maintenance_model();c=self.claim(m)
        self.assertEqual(verify_policy_claim(m,c,c['contract'],max_nodes=1)['status'],'UNRESOLVED_LIMIT')
    def test_pinned_load_once_and_changed_revision(self):
        with TemporaryDirectory() as d:
            p=Path(d)/'source.txt';p.write_bytes(b'first');h=hashlib.sha256(b'first').hexdigest()
            loader=PinnedResourceLoader(d)
            self.assertEqual(loader.read_once('source.txt',h),b'first')
            p.write_bytes(b'second')
            self.assertEqual(loader.read_once('source.txt',h),b'first') # pinned capture, not live source
            self.assertEqual(loader.captures,1)
            h2=hashlib.sha256(b'second').hexdigest()
            with self.assertRaises(ValueError):loader.read_once('source.txt',h2)
            self.assertEqual(PinnedResourceLoader(d).read_once('source.txt',h2),b'second')
            with self.assertRaises(ValueError):PinnedResourceLoader(d).read_once('source.txt',h)
            with self.assertRaises(ValueError):loader.read_once('../outside.txt',h)
    def test_gate_missing_and_scope_binding(self):
        m={'scope':'maintenance_trial','requirements':[{'id':'rights','allow_na':False},{'id':'review','allow_na':False}], 'records':[{'id':'rights','status':'ADMITTED','scope':'maintenance_trial','source_id':'signed_rights','revision':'r1','justification':'rights reviewed'}]}
        self.assertEqual(qualify_gate(m)['status'],'HOLD')
        m['records'].append({'id':'review','status':'ADMITTED','scope':'different_trial','source_id':'review','revision':'r1','justification':'reviewed'})
        self.assertEqual(qualify_gate(m)['status'],'HOLD')
        m['records'][-1]['scope']='maintenance_trial'
        r=qualify_gate(m);self.assertEqual(r['status'],'REVIEW_ELIGIBLE');self.assertFalse(r['execution_authorized'])
    def test_gate_not_applicable_must_be_predeclared(self):
        m={'scope':'trial','requirements':[{'id':'rights','allow_na':False}], 'records':[{'id':'rights','status':'NOT_APPLICABLE','scope':'trial','source_id':'rule','revision':'r1','justification':'claimed exemption'}]}
        self.assertEqual(qualify_gate(m)['status'],'HOLD')
        m['requirements'][0]['allow_na']=True
        self.assertEqual(qualify_gate(m)['status'],'REVIEW_ELIGIBLE')

if __name__=='__main__':unittest.main()
