import copy
import json
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from migration_compat import Contract, MigrationError, digest


def make_contract():
    return {'scope':'test-epoch1','key':'id','fields':{
        'id':{'type':'string'}, 'name':{'type':'string'},
        'status':{'type':'string','enum':['OPEN','DONE','WAIT']},
        'state':{'type':'string','enum':['DRAFT','APPLIED']},
        'note':{'type':'string','nullable':True,'optional':True},
        'count':{'type':'integer'}},
        'legacy_fields':{'identifier':'id','name':'name','status':'status'},
        'legacy_allowed':{'status':['OPEN','DONE']},'writable':['name'],
        'write_guard':{'state':'DRAFT'}}


class MigrationTests(unittest.TestCase):
    def setUp(self):
        self.spec=make_contract(); self.c=Contract(self.spec)
        self.old={'identifier':'001','name':'A','status':'OPEN'}
        self.e=self.c.upgrade(self.old,{'state':'DRAFT','count':0,'note':None})

    def test_old_roundtrip_and_leading_zero(self):
        self.assertEqual(self.c.view(self.e)['record'],self.old)
        self.assertEqual(self.e['record']['id'],'001')
    def test_missing_extra_not_invented(self):
        e=self.c.upgrade(self.old,{'state':'DRAFT','count':0})
        self.assertNotIn('note',e['record'])
    def test_null_retained(self):
        self.assertIsNone(self.e['record']['note'])
    def test_missing_required_extra_rejected(self):
        with self.assertRaises(MigrationError): self.c.upgrade(self.old,{'state':'DRAFT'})
    def test_extra_cannot_override_mapped_field(self):
        with self.assertRaises(MigrationError): self.c.upgrade(self.old,{'id':'1','state':'DRAFT','count':0})
    def test_unknown_field_rejected(self):
        with self.assertRaises(MigrationError): self.c.upgrade(dict(self.old,x='oops'),{'state':'DRAFT','count':0})
    def test_numeric_id_rejected(self):
        with self.assertRaises(MigrationError): self.c.upgrade(dict(self.old,identifier=1),{'state':'DRAFT','count':0})
    def test_bool_not_integer(self):
        with self.assertRaises(MigrationError): self.c.upgrade(self.old,{'state':'DRAFT','count':True})
    def test_patch_preserves_residual(self):
        result=self.c.patch(self.e,self.c.view(self.e)['token'],{'name':'B'})
        self.assertEqual(result,{'revision':2,'record':dict(self.e['record'],name='B')})
        self.assertEqual(self.e['record']['name'],'A')
    def test_stale_token_after_hidden_write(self):
        changed={'revision':2,'record':dict(self.e['record'],note='new')}
        with self.assertRaises(MigrationError): self.c.patch(changed,self.c.view(self.e)['token'],{'name':'B'})
    def test_aba_revision_protects(self):
        with self.assertRaises(MigrationError): self.c.patch(dict(self.e,revision=3),self.c.view(self.e)['token'],{'name':'B'})
    def test_readonly_field(self):
        with self.assertRaises(MigrationError): self.c.patch(self.e,self.c.view(self.e)['token'],{'status':'DONE'})
    def test_identity_readonly(self):
        with self.assertRaises(MigrationError): self.c.patch(self.e,self.c.view(self.e)['token'],{'identifier':'002'})
    def test_full_replace_rejected(self):
        with self.assertRaises(MigrationError): self.c.patch(self.e,self.c.view(self.e)['token'],self.old)
    def test_no_token_rejected(self):
        with self.assertRaises(MigrationError): self.c.patch(self.e,None,{'name':'B'})
    def test_guard(self):
        e={'revision':2,'record':dict(self.e['record'],state='APPLIED')}
        with self.assertRaises(MigrationError): self.c.patch(e,self.c.view(e)['token'],{'name':'B'})
    def test_token_scope(self):
        other=Contract(dict(self.spec,scope='test-epoch2'))
        with self.assertRaises(MigrationError): other.patch(self.e,self.c.view(self.e)['token'],{'name':'B'})
    def test_new_enum_not_silently_downgraded(self):
        e={'revision':2,'record':dict(self.e['record'],status='WAIT')}
        with self.assertRaises(MigrationError): self.c.view(e)
    def test_new_enum_blocks_complete_legacy_export(self):
        e={'revision':2,'record':dict(self.e['record'],id='002',status='WAIT')}
        with self.assertRaisesRegex(MigrationError,'unrepresentable legacy value'): self.c.export([self.e,e])
    def test_recover_current_not_original(self):
        e=self.c.patch(self.e,self.c.view(self.e)['token'],{'name':'B'})
        b=self.c.export([e]); self.assertEqual(self.c.recover(b,b['snapshot_sha256']),[e])
        self.assertNotEqual(self.c.recover(b,b['snapshot_sha256']),[self.e])
    def test_recovery_distinguishes_absent_null(self):
        second=self.c.upgrade(dict(self.old,identifier='002'),{'state':'DRAFT','count':0})
        b=self.c.export([second,self.e]); result=self.c.recover(b,b['snapshot_sha256'])
        self.assertEqual(result,[self.e,second])
        self.assertEqual(b['legacy_mode'],'READ_ONLY_PROJECTION')
    def test_recovery_rejects_altered_legacy_row(self):
        b=self.c.export([self.e]); expected=b['snapshot_sha256']; b['rows'][0]['legacy']['name']='wrong'
        with self.assertRaises(MigrationError): self.c.recover(b,expected)
    def test_recovery_rejects_stale_independent_binding(self):
        b=self.c.export([self.e]); new=self.c.patch(self.e,self.c.view(self.e)['token'],{'name':'B'})
        with self.assertRaises(MigrationError): self.c.recover(b,self.c.export([new])['snapshot_sha256'])
    def test_recovery_rejects_residual_overlap(self):
        b=self.c.export([self.e]); b['rows'][0]['residual']['id']='999'
        with self.assertRaises(MigrationError): self.c.recover(b,b['snapshot_sha256'])
    def test_reject_duplicate_ids(self):
        with self.assertRaises(MigrationError): self.c.export([self.e,self.e])
    def test_reject_mapping_collision(self):
        spec=copy.deepcopy(self.spec); spec['legacy_fields']['alias']='id'
        with self.assertRaises(MigrationError): Contract(spec)
    def test_reject_optional_mapped_field(self):
        spec=copy.deepcopy(self.spec); spec['legacy_fields']['note']='note'
        with self.assertRaises(MigrationError): Contract(spec)
    def test_reject_writable_id_contract(self):
        with self.assertRaises(MigrationError): Contract(dict(self.spec,writable=['identifier']))
    def test_empty_patch_rejected(self):
        with self.assertRaises(MigrationError): self.c.patch(self.e,self.c.view(self.e)['token'],{})
    def test_contract_copied(self):
        self.spec['writable'].append('status')
        with self.assertRaises(MigrationError): self.c.patch(self.e,self.c.view(self.e)['token'],{'status':'DONE'})
    def test_recovery_cannot_cross_contract(self):
        b=self.c.export([self.e]); other=Contract(dict(self.spec,scope='new-epoch'))
        with self.assertRaises(MigrationError): other.recover(b,b['snapshot_sha256'])
    def test_reject_unrepresentable_old_input(self):
        with self.assertRaises(MigrationError): self.c.upgrade(dict(self.old,status='WAIT'),{'state':'DRAFT','count':0})
    def test_revision_bool_rejected(self):
        with self.assertRaises(MigrationError): self.c.view(dict(self.e,revision=True))
    def test_patch_does_not_accept_new_enum_through_legacy(self):
        spec=copy.deepcopy(self.spec);spec['writable']=['status'];c=Contract(spec)
        e=c.upgrade(self.old,{'state':'DRAFT','count':0})
        with self.assertRaises(MigrationError): c.patch(e,c.view(e)['token'],{'status':'WAIT'})

if __name__=='__main__': unittest.main()
