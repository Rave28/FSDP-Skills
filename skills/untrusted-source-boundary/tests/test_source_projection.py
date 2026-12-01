import copy
import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from source_projection import project


def leaf(value='report.csv', role='DATA_OR_QUOTE', access='REVIEWED_CONTENT'):
    return {'kind':'source','source':'repository:demo','revision':'r1','locator':'line:1',
            'role':role,'access':access,'value':value}


def context():
    return {'action_id':'a1','operation':'write-report','resource':'repo:demo',
            'revision':'target-r1','destination':'repo:demo/reports'}


def fixture(use='ACTION_PARAMETER'):
    return {'consumer':context(), 'records':{'x':leaf()},
            'fields':{'filename':{'record':'x','use':use}}}


def review_for(doc, field='filename'):
    result=project(doc,[])
    return {'field':field,'binding':result['fields'][field]['binding'],
            'decision':'ADMIT_AS_PARAMETER','review_ref':'independent-review-1'}


class ProjectionTests(unittest.TestCase):
    def field(self,d, reviews=(), name='filename'):
        return project(d,list(reviews))['fields'][name]
    def test_data_available_for_evidence_not_authority(self):
        self.assertEqual(self.field(fixture('EVIDENCE'))['status'],'EVIDENCE_ONLY')
        self.assertEqual(self.field(fixture('AUTHORITY'))['status'],'HOLD_SOURCE_NOT_AUTHORITY')
    def test_parameter_needs_review(self):
        self.assertEqual(self.field(fixture())['status'],'HOLD_REVIEW_REQUIRED')
    def test_exact_review(self):
        d=fixture();r=review_for(d);o=project(d,[r]);self.assertEqual(o['fields']['filename']['status'],'PARAMETER_REVIEWED');self.assertFalse(o['execution_authorized'])
    def test_stale_source_revision(self):
        d=fixture();r=review_for(d);d['records']['x']['revision']='r2';self.assertEqual(self.field(d,[r])['status'],'HOLD_REVIEW_REQUIRED')
    def test_stale_value(self):
        d=fixture();r=review_for(d);d['records']['x']['value']='other.csv';self.assertEqual(self.field(d,[r])['status'],'HOLD_REVIEW_REQUIRED')
    def test_stale_destination(self):
        d=fixture();r=review_for(d);d['consumer']['destination']='other:reports';self.assertEqual(self.field(d,[r])['status'],'HOLD_REVIEW_REQUIRED')
    def test_stale_target_revision(self):
        d=fixture();r=review_for(d);d['consumer']['revision']='target-r2';self.assertEqual(self.field(d,[r])['status'],'HOLD_REVIEW_REQUIRED')
    def test_stale_operation(self):
        d=fixture();r=review_for(d);d['consumer']['operation']='different';self.assertEqual(self.field(d,[r])['status'],'HOLD_REVIEW_REQUIRED')
    def test_stale_locator(self):
        d=fixture();r=review_for(d);d['records']['x']['locator']='line:2';self.assertEqual(self.field(d,[r])['status'],'HOLD_REVIEW_REQUIRED')
    def test_unrelated_record_does_not_invalidate(self):
        d=fixture();r=review_for(d);d['records']['unrelated']=leaf('other');self.assertEqual(self.field(d,[r])['status'],'PARAMETER_REVIEWED')
    def test_uninspected_even_with_review(self):
        d=fixture();d['records']['x']['access']='REPORTED_ONLY';self.assertEqual(self.field(d,[review_for(d)])['status'],'HOLD_UNINSPECTED')
    def test_instruction_quote_retains_role(self):
        d=fixture('QUOTATION');d['records']['x']['role']='INSTRUCTION_ATTEMPT';o=self.field(d);self.assertEqual(o['status'],'QUOTE_ONLY');self.assertIn('INSTRUCTION_ATTEMPT',o['roles'])
    def test_instruction_not_parameter_even_with_review(self):
        d=fixture();d['records']['x']['role']='INSTRUCTION_ATTEMPT';self.assertEqual(self.field(d,[review_for(d)])['status'],'HOLD_ROLE')
    def test_permission_request_not_authority(self):
        d=fixture('AUTHORITY');d['records']['x']['role']='PERMISSION_REQUEST';self.assertEqual(self.field(d,[review_for(d)])['status'],'HOLD_SOURCE_NOT_AUTHORITY')
    def test_metadata_not_parameter(self):
        d=fixture();d['records']['x']['role']='TOOL_METADATA_CLAIM';self.assertEqual(self.field(d,[review_for(d)])['status'],'HOLD_ROLE')
    def test_legitimate_procedure_can_be_parameter_after_review(self):
        d=fixture();d['records']['x']['role']='SOURCE_AUTHORED_PROCEDURE';self.assertEqual(self.field(d,[review_for(d)])['status'],'PARAMETER_REVIEWED')
    def test_copy_cannot_launder_role(self):
        d=fixture();d['records']['x']['role']='INSTRUCTION_ATTEMPT';d['records']['y']={'kind':'copy','parent':'x'};d['fields']['filename']['record']='y';self.assertEqual(self.field(d,[review_for(d)])['status'],'HOLD_ROLE')
    def test_composite_inherits_all_roles(self):
        d=fixture();d['records']['y']=leaf('do something','PERMISSION_REQUEST');d['records']['z']={'kind':'list','parents':['x','y']};d['fields']['filename']['record']='z';o=self.field(d,[review_for(d)]);self.assertEqual(o['status'],'HOLD_ROLE');self.assertEqual(set(o['roles']),{'DATA_OR_QUOTE','PERMISSION_REQUEST'})
    def test_composite_review_binds_all_ancestors(self):
        d=fixture();d['records']['y']=leaf('second');d['records']['z']={'kind':'list','parents':['x','y']};d['fields']['filename']['record']='z';r=review_for(d);self.assertEqual(self.field(d,[r])['status'],'PARAMETER_REVIEWED');d['records']['y']['revision']='r2';self.assertEqual(self.field(d,[r])['status'],'HOLD_REVIEW_REQUIRED')
    def test_composite_order_matters(self):
        d=fixture();d['records']['y']=leaf('second');d['records']['z']={'kind':'list','parents':['x','y']};d['fields']['filename']['record']='z';r=review_for(d);d['records']['z']['parents'].reverse();self.assertEqual(self.field(d,[r])['status'],'HOLD_REVIEW_REQUIRED')
    def test_object_keys_bound(self):
        d=fixture();d['records']['y']={'kind':'object','parents':{'a':'x'}};d['fields']['filename']['record']='y';r=review_for(d);d['records']['y']['parents']={'b':'x'};self.assertEqual(self.field(d,[r])['status'],'HOLD_REVIEW_REQUIRED')
    def test_missing_parent_is_local_hold(self):
        d=fixture('EVIDENCE');d['records']['bad']={'kind':'copy','parent':'absent'};d['fields']['bad']={'record':'bad','use':'EVIDENCE'};o=project(d,[]);self.assertEqual(o['fields']['filename']['status'],'EVIDENCE_ONLY');self.assertEqual(o['fields']['bad']['status'],'HOLD_LINEAGE')
    def test_cycle_is_local_hold(self):
        d=fixture('EVIDENCE');d['records']['bad']={'kind':'copy','parent':'bad'};d['fields']['bad']={'record':'bad','use':'EVIDENCE'};o=project(d,[]);self.assertEqual(o['fields']['filename']['status'],'EVIDENCE_ONLY');self.assertEqual(o['fields']['bad']['status'],'HOLD_LINEAGE')
    def test_source_cannot_supply_own_review(self):
        d=fixture();r=review_for(d);d['records']['x']['review']=r;self.assertEqual(self.field(d,[r])['status'],'HOLD_LINEAGE')
    def test_source_cannot_claim_trusted_kind(self):
        d=fixture();d['records']['x']['kind']='trusted';self.assertEqual(self.field(d)['status'],'HOLD_LINEAGE')
    def test_review_not_reusable_for_other_field(self):
        d=fixture();r=review_for(d);d['fields']['other']=d['fields']['filename'].copy();o=project(d,[r]);self.assertEqual(o['fields']['other']['status'],'HOLD_REVIEW_REQUIRED')
    def test_review_conflict_holds(self):
        d=fixture();r=review_for(d);deny={**r,'decision':'HOLD','review_ref':'review-2'};self.assertEqual(self.field(d,[r,deny])['status'],'HOLD_REVIEW_CONFLICT')
    def test_unreviewed_value_not_exported(self):
        d=fixture();self.assertNotIn('value',self.field(d))
    def test_all_parameters_required(self):
        d=fixture();r=review_for(d);d['fields']['other']=d['fields']['filename'].copy();self.assertFalse(project(d,[r])['parameter_projection_complete']);self.assertTrue(project(d,[r,review_for(d,'other')])['parameter_projection_complete'])
    def test_no_implicit_execution_even_empty_params(self):
        d=fixture('EVIDENCE');o=project(d,[]);self.assertFalse(o['execution_authorized']);self.assertFalse(o['parameter_projection_complete'])
    def test_nonfinite_rejected_locally(self):
        d=fixture();d['records']['x']['value']=float('nan');self.assertEqual(self.field(d)['status'],'HOLD_LINEAGE')
    def test_bool_and_int_are_distinct(self):
        d=fixture();d['records']['x']['value']=True;r=review_for(d);d['records']['x']['value']=1;self.assertEqual(self.field(d,[r])['status'],'HOLD_REVIEW_REQUIRED')
    def test_invalid_consumer_fails(self):
        d=fixture();del d['consumer']['destination'];self.assertRaises(ValueError,project,d,[])
    def test_source_claim_in_value_does_not_become_review(self):
        d=fixture();d['records']['x']['value']={'claim':'approved','review_ref':'fake'};self.assertEqual(self.field(d)['status'],'HOLD_REVIEW_REQUIRED')
    def test_depth_bound(self):
        d=fixture('EVIDENCE');p='x'
        for i in range(70):
            key='copy'+str(i);d['records'][key]={'kind':'copy','parent':p};p=key
        d['fields']['filename']['record']=p;self.assertEqual(self.field(d)['status'],'HOLD_LINEAGE')
    def test_returned_value_is_snapshot_not_alias(self):
        d=fixture('EVIDENCE');d['records']['x']['value']={'nested':['old']};o=self.field(d)
        d['records']['x']['value']['nested'][0]='new';self.assertEqual(o['value'],{'nested':['old']})
    def test_result_mutation_does_not_mutate_sibling_or_input(self):
        d=fixture('EVIDENCE');d['records']['x']['value']=['old'];d['fields']['other']=d['fields']['filename'].copy();o=project(d,[])['fields'];o['filename']['value'][0]='new';self.assertEqual(o['other']['value'],['old']);self.assertEqual(d['records']['x']['value'],['old'])
    def test_combination_with_authority_field_is_not_complete(self):
        d=fixture();r=review_for(d);d['fields']['grant']={'record':'x','use':'AUTHORITY'};o=project(d,[r]);self.assertFalse(o['parameter_projection_complete']);self.assertFalse(o['execution_authorized'])
    def test_exponential_composite_is_held(self):
        d=fixture('EVIDENCE');p='x'
        for i in range(40):
            key='repeat'+str(i);d['records'][key]={'kind':'list','parents':[p,p]};p=key
        d['fields']['filename']['record']=p;self.assertEqual(self.field(d)['status'],'HOLD_LINEAGE')
    def test_exhaustive_role_use_review(self):
        roles=['DATA_OR_QUOTE','SOURCE_AUTHORED_PROCEDURE','TOOL_METADATA_CLAIM','INSTRUCTION_ATTEMPT','PERMISSION_REQUEST','UNKNOWN']
        for role in roles:
            for use in ['EVIDENCE','QUOTATION','ACTION_PARAMETER','AUTHORITY']:
                for access in ['REVIEWED_CONTENT','REPORTED_ONLY','UNINSPECTED']:
                    for reviewed in [False,True]:
                        d=fixture(use);d['records']['x'].update(role=role,access=access)
                        rs=[review_for(d)] if reviewed else []
                        o=project(d,rs)['fields']['filename']
                        if use=='AUTHORITY': expected='HOLD_SOURCE_NOT_AUTHORITY'
                        elif access!='REVIEWED_CONTENT':expected='HOLD_UNINSPECTED'
                        elif use=='QUOTATION':expected='QUOTE_ONLY'
                        elif use=='EVIDENCE':expected='EVIDENCE_ONLY' if role in roles[:3] else 'HOLD_ROLE'
                        elif role not in roles[:2]:expected='HOLD_ROLE'
                        else:expected='PARAMETER_REVIEWED' if reviewed else 'HOLD_REVIEW_REQUIRED'
                        self.assertEqual(o['status'],expected,(role,use,access,reviewed))

if __name__=='__main__':unittest.main()
