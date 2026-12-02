import copy,json,sys,unittest,subprocess
from pathlib import Path
P=Path(__file__).resolve().parents[1];sys.path.insert(0,str(P/'scripts'))
from story_continuity import run,obj

def sample(n='reordered-scene'):return json.loads((P/'examples'/(n+'.json')).read_text())

class Tests(unittest.TestCase):
    def test_nonlinear(self):
        r=run(sample());self.assertEqual(r['status'],'CONSISTENT_DECLARED_LEDGER');self.assertEqual(r['first_reader_disclosure']['letter_refuses'],'prologue');self.assertNotIn('letter_refuses',r['story_knowledge']['delivery']['after']['Mina'])
    def test_story_leak(self):
        r=run(sample('knowledge-leak'));self.assertEqual(r['issues'],[{'kind':'STORY_KNOWLEDGE_PREREQUISITE','location':'delivery','facts':['letter_refuses'],'character':'Mina'}])
    def test_reader_leak(self):
        r=run(sample('reader-leak'));self.assertEqual(r['issues'][0]['kind'],'READER_DISCLOSURE_PREREQUISITE');self.assertEqual(r['issues'][0]['location'],'opening_scene')
    def test_viewpoint_leak(self):
        d=sample();d['discourse'][2]['viewpoint_requires']=['letter_refuses'];self.assertEqual(run(d)['issues'][0]['kind'],'VIEWPOINT_KNOWLEDGE_PREREQUISITE')
    def test_phase(self):
        d=sample();d['discourse'][1]['phase']='before';self.assertEqual(run(d)['issues'][0]['location'],'opening_scene')
    def test_premature_acquisition(self):
        d=sample();d['events'][0]['learn']={'Mina':['letter_delivered']};r=run(d);self.assertEqual(r['issues'][0]['kind'],'PREMATURE_ACQUISITION');self.assertEqual(r['story_knowledge']['seal']['after']['Mina'],[])
    def test_initial_availability(self):
        d=sample();d['initial_knowledge']={'Mina':['letter_refuses']};self.assertEqual(run(d)['issues'][0]['kind'],'PREMATURE_INITIAL_KNOWLEDGE')
    def test_prolepsis_allowed(self):
        d=sample();d['discourse'][0]['reveal']=['letter_refuses','letter_delivered'];self.assertFalse(run(d)['issues'])
    def test_reveal_not_commitment(self):
        d=sample();d['discourse'][2]['reveal'].append('letter_refuses');self.assertFalse(run(d)['issues'])
    def test_same_segment_not_prior(self):
        d=sample();d['discourse'][0]['reader_requires']=['letter_refuses'];self.assertEqual(run(d)['issues'][0]['kind'],'READER_DISCLOSURE_PREREQUISITE')
    def test_initial_reader(self):
        d=sample('reader-leak');d['initial_reader']=['letter_refuses'];self.assertFalse(run(d)['issues'])
    def test_invalid_reference_and_duplicate(self):
        d=sample();d['events'][0]['learn']={'Ghost':['letter_refuses']}
        with self.assertRaises(ValueError):run(d)
        d=sample();d['events'].append(copy.deepcopy(d['events'][0]))
        with self.assertRaises(ValueError):run(d)
        with self.assertRaises(ValueError):obj([('a',1),('a',2)])
    def test_cli(self):
        r=subprocess.run([sys.executable,'-B',str(P/'scripts'/'story_continuity.py'),str(P/'examples'/'reordered-scene.json')],capture_output=True,text=True);self.assertEqual(r.returncode,0,r.stderr);self.assertEqual(json.loads(r.stdout)['status'],'CONSISTENT_DECLARED_LEDGER')
if __name__=='__main__':unittest.main()
