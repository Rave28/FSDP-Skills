import copy, hashlib, json, sys, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from meaning_windows import audit, digest


def fixture():
    scene={'mode':'cuts','title':'Test','claims':[], 'required_claims':[], 'assets':[{'id':'a','kind':'fictional_scene','duration_ms':10,'locator':'authored','declared_preview_permission':True}], 'shots':[], 'cuts':[{'id':'cut','intent':'Test','order':['first','second']}]}
    for sid in ['first','second']:
        scene['shots'].append(dict(id=sid,visual='a',in_ms=0,out_ms=10,label='FICTION',framing='fixed',movement='none',image_plan=sid,sound_plan='silence',narration=sid,claim_ids=[],evidence=[]))
    policy={'anchors':['clue','decision','scope'],'cuts':{'cut':{'require':[['decision','text'],['scope','text']], 'forbid':[], 'precede':[['clue','decision','text']], 'cover':[['scope','decision','text']]}}}
    review={'cut':[{'shot_id':'first','shot_sha256':digest(scene['shots'][0]),'cues':[{'anchor':'clue','channel':'text','from_ms':0,'to_ms':10}]},{'shot_id':'second','shot_sha256':digest(scene['shots'][1]),'cues':[{'anchor':'decision','channel':'text','from_ms':2,'to_ms':9},{'anchor':'scope','channel':'text','from_ms':0,'to_ms':10}]}]}
    return scene,policy,review

def run(s,p,r):return audit(s,p,r,digest(s),digest(p))
def kinds(o):return {v['kind'] for v in o['violations']}

class TestWindows(unittest.TestCase):
    def test_valid(self):self.assertEqual(run(*fixture())['status'],'DECLARED_MEANING_WINDOWS_CONSISTENT')
    def test_reordered(self):
        s,p,r=fixture();s['cuts'][0]['order'].reverse();r['cut'].reverse();self.assertIn('PRECEDENCE_MISSING',kinds(run(s,p,r)))
    def test_missing_guard(self):
        s,p,r=fixture();r['cut'][1]['cues'].pop();self.assertIn('COVERAGE_GAP',kinds(run(s,p,r)))
    def test_guard_other_channel(self):
        s,p,r=fixture();r['cut'][1]['cues'][1]['channel']='visual';self.assertIn('COVERAGE_GAP',kinds(run(s,p,r)))
    def test_guard_at_wrong_time(self):
        s,p,r=fixture();guard=r['cut'][1]['cues'][1];guard.update(from_ms=0,to_ms=2);self.assertIn('COVERAGE_GAP',kinds(run(s,p,r)))
    def test_partial_guard(self):
        s,p,r=fixture();r['cut'][1]['cues'][1]['to_ms']=8;self.assertIn('COVERAGE_GAP',kinds(run(s,p,r)))
    def test_adjacent_guard_segments(self):
        s,p,r=fixture();r['cut'][1]['cues'][1]['to_ms']=5;r['cut'][1]['cues'].append(dict(anchor='scope',channel='text',from_ms=5,to_ms=10));self.assertFalse(run(s,p,r)['violations'])
    def test_guard_gap(self):
        s,p,r=fixture();r['cut'][1]['cues'][1]['to_ms']=5;r['cut'][1]['cues'].append(dict(anchor='scope',channel='text',from_ms=6,to_ms=10));self.assertIn('COVERAGE_GAP',kinds(run(s,p,r)))
    def test_forbidden(self):
        s,p,r=fixture();p['cuts']['cut']['forbid']=[['clue','text']];self.assertIn('FORBIDDEN_CUE',kinds(run(s,p,r)))
    def test_missing_required(self):
        s,p,r=fixture();r['cut'][1]['cues'].pop(0);self.assertIn('REQUIRED_MISSING',kinds(run(s,p,r)))
    def test_unpinned_scene(self):
        s,p,r=fixture();h=digest(s);s['title']='other';self.assertRaises(ValueError,audit,s,p,r,h,digest(p))
    def test_unpinned_policy(self):
        s,p,r=fixture();h=digest(p);p['cuts']['cut']['precede']=[];self.assertRaises(ValueError,audit,s,p,r,digest(s),h)
    def test_stale_shot(self):
        s,p,r=fixture();s['shots'][0]['narration']='different';self.assertRaises(ValueError,run,s,p,r)
    def test_missing_review(self):
        s,p,r=fixture();r['cut'].pop();self.assertRaises(ValueError,run,s,p,r)
    def test_wrong_occurrence(self):
        s,p,r=fixture();r['cut'].reverse();self.assertRaises(ValueError,run,s,p,r)
    def test_unknown_anchor(self):
        s,p,r=fixture();r['cut'][0]['cues'][0]['anchor']='unknown';self.assertRaises(ValueError,run,s,p,r)
    def test_outside_window(self):
        s,p,r=fixture();r['cut'][0]['cues'][0]['to_ms']=11;self.assertRaises(ValueError,run,s,p,r)
    def test_bool_time(self):
        s,p,r=fixture();r['cut'][0]['cues'][0]['from_ms']=False;self.assertRaises(ValueError,run,s,p,r)
    def test_empty_window(self):
        s,p,r=fixture();r['cut'][0]['cues'][0]['to_ms']=0;self.assertRaises(ValueError,run,s,p,r)
    def test_no_mutation(self):
        x=fixture();orig=copy.deepcopy(x);run(*x);self.assertEqual(x,orig)
    def test_trigger_second_occurrence(self):
        s,p,r=fixture();s['cuts'][0]['order'].append('second');r['cut'].append(copy.deepcopy(r['cut'][1]));r['cut'][2]['cues'].pop();self.assertIn('COVERAGE_GAP',kinds(run(s,p,r)))
    def test_clue_simultaneous_not_prior(self):
        s,p,r=fixture();r['cut'][0]['cues']=[];r['cut'][1]['cues'].append(dict(anchor='clue',channel='text',from_ms=1,to_ms=3));self.assertIn('PRECEDENCE_MISSING',kinds(run(s,p,r)))
    def test_all_cuts_reviewed(self):
        s,p,r=fixture();s['cuts'].append({'id':'new','order':['first','second'],'intent':'other'});self.assertRaises(ValueError,run,s,p,r)
    def test_policy_unrecognized_channel(self):
        s,p,r=fixture();p['cuts']['cut']['require']=[['scope','imagined']];self.assertRaises(ValueError,run,s,p,r)
    def test_no_quality_claim(self):self.assertFalse(run(*fixture())['actual_audience_observed'])
if __name__=='__main__':unittest.main()
