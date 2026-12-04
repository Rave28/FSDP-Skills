import hashlib,json,subprocess,sys,unittest,itertools
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from quality_report import assess
SCANNER=ROOT/'examples/quality-report/scanner.py'

def fixture(quantities,threshold=0,attempt='test-current'):
    rows=[{'id':f'row{i}','quantity':q} for i,q in enumerate(quantities)]
    raw=json.dumps(rows).encode();contract={'scanner':'inventory-fixture-v1','rule':'negative-stock-v1','input_sha256':hashlib.sha256(raw).hexdigest(),'attempt':attempt,'row_ids':[r['id'] for r in rows],'max_high':threshold}
    proc=subprocess.run([sys.executable,'-B',str(SCANNER),attempt],input=raw,capture_output=True,timeout=5)
    return rows,contract,proc

def mutated(proc,fn):
    obj=json.loads(proc.stdout);fn(obj);return json.dumps(obj).encode()

class QualityReport(unittest.TestCase):
    def test_real_exit_zero_high_finding_fails(self):
        rows,c,p=fixture([4,-1,5]);self.assertEqual(p.returncode,0);self.assertEqual(assess(p.returncode,p.stdout,c),'FAIL')
    def test_real_clean_control(self):
        rows,c,p=fixture([4,0,5]);self.assertEqual(p.returncode,0);self.assertEqual(assess(p.returncode,p.stdout,c),'PASS')
    def test_rule_bound_not_arbitrary_zero(self):
        rows,c,p=fixture([-1,2],1);self.assertEqual(assess(p.returncode,p.stdout,c),'PASS');self.assertEqual(assess(p.returncode,p.stdout,dict(c,max_high=0)),'FAIL')
    def test_real_scanner_error(self):
        rows,c,p=fixture([1]);bad=subprocess.run([sys.executable,'-B',str(SCANNER),c['attempt']],input=b'not json',capture_output=True,timeout=5);self.assertNotEqual(bad.returncode,0);self.assertEqual(assess(bad.returncode,bad.stdout,c),'HOLD')
    def test_missing_malformed_or_duplicate_json(self):
        rows,c,p=fixture([1]);
        for x in [b'',b'{broken',b'{"schema":1,"schema":1}',b'[]']:
            with self.subTest(x=x):self.assertEqual(assess(0,x,c),'HOLD')
    def test_exit_nonzero_even_with_clean_report(self):
        rows,c,p=fixture([1]);self.assertEqual(assess(2,p.stdout,c),'HOLD')
    def test_wrong_revision_or_attempt_or_rule_or_scanner(self):
        rows,c,p=fixture([1,2]);
        for k,v in [('input_sha256','0'*64),('attempt','old'),('rule','other'),('scanner','wrong')]:
            with self.subTest(k=k):self.assertEqual(assess(0,mutated(p,lambda o:o.update({k:v})),c),'HOLD')
    def test_partial_duplicate_extra_or_unrecognized_rows(self):
        rows,c,p=fixture([1,2]);
        changes=[lambda o:o['rows'].pop(),lambda o:o['rows'].append(o['rows'][0]),lambda o:o['rows'].append({'id':'other','severity':'NONE'}),lambda o:o['rows'][0].update(severity='UNKNOWN'),lambda o:o.update(complete=False),lambda o:o.pop('complete')]
        for i,change in enumerate(changes):
            with self.subTest(case=i):self.assertEqual(assess(0,mutated(p,change),c),'HOLD')
    def test_empty_or_invalid_independently_declared_contract(self):
        rows,c,p=fixture([1]);
        for ch in [dict(row_ids=[]),dict(row_ids=['row0','row0']),dict(max_high=True),dict(max_high=-1),dict(input_sha256='not-a-sha')]:
            with self.subTest(ch=ch):self.assertEqual(assess(0,p.stdout,dict(c,**ch)),'HOLD')
    def test_strong_direct_oracle_on_all_27_vectors_and_three_declared_thresholds(self):
        for i,qs in enumerate(itertools.product([-2,0,3],repeat=3)):
            rows,c,p=fixture(qs,attempt=f'case-{i}')
            self.assertEqual(p.returncode,0)
            for threshold in (0,1,2):
                # Independently inspect input quantities, not scanner output or the parser.
                direct='PASS' if sum(r['quantity']<0 for r in rows)<=threshold else 'FAIL'
                with self.subTest(qs=qs,threshold=threshold):self.assertEqual(assess(0,p.stdout,dict(c,max_high=threshold)),direct)
if __name__=='__main__':unittest.main()
