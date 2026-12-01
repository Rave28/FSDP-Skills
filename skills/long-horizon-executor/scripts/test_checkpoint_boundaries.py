"""Regression cases fixed before the repair, using synthetic inputs."""
import copy, json, subprocess, sys, tempfile, unittest
from pathlib import Path
from validate_checkpoint import validate
from render_progress import render
from test_validate_checkpoint import BASE
HERE=Path(__file__).resolve().parent

def chain(n,cycle=False):
    d=copy.deepcopy(BASE)
    d['tasks']=[dict(id=str(i),title=f'Task {i}',status='PENDING',depends_on=[str(i+1)] if i+1<n else (['0'] if cycle else [])) for i in range(n)]
    return d

def cli(script,text):
    with tempfile.TemporaryDirectory() as tmp:
        p=Path(tmp)/'checkpoint.json';p.write_text(text,encoding='utf-8')
        return subprocess.run([sys.executable,'-B',str(HERE/script),str(p)],capture_output=True,text=True,timeout=20)

class BoundaryTests(unittest.TestCase):
    def test_invalid_status_list(self):
        d=copy.deepcopy(BASE);d['tasks'][1]['status']=[]
        self.assertTrue(validate(d))
    def test_invalid_kind_dict(self):
        d=copy.deepcopy(BASE);d['tasks'][0]['evidence'][0]['kind']={}
        self.assertTrue(validate(d))
    def test_invalid_dependency_list(self):
        d=copy.deepcopy(BASE);d['tasks'][1]['depends_on']=[['T1']]
        self.assertTrue(validate(d))
    def test_invalid_dependency_dict_in_progress(self):
        d=copy.deepcopy(BASE);d['tasks'][1]['status']='IN_PROGRESS';d['tasks'][1]['depends_on']=[{}]
        self.assertTrue(validate(d))
    def test_schema_integer_not_bool_or_float(self):
        for v in [True,1.0]:
            d=copy.deepcopy(BASE);d['schema_version']=v
            with self.subTest(v=v):self.assertTrue(validate(d))
    def test_deep_valid_chain(self):
        self.assertEqual(validate(chain(1600)),[])
        self.assertIn('Task 1599',render(chain(1600)))
    def test_deep_cycle(self):
        self.assertTrue(any('cycle detected' in e for e in validate(chain(1600,True))))
    def test_duplicate_root_key_both_consumers(self):
        text=json.dumps(BASE).replace('"schema_version": 1','"schema_version": 2, "schema_version": 1',1)
        for s in ['validate_checkpoint.py','render_progress.py']:
            with self.subTest(script=s):
                p=cli(s,text);self.assertEqual(p.returncode,2);self.assertNotIn('Traceback',p.stderr);self.assertIn('duplicate',p.stdout+p.stderr)
    def test_duplicate_nested_decoded_key_both_consumers(self):
        text=json.dumps(BASE).replace('"status": "VERIFIED_DONE"','"status": "BLOCKED", "sta\\u0074us": "VERIFIED_DONE"',1)
        for s in ['validate_checkpoint.py','render_progress.py']:
            with self.subTest(script=s):
                p=cli(s,text);self.assertEqual(p.returncode,2);self.assertIn('duplicate',p.stdout+p.stderr)
    def test_nonstandard_json_constants(self):
        for literal in ['NaN','Infinity','-Infinity']:
            text=json.dumps(BASE)[:-1]+', "optional": '+literal+'}'
            for s in ['validate_checkpoint.py','render_progress.py']:
                with self.subTest(literal=literal,script=s):self.assertEqual(cli(s,text).returncode,2)
    def test_deep_json_load_controlled(self):
        text=json.dumps(BASE)[:-1]+', "optional": '+'['*2000+'0'+']'*2000+'}'
        for s in ['validate_checkpoint.py','render_progress.py']:
            with self.subTest(script=s):
                p=cli(s,text);self.assertIn(p.returncode,(0,2));self.assertNotIn('Traceback',p.stderr)
                if p.returncode==2:self.assertIn('nesting',p.stdout+p.stderr)
    def test_decoder_recursion_translated(self):
        from unittest.mock import patch
        from validate_checkpoint import load_checkpoint
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'checkpoint.json';p.write_text('{}',encoding='utf-8')
            with patch('validate_checkpoint.json.loads',side_effect=RecursionError('synthetic decoder limit')):
                with self.assertRaisesRegex(ValueError,'nesting'):load_checkpoint(p)
    def test_well_formed_extra_field_kept_compatible(self):
        d=copy.deepcopy(BASE);d['optional']={'unrelated':[1,2,3]}
        self.assertEqual(validate(d),[])
        for s in ['validate_checkpoint.py','render_progress.py']:
            with self.subTest(script=s):self.assertEqual(cli(s,json.dumps(d)).returncode,0)
    def test_malformed_cli_diagnostic(self):
        d=copy.deepcopy(BASE);d['tasks'][1]['status']=[]
        p=cli('validate_checkpoint.py',json.dumps(d));self.assertEqual(p.returncode,1);self.assertNotIn('Traceback',p.stderr)
        p=cli('render_progress.py',json.dumps(d));self.assertEqual(p.returncode,2);self.assertIn('HOLD:',p.stderr)

if __name__=='__main__':unittest.main()
