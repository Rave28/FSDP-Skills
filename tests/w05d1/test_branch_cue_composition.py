"""Actual compiled historical graph and new original cue; declared semantics only."""
import base64, copy, hashlib, json, math, struct, sys, tempfile, unittest, wave
from pathlib import Path
from fractions import Fraction
ROOT=Path(__file__).resolve().parents[2]
C=ROOT/'skills/cinematic-scene-construction'; I=ROOT/'skills/interactive-narrative-game-design'; M=ROOT/'skills/musical-structure-and-composition'
for p in (C/'scripts',I/'scripts',M/'scripts',M/'tests'): sys.path.insert(0,str(p))
from presentations import compile_views, replay
from branch_media import review, digest
from checkpoint_migration import migrate, sha
from locale_timing import schedule
from test_export_clock import check_exports, original_cue
import score

def load(p):return json.loads(p.read_text())
TEMPLATE=b'<html><script id="bundle" type="application/json">__BUNDLE__</script><p>Data-only fixture; no player runtime.</p></html>'

def packet(g,m,root):
    embedded={k:'data:audio/wav;base64,'+base64.b64encode((root/a['path']).read_bytes()).decode() for k,a in m['assets'].items()}
    ui={l:{'title':'Fictional scene'} for l in m['locales']}
    rev=digest({'media':digest(m),'ui':ui,'template':sha(TEMPLATE)})
    b=dict(graph=g,media=m,ui=ui,embedded=embedded,revision=rev)
    return TEMPLATE.replace(b'__BUNDLE__',json.dumps(b,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()),rev


def make_wave(path, data):
    # Simple deterministic synthetic tone from original note durations. No listening or player claim.
    model=score.validate(data);rate=8000;frames=[]
    for bar in model['parts'][0]['measures']:
        for p,d in bar:
            count=Fraction(rate*60,model['tempo'])*d
            if count.denominator!=1:raise ValueError('fixture needs integer sample spans')
            n=int(count);freq=0 if p is None else 440*2**((score.pitch(p)[3]-69)/12)
            frames.extend(0 if p is None else round(1800*math.sin(2*math.pi*freq*i/rate)) for i in range(n))
    with wave.open(str(path),'wb') as w:
        w.setparams((1,2,rate,0,'NONE',''));w.writeframes(struct.pack('<'+'h'*len(frames),*frames))
    return len(frames)


class BranchCue(unittest.TestCase):
    def setUp(self):
        self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name)
        self.story=load(I/'examples/convergent-knowledge.json');self.g=compile_views(self.story)
        self.media=load(C/'examples/branch-media.json');self.cue=original_cue()
        self.frames=make_wave(self.root/'cue.wav',self.cue)
    def tearDown(self):self.t.cleanup()
    def bind(self,variant='question',facts=(),budget=2000,media=None,path='cue.wav'):
        m=self.media if media is None else media
        m['assets']['cue']=dict(path=path,kind='wav',sha256=sha((self.root/path).read_bytes()),facts=list(facts),scope='local_preview')
        alt={'en':'Two tones, then silence.','fr':'Deux notes, puis le silence.','ar':'\u0646\u063a\u0645\u062a\u0627\u0646 \u062b\u0645 \u0635\u0645\u062a.'}
        for l,e in m['variants'][variant].items():e.update(audio='cue',audio_fallback=alt[l],fallback_facts=list(facts),audio_budget_ms=budget)
        return m
    def test_compiled_graph_reproduces_archived_graph(self):
        self.assertEqual(self.g,load(C/'examples/branch-view-graph.json'))
        self.assertEqual(len(self.g['views']),9);self.assertTrue(self.g['all_maximal_traces_end'])
        self.assertEqual({v['ending'] for v in self.g['views'].values() if v['ending']},{'invitation','space','question'})
        self.assertEqual(review(self.g,self.media,self.root)['view_locale_pairs'],27)
    def test_same_scene_does_not_mean_same_knowledge(self):
        a=replay(self.g,self.g['revision'],['read','from_ledger','defer']);b=replay(self.g,self.g['revision'],['look','from_window','defer'])
        self.assertEqual(a['variant'],b['variant']);self.assertNotEqual(a['known_after'],b['known_after']);self.assertFalse(set(a['known_after'])&set(b['known_after']))
        with self.assertRaises(ValueError):replay(self.g,self.g['revision'],['look','from_window','invite'])
    def test_original_score_and_pcm_fit_exactly(self):
        self.assertEqual(check_exports(self.cue,self.root/'score'),2000);self.assertEqual(self.frames,16000)
        self.bind();out=review(self.g,self.media,self.root)
        self.assertEqual(out['status'],'MATCH');self.assertEqual(out['assets']['cue']['duration_ms'],2000)
    def test_same_duration_does_not_permit_other_path_fact(self):
        self.bind(facts=('invitation_meaning',));self.assertEqual(review(self.g,self.media,self.root)['reason'],'PREMATURE_FACT')
    def test_one_millisecond_over_budget(self):
        self.bind(budget=1999);self.assertEqual(review(self.g,self.media,self.root)['reason'],'AUDIO_WINDOW_EXCEEDED')
    def test_changed_audio_same_duration_invalidates_old_binding(self):
        self.bind();other=copy.deepcopy(self.cue);other['parts'][0]['measures'][0][1][0]='G4'
        self.assertEqual(make_wave(self.root/'cue.wav',other),self.frames)
        self.assertEqual(review(self.g,self.media,self.root)['reason'],'ASSET_HASH_MISMATCH')
        self.media['assets']['cue']['sha256']=sha((self.root/'cue.wav').read_bytes())
        self.assertEqual(review(self.g,self.media,self.root)['status'],'MATCH')
    def test_unvisited_media_revision_preserves_current_prefix(self):
        old,rev=packet(self.g,self.media,self.root);newmedia=self.bind('space',media=copy.deepcopy(self.media));self.assertEqual(review(self.g,newmedia,self.root)['status'],'MATCH')
        new,nrev=packet(self.g,newmedia,self.root);h=['read','from_ledger'];out=migrate(old,new,{'revision':rev,'history':h},sha(old),sha(new))
        self.assertEqual(out['status'],'PREFIX_PRESERVED');self.assertEqual(out['checkpoint'],{'revision':nrev,'history':h});self.assertEqual(out['future_scope'],'NOT_CERTIFIED')
    def test_previously_presented_media_revision_requires_review(self):
        self.bind('ledger');self.assertEqual(review(self.g,self.media,self.root)['status'],'MATCH');old,rev=packet(self.g,self.media,self.root)
        other=copy.deepcopy(self.cue);other['parts'][0]['measures'][0][1][0]='G4';make_wave(self.root/'cue.wav',other)
        self.media['assets']['cue']['sha256']=sha((self.root/'cue.wav').read_bytes());self.assertEqual(review(self.g,self.media,self.root)['status'],'MATCH')
        new,_=packet(self.g,self.media,self.root);out=migrate(old,new,{'revision':rev,'history':['read','from_ledger']},sha(old),sha(new))
        self.assertEqual(out['status'],'REVIEW_REQUIRED');self.assertEqual(out['first_changed_frame'],1);self.assertIsNone(out['checkpoint'])
    def test_graph_revision_must_be_recompiled_not_relabelled(self):
        self.story['story']['nodes']['arrival']['text']+=' Different prose.';new=compile_views(self.story)
        self.assertNotEqual(new['revision'],self.g['revision']);self.assertEqual(review(new,self.media,self.root)['reason'],'GRAPH_MISMATCH')
    def test_measured_duration_is_consumed_by_fixed_order_timing(self):
        self.bind();duration=review(self.g,self.media,self.root)['assets']['cue']['duration_ms']
        spec={'duration_ms':3000,'min_gap_ms':100,'locale':'en','cues':[{'id':'cue','claim_ids':['neutral'],'earliest_ms':0,'latest_end_ms':2000,'duration_upper_ms':duration,'basis':'measured'},{'id':'next','claim_ids':['next'],'earliest_ms':2000,'latest_end_ms':3000,'duration_upper_ms':900,'basis':'bounded_estimate'}]}
        out=schedule(spec);self.assertEqual(out['status'],'CONDITIONAL_FIT');self.assertEqual(out['schedule'][1]['end_ms'],3000)
        spec['cues'][1]['duration_upper_ms']=901;bad=schedule(spec);self.assertEqual(bad['status'],'INFEASIBLE_FIXED_ORDER');self.assertEqual(bad['obstruction']['shortfall_ms'],1)

if __name__=='__main__':unittest.main()
