"""Portable CLI integration checks on exposed synthetic examples."""
import json
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
ROOT=Path(__file__).resolve().parent.parent

class CliTests(unittest.TestCase):
    def invoke(self,command,file):
        p=subprocess.run([sys.executable,'-B',str(ROOT/'scripts/run_discovery.py'),command,str(file)],capture_output=True,text=True,timeout=20)
        self.assertEqual(p.returncode,0,p.stderr)
        return json.loads(p.stdout)
    def example(self,command,file):return self.invoke(command,ROOT/'assets/discovery-examples'/f'{file}.json')
    def test_example_dynamic(self):
        r=self.example('dynamic','adaptive-evidence');self.assertEqual(r['adaptive']['cost'],4);self.assertEqual(r['best_fixed']['cost'],4);self.assertEqual(r['direct']['cost'],6)
    def test_example_overlap(self):
        r=self.example('overlap','joint-needs');self.assertEqual((r['minimum'],r['maximum']),(0,1))
    def test_example_offers(self):
        r=self.example('offers','offer-portfolio');self.assertEqual(r['staged']['cost'],4);self.assertEqual(r['fixed']['status'],'INFEASIBLE_DECLARED_GRAMMAR');self.assertEqual(r['baseline']['status'],'NOT_SUPPLIED_BASELINE')
    def test_example_economics(self):self.assertEqual(self.example('economics','economics')['result_after_declared_costs'],'100')
    def test_example_paired(self):self.assertFalse(self.example('paired-value','paired-value')['candidate_weakly_dominates'])
    def test_example_technical(self):self.assertEqual(self.example('technical','technical')['target_range'],['6','12'])
    def test_example_gate(self):self.assertEqual(self.example('gate','gate')['status'],'HOLD')
    def test_example_claim(self):self.assertEqual(self.example('claim','policy-claim')['status'],'SUPPORTED_DECLARED_MODEL')
    def test_cli_rejects_duplicate_keys(self):
        with TemporaryDirectory() as d:
            p=Path(d)/'bad.json';p.write_text('{"total":0,"total":1}')
            r=subprocess.run([sys.executable,'-B',str(ROOT/'scripts/run_discovery.py'),'overlap',str(p)],capture_output=True,text=True)
            self.assertEqual(r.returncode,2);self.assertEqual(json.loads(r.stderr)['status'],'INVALID_INPUT')
    def test_cli_rejects_binary_floats(self):
        with TemporaryDirectory() as d:
            p=Path(d)/'bad.json';p.write_text('{"total":1.5}')
            r=subprocess.run([sys.executable,'-B',str(ROOT/'scripts/run_discovery.py'),'overlap',str(p)],capture_output=True,text=True)
            self.assertEqual(r.returncode,2);self.assertIn('exact',json.loads(r.stderr)['reason'])
if __name__=='__main__':unittest.main()
