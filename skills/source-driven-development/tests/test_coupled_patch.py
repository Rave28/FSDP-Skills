import copy
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from migration_compat import Contract, MigrationError, digest
from coupled_patch import plan_batch, cycle_partition


def spec():
    return {'scope':'fixture-epoch','key':'id','fields':{
        'id':{'type':'string'},'team':{'type':'string'},
        'state':{'type':'string','enum':['DRAFT','APPLIED','UNCERTAIN']},
        'note':{'type':'string','optional':True,'nullable':True}},
        'legacy_fields':{'key':'id','team':'team'},'legacy_allowed':{},
        'writable':['team'],'write_guard':{'state':'DRAFT'}}


def row(id,team,state='DRAFT',note=None):
    return {'revision':1,'record':{'id':id,'team':team,'state':state,'note':note}}


def intent(s,rows,moves,counts=None):
    from collections import Counter
    c=Contract(s); lookup={r['record']['id']:r for r in rows}
    return {'contract_sha256':c.contract_sha256,'snapshot_sha256':digest(c.snapshot(rows)),
            'policy':{'kind':'EXACT_COUNTS','field':'team','counts':dict(Counter(r['record']['team'] for r in rows)) if counts is None else counts},
            'patches':[{'id':i,'token':c.view(lookup[i])['token'],'changes':{'team':v}} for i,v in moves]}


class CoupledTests(unittest.TestCase):
    def setUp(self):
        self.s=spec();self.rows=[row('001','A',note='retain'),row('002','B'),row('003','A','APPLIED'),row('004','C','UNCERTAIN')]
        self.i=intent(self.s,self.rows,[('001','B'),('002','A')])
    def run_plan(self,i=None,rows=None,s=None,pin=None):
        i=self.i if i is None else i; rows=self.rows if rows is None else rows; s=self.s if s is None else s
        return plan_batch(s,rows,i,digest(i) if pin is None else pin)
    def test_swap_preserves_counts_and_unchanged_rows(self):
        r=self.run_plan();self.assertEqual(r['status'],'READY_FOR_ATOMIC_LOCAL_CHECK')
        self.assertEqual(r['cycles'],[['001','002']]);self.assertEqual(r['after'][0]['record']['team'],'B')
        self.assertEqual(r['after'][0]['revision'],2);self.assertEqual(r['after'][0]['record']['note'],'retain');self.assertEqual(r['after'][2:],self.rows[2:])
    def test_single_transfer_rejected(self):
        i=intent(self.s,self.rows,[('001','B')])
        with self.assertRaisesRegex(MigrationError,'final counts'):self.run_plan(i)
    def test_snapshot_order_invariant(self):
        self.assertEqual(self.run_plan(),self.run_plan(rows=list(reversed(self.rows))))
    def test_no_mutation(self):
        old=copy.deepcopy((self.s,self.rows,self.i));self.run_plan();self.assertEqual((self.s,self.rows,self.i),old)
    def test_independent_pin(self):
        i=copy.deepcopy(self.i);i['patches'].reverse()
        with self.assertRaisesRegex(MigrationError,'intent pin'):self.run_plan(i,pin=digest(self.i))
    def test_other_row_change_stale_global(self):
        rows=copy.deepcopy(self.rows);rows[2]['revision']=2;rows[2]['record']['note']='later'
        with self.assertRaisesRegex(MigrationError,'snapshot'):self.run_plan(rows=rows)
    def test_wrong_contract(self):
        s=dict(self.s,scope='new-epoch')
        with self.assertRaisesRegex(MigrationError,'contract'):self.run_plan(s=s)
    def test_stale_row_token_even_with_rebound_snapshot(self):
        i=copy.deepcopy(self.i);i['patches'][0]['token']='0'*64
        with self.assertRaisesRegex(MigrationError,'token'):self.run_plan(i)
    def test_applied_row_protected(self):
        i=intent(self.s,self.rows,[('003','B'),('002','A')])
        with self.assertRaisesRegex(MigrationError,'guard'):self.run_plan(i)
    def test_uncertain_row_protected(self):
        i=intent(self.s,self.rows,[('004','B'),('002','C')])
        with self.assertRaisesRegex(MigrationError,'guard'):self.run_plan(i)
    def test_duplicate_patch(self):
        i=copy.deepcopy(self.i);i['patches'].append(copy.deepcopy(i['patches'][0]))
        with self.assertRaisesRegex(MigrationError,'duplicate'):self.run_plan(i)
    def test_unknown_row(self):
        i=copy.deepcopy(self.i);i['patches'][0]['id']='999'
        with self.assertRaisesRegex(MigrationError,'unknown'):self.run_plan(i)
    def test_noop_rejected(self):
        i=intent(self.s,self.rows,[('001','A')])
        with self.assertRaisesRegex(MigrationError,'no-op'):self.run_plan(i)
    def test_extra_fields_rejected(self):
        i=copy.deepcopy(self.i);i['patches'][0]['changes']['note']='lost'
        with self.assertRaises(MigrationError):self.run_plan(i)
    def test_wrong_policy_counts(self):
        i=copy.deepcopy(self.i);i['policy']['counts']={'A':1,'B':2,'C':1}
        with self.assertRaisesRegex(MigrationError,'initial counts'):self.run_plan(i)
    def test_unknown_group_rejected(self):
        i=intent(self.s,self.rows,[('001','D'),('002','A')])
        with self.assertRaises(MigrationError):self.run_plan(i)
    def test_bool_count_rejected(self):
        i=copy.deepcopy(self.i);i['policy']['counts']['B']=True
        with self.assertRaises(MigrationError):self.run_plan(i)
    def test_empty_batch_rejected(self):
        i=copy.deepcopy(self.i);i['patches']=[]
        with self.assertRaises(MigrationError):self.run_plan(i)
    def test_invalid_policy_kind(self):
        i=copy.deepcopy(self.i);i['policy']['kind']='UNKNOWN'
        with self.assertRaises(MigrationError):self.run_plan(i)
    def test_cycle_three(self):
        r=[row('a','A'),row('b','B'),row('c','C')]
        i=intent(self.s,r,[('a','B'),('b','C'),('c','A')]);self.assertEqual(self.run_plan(i,rows=r)['cycles'],[['a','b','c']])
    def test_cycles_partition_parallel(self):
        m=[('a','A','B'),('b','A','B'),('c','B','A'),('d','B','A')]
        self.assertEqual(cycle_partition(m),[['a','c'],['b','d']])
    def test_cycles_invalid_imbalance(self):
        with self.assertRaisesRegex(MigrationError,'unbalanced'):cycle_partition([('a','A','B')])
    def test_cycles_noop(self):
        with self.assertRaises(MigrationError):cycle_partition([('a','A','A')])
    def test_cycles_duplicate_ids(self):
        with self.assertRaises(MigrationError):cycle_partition([('a','A','B'),('a','B','A')])
    def test_wrong_id_token(self):
        i=copy.deepcopy(self.i);i['patches'][0]['token']=i['patches'][1]['token']
        with self.assertRaises(MigrationError):self.run_plan(i)
    def test_empty_cycle_partition(self):
        self.assertEqual(cycle_partition([]),[])

if __name__=='__main__':unittest.main()
