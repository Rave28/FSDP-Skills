"""Soundscape endpoint and branch-media composition, with original synthetic PCM."""
import copy, hashlib, json, sys, tempfile, unittest, wave
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
S=ROOT/'skills/soundscape-and-spatial-listening-design'
C=ROOT/'skills/cinematic-scene-construction'
I=ROOT/'skills/interactive-narrative-game-design'
for p in (S/'scripts', C/'scripts', I/'scripts'):sys.path.insert(0,str(p))
from soundscape import solve, render
from presentations import compile_views,replay
from branch_media import review

def load(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def ring_scene():
    d=load(S/'examples/ribbon-listening.json')
    focus=copy.deepcopy(d['cues'][0]);texture=copy.deepcopy(d['cues'][1]);d['listeners']=[{'id':'left','mix':[1,0]},{'id':'right','mix':[0,1]}]
    rings=[]
    for i,t in enumerate([0,2,4]):
        cue=copy.deepcopy(focus);cue.update(id='ring'+str(i+1),duration=1,preferred_start=t,options=[{'start':t,'gains':[1,1]}],caption='Ring '+str(i+1));rings.append(cue)
    texture.update(duration=3,options=[{'start':0,'gains':[1,1]},{'start':0,'gains':[1,0]},{'start':6,'gains':[1,0]}],caption='Low texture after the three rings')
    d['cues']=rings+[texture];return d

class SoundscapeBranch(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name)
        self.d=ring_scene();self.r=solve(self.d);self.path=self.root/'selected.wav'
        render(self.d,self.r['selected']['assignment'],self.path)
        self.g=compile_views(load(I/'examples/convergent-knowledge.json'));self.m=load(C/'examples/branch-media.json')
    def tearDown(self):self.tmp.cleanup()
    def bind(self,variant='ledger',budget=3000):
        facts=['invitation_meaning'];self.m['assets']['rings']={'path':'selected.wav','kind':'wav','sha256':sha(self.path),'facts':facts,'scope':'local_preview'}
        fallbacks={'en':'Three rings, then a lower tone. The rings invite a reply, not a farewell.', 'fr':'Trois sonneries, puis un son grave. Elles invitent a repondre, ce ne sont pas des adieux.', 'ar':'\u062b\u0644\u0627\u062b \u0631\u0646\u0627\u062a \u062b\u0645 \u0646\u063a\u0645\u0629 \u0645\u0646\u062e\u0641\u0636\u0629. \u0627\u0644\u0631\u0646\u0627\u062a \u062f\u0639\u0648\u0629 \u0644\u0644\u0631\u062f \u0648\u0644\u064a\u0633\u062a \u0648\u062f\u0627\u0639\u0627.'}
        for l,e in self.m['variants'][variant].items():e.update(audio='rings',audio_fallback=fallbacks[l],fallback_facts=facts[:],audio_budget_ms=budget)
    def test_selected_temporal_separation_and_actual_asset(self):
        self.assertFalse(self.r['first_offered']['audit']['feasible']);self.assertEqual(self.r['feasible_count'],1);self.assertEqual(self.r['selected']['assignment']['texture'][0],6)
        self.bind();r=review(self.g,self.m,self.root);self.assertEqual(r['status'],'MATCH');self.assertEqual(r['assets']['rings']['duration_ms'],3000);self.assertEqual(r['assets']['rings']['channels'],2)
    def test_missing_fallback_for_one_locale(self):
        self.bind();self.m['variants']['ledger']['ar']['audio_fallback']='';self.assertEqual(review(self.g,self.m,self.root)['reason'],'AUDIO_FALLBACK_MISSING')
    def test_hidden_fact_on_converged_variant(self):
        self.bind('question');self.assertEqual(review(self.g,self.m,self.root)['reason'],'PREMATURE_FACT')
    def test_silent_legal_path_and_disclosure_before_choice(self):
        self.bind();self.assertEqual(review(self.g,self.m,self.root)['status'],'MATCH');v=replay(self.g,self.g['revision'],['read','from_ledger']);self.assertIn('invite',v['choices']);self.assertIn('invitation_meaning',v['known_after']);self.assertEqual(replay(self.g,self.g['revision'],['read','from_ledger','invite'])['ending'],'invitation')
        for e in self.m['variants']['ledger'].values():e['text_facts']=[]
        self.assertEqual(review(self.g,self.m,self.root)['reason'],'REVEAL_MISSING')
    def test_equal_duration_changed_mix_does_not_validate_stale_hash(self):
        self.bind();old=sha(self.path);render(self.d,self.r['first_offered']['assignment'],self.path)
        self.assertNotEqual(sha(self.path),old)
        with wave.open(str(self.path),'rb') as w:self.assertEqual(w.getnframes(),48000)
        self.assertEqual(review(self.g,self.m,self.root)['reason'],'ASSET_HASH_MISMATCH')
    def test_one_ms_shorter_window_is_not_feasible(self):
        self.bind(budget=2999);self.assertEqual(review(self.g,self.m,self.root)['reason'],'AUDIO_WINDOW_EXCEEDED')

if __name__=='__main__':unittest.main()
