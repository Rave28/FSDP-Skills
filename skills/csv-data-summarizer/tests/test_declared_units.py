import json,sys,tempfile,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from analyze import profile_csv, summarize_csv

class UnitAndGrain(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.p=Path(self.tmp.name)/'rows.csv'
        self.schema={'key':['id'],'columns':{'id':{'kind':'identifier'},'x':{'kind':'number','unit':'mm','unit_column':'u'}}}
    def source(self,text):self.p.write_text(text,encoding='utf-8');return self.p
    def test_declared_units_and_exact_arithmetic(self):
        r=profile_csv(self.source('id,x,u\n001,0,mm\n1,1.5,mm\n2,,\n'),self.schema)
        self.assertEqual(r['columns']['x']['numeric']['sum'],'3/2');self.assertEqual(r['columns']['x']['missing'],1)
        self.assertEqual(r['columns']['x']['unit_column'],'u');self.assertEqual(r['columns']['x']['unit_label_status'],'DECLARED_ROW_LABELS_MATCH')
        self.assertEqual(r['key']['duplicates'],0);self.assertEqual(r['columns']['id']['counts'],{'001':1,'1':1,'2':1})
    def test_mixed_unit_refusal(self):
        with self.assertRaisesRegex(ValueError,'unit label'):profile_csv(self.source('id,x,u\n1,10,mm\n2,1,cm\n'),self.schema)
    def test_missing_unit_for_observation(self):
        with self.assertRaisesRegex(ValueError,'unit label'):profile_csv(self.source('id,x,u\n1,0,\n'),self.schema)
    def test_header_only_is_unobserved(self):
        r=profile_csv(self.source('id,x,u\n'),self.schema);self.assertEqual(r['columns']['x']['unit_label_status'],'NO_OBSERVED_VALUES')
        self.assertIsNone(r['columns']['x']['numeric']['sum'])
    def test_unknown_unit_column(self):
        self.schema['columns']['x']['unit_column']='missing'
        with self.assertRaises(ValueError):profile_csv(self.source('id,x,u\n1,1,mm\n'),self.schema)
    def test_legacy_contract_still_lexical(self):
        r=profile_csv(self.source('id,x,u\n001,0,mm\n1,,cm\n2,NA,mm\n'))
        self.assertEqual(r['columns']['x']['counts'],{'0':1,'NA':1});self.assertEqual(r['columns']['id']['distinct_nonmissing'],3)
        self.assertNotIn('unit_label_status',r['columns']['x']);self.assertIsInstance(summarize_csv(self.p),str)
    def test_duplicate_key_and_malformed_row(self):
        r=profile_csv(self.source('id,x,u\n001,0,mm\n001,1,mm\n'),self.schema);self.assertEqual(r['key']['duplicates'],1)
        with self.assertRaises(ValueError):profile_csv(self.source('id,x,u\n1,1\n'),self.schema)
    def test_missing_token_is_literal(self):
        self.schema['columns']['x']['missing']=['NA']
        r=profile_csv(self.source('id,x,u\n1,0,mm\n2,NA,cm\n'),self.schema);self.assertEqual(r['columns']['x']['numeric']['count'],1)
if __name__=='__main__':unittest.main()
