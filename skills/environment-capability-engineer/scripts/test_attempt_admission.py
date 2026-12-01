"""Fresh-attempt admission tests with public synthetic observations."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from route_admission import assess, basis, digest, gates
from test_route_admission import fixture


def observations_for(q):
    return [{'route': r['id'], 'gate': g, 'basis_sha256': basis(q,r),
             'kind': k, 'state': 'PASS', 'ref': 'synthetic-'+g}
            for r in q['routes'] for g,k in gates(r).items()]


class AttemptTests(unittest.TestCase):
    def fresh(self):
        q,_ = fixture()
        q['host'] = 'stable-host-name'
        q['attempt_id'] = 'attempt-1'
        return q, observations_for(q)

    def check(self,q,o,attempt):
        return assess(q,o,digest(q),current_attempt=attempt)

    def test_current_attempt_eligible(self):
        q,o = self.fresh()
        r = self.check(q,o,'attempt-1')
        self.assertEqual(r['eligible'],['direct','package'])
        self.assertEqual(r['attempt_id'],'attempt-1')
        self.assertEqual(r['authority'],'NOT_GRANTED')
        self.assertEqual(r['execution'],'NOT_RUN')

    def test_whole_old_request_cannot_reenter(self):
        q,o = self.fresh()
        with self.assertRaises(ValueError):
            self.check(q,o,'attempt-2')

    def test_new_attempt_same_host_stale_reviews_unresolved(self):
        q,o = self.fresh()
        q['attempt_id'] = 'attempt-2'
        r = self.check(q,o,'attempt-2')
        self.assertFalse(r['eligible'])
        self.assertIn('runtime',r['routes']['package']['unresolved'])

    def test_fresh_direct_independent_of_stale_local(self):
        q,o = self.fresh()
        q['attempt_id'] = 'attempt-2'
        o = [x for x in o if x['route']!='direct'] + [x for x in observations_for(q) if x['route']=='direct']
        r = self.check(q,o,'attempt-2')
        self.assertEqual(r['eligible'],['direct'])
        self.assertEqual(r['routes']['package']['status'],'UNRESOLVED')
        self.assertEqual(r['probe_candidates'],[])

    def test_missing_independent_attempt_rejected(self):
        q,o = self.fresh()
        with self.assertRaises(ValueError):
            assess(q,o,digest(q))

    def test_legacy_payload_cannot_enter_attempt_mode(self):
        q,o = fixture()
        with self.assertRaises(ValueError):
            self.check(q,o,'attempt-1')

    def test_empty_attempt_rejected(self):
        q,o = self.fresh()
        q['attempt_id'] = ''
        with self.assertRaises(ValueError):
            self.check(q,observations_for(q),'')

    def test_current_attempt_pin_mismatch(self):
        q,o = self.fresh()
        with self.assertRaises(ValueError):
            assess(q,o,'0'*64,current_attempt='attempt-1')

    def test_current_denial_still_blocks(self):
        q,o = self.fresh()
        next(x for x in o if x['route']=='package' and x['gate']=='authority')['state']='FAIL'
        r = self.check(q,o,'attempt-1')
        self.assertEqual(r['routes']['package']['status'],'BLOCKED')

    def test_legacy_output_unchanged(self):
        q,o = fixture()
        r = assess(q,o,digest(q))
        self.assertNotIn('attempt_id',r)
        self.assertEqual(r['eligible'],['direct','package'])

    def cli(self,q,o,attempt=None):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'routes.json'
            p.write_text(json.dumps({'request':q,'observations':o}),encoding='utf-8')
            command=[sys.executable,'-B',str(Path(__file__).with_name('route_admission.py')),str(p),'--request-sha256',digest(q)]
            if attempt is not None:
                command.extend(['--current-attempt',attempt])
            proc=subprocess.run(command,capture_output=True,text=True,check=False,timeout=5)
            return proc.returncode,json.loads(proc.stdout)

    def test_cli_current_attempt(self):
        q,o=self.fresh()
        code,r=self.cli(q,o,'attempt-1')
        self.assertEqual(code,0)
        self.assertEqual(r['attempt_id'],'attempt-1')
        self.assertEqual(r['eligible'],['direct','package'])

    def test_cli_refuses_stale_attempt_even_if_old_pin_matches(self):
        q,o=self.fresh()
        code,r=self.cli(q,o,'attempt-2')
        self.assertEqual(code,2)
        self.assertEqual(r['status'],'INVALID_INPUT')
        self.assertEqual(r['reason'],'Receiving attempt mismatch')

    def test_cli_no_silent_downgrade(self):
        q,o=self.fresh()
        code,r=self.cli(q,o)
        self.assertEqual(code,2)
        self.assertEqual(r['status'],'INVALID_INPUT')

if __name__ == '__main__':
    unittest.main()
