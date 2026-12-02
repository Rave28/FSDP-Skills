import unittest,json,sys
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R/'scripts'))
from scene_cut import solve,render_html,render_srt,stamp

def load():return json.loads((R/'examples/when-the-rain-arrives.json').read_text())
class TestScene(unittest.TestCase):
    def test_two_cuts(self):
        r=solve(load());a,b=r['cuts'].values();self.assertEqual(a['duration_ms'],40000);self.assertEqual(b['duration_ms'],40000);self.assertEqual(a['covered_claims'],b['covered_claims']);self.assertNotEqual(a['timeline'][0]['shot_id'],b['timeline'][0]['shot_id']);self.assertFalse(r['actual_footage_created'])
    def test_labels(self):
        d=load();d['shots'][0]['label']='ILLUSTRATION';self.assertRaises(ValueError,solve,d);d['shots'][0]['label']='ILLUSTRATION | NOT MODEL ONLY';self.assertRaises(ValueError,solve,d)
    def test_anchor(self):
        d=load();d['shots'][0]['evidence'][0]['to_ms']=999;self.assertRaises(ValueError,solve,d)
    def test_evidence_class(self):
        d=load();d['claims'][0]['kind']='observed';self.assertRaises(ValueError,solve,d)
    def test_permission(self):
        d=load();d['assets'][0]['declared_preview_permission']=False;self.assertRaises(ValueError,solve,d)
    def test_required_coverage(self):
        d=load();d['cuts'][0]['order'].remove('early');self.assertRaises(ValueError,solve,d)
    def test_html_and_subtitles(self):
        d=load();d['shots'][0]['narration']='<script>alert(1)</script>';r=solve(d);h=render_html(r);self.assertNotIn('<script>',h);self.assertIn('&lt;script&gt;',h);s=render_srt(r['cuts']['chronological']);self.assertIn('00:00:00,000 --> 00:00:06,000',s);self.assertIn('00:00:36,000 --> 00:00:40,000',s);self.assertEqual(stamp(3600123,True),'01:00:00,123')
if __name__=='__main__':unittest.main()
