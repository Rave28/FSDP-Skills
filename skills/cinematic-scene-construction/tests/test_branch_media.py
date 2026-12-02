import copy,hashlib,sys,tempfile,unittest,wave
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from branch_media import review,digest
class Media(unittest.TestCase):
    def setUp(self):
        self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name)
        (self.root/'v.svg').write_text('<svg xmlns="http://www.w3.org/2000/svg"/>')
        with wave.open(str(self.root/'a.wav'),'wb') as w:w.setparams((1,2,8000,0,'NONE',''));w.writeframes(b'\0\0'*8000)
        self.g={'status':'COMPILED','revision':'r','views':{'0':{'variant':'v','known_after':['f'],'reveals':['f'],'choices':{'continue':'1'},'choice_order':['continue']},'1':{'variant':'v','known_after':['f','g'],'reveals':['f'],'choices':{'continue':'1'},'choice_order':['continue']}}}
        def asset(path,kind):return dict(path=path,kind=kind,sha256=hashlib.sha256((self.root/path).read_bytes()).hexdigest(),facts=['f'],scope='local_preview')
        def entry():return dict(text='A clue.',text_facts=['f'],visual='v',alt='A clue',alt_facts=['f'],audio='a',audio_fallback='Clue sounded',fallback_facts=['f'],audio_budget_ms=1000)
        self.d=dict(graph_sha256=digest(self.g),locales=['en','ar'],assets={'v':asset('v.svg','svg'),'a':asset('a.wav','wav')},variants={'v':{'en':entry(),'ar':entry()}},choice_labels={'continue':{l:{'text':'Continue','facts':[]} for l in ['en','ar']}})
    def tearDown(self):self.t.cleanup()
    def runreview(self):return review(self.g,self.d,self.root)
    def entry(self):return self.d['variants']['v']['ar']
    def test_match(self):
        r=self.runreview();self.assertEqual(r['status'],'MATCH');self.assertEqual(r['assets']['a']['duration_ms'],1000);self.assertEqual(r['view_locale_pairs'],4)
    def test_stale_graph(self):
        self.g['revision']='new';self.assertEqual(self.runreview()['reason'],'GRAPH_MISMATCH')
    def test_missing_locale(self):
        del self.d['variants']['v']['ar'];self.assertEqual(self.runreview()['reason'],'LOCALE_COVERAGE')
    def test_missing_reveal(self):
        self.entry()['text_facts']=[];self.assertEqual(self.runreview()['reason'],'REVEAL_MISSING')
    def test_spoiler_intersection(self):
        self.entry()['text_facts'].append('g');self.assertEqual(self.runreview()['reason'],'PREMATURE_FACT')
    def test_audio_spoiler(self):
        self.d['assets']['a']['facts']=['g'];self.assertEqual(self.runreview()['reason'],'PREMATURE_FACT')
    def test_bad_alt(self):
        self.entry()['alt_facts']=[];self.assertEqual(self.runreview()['reason'],'VISUAL_FALLBACK_MISSING')
    def test_audio_fallback(self):
        self.entry()['fallback_facts']=[];self.assertEqual(self.runreview()['reason'],'AUDIO_FALLBACK_MISSING')
    def test_stale_asset(self):
        (self.root/'v.svg').write_text('<svg/>');self.assertEqual(self.runreview()['reason'],'ASSET_HASH_MISMATCH')
    def test_missing_asset(self):
        (self.root/'a.wav').unlink();self.assertEqual(self.runreview()['reason'],'ASSET_MISSING')
    def test_short_window(self):
        self.entry()['audio_budget_ms']=999;self.assertEqual(self.runreview()['reason'],'AUDIO_WINDOW_EXCEEDED')
    def test_path_escape(self):
        self.d['assets']['a']['path']='../a.wav';self.assertEqual(self.runreview()['reason'],'UNSAFE_PATH')
    def test_wrong_scope(self):
        self.d['assets']['a']['scope']='internal';self.assertEqual(self.runreview()['reason'],'SCOPE_NOT_ADMITTED')
    def test_optional_audio(self):
        for e in self.d['variants']['v'].values():e.update(audio=None,audio_fallback='',fallback_facts=[],audio_budget_ms=None)
        del self.d['assets']['a'];self.assertEqual(self.runreview()['status'],'MATCH')
    def test_unused_asset(self):
        self.d['assets']['extra']=copy.deepcopy(self.d['assets']['a']);self.assertEqual(self.runreview()['reason'],'UNUSED_ASSET')
    def test_invalid_graph(self):
        self.g['status']='PRESENTATION_CONFLICT';self.d['graph_sha256']=digest(self.g);self.assertEqual(self.runreview()['reason'],'GRAPH_NOT_COMPILED')
    def test_audio_kind(self):
        self.entry()['audio']='v';self.assertEqual(self.runreview()['reason'],'ASSET_KIND_MISMATCH')
    def test_no_alt_text(self):
        self.entry()['alt']=' ';self.assertEqual(self.runreview()['reason'],'VISUAL_FALLBACK_MISSING')
    def test_revision_includes_locale(self):
        a=self.runreview()['bundle_revision'];self.entry()['text']='Different prose';self.assertNotEqual(a,self.runreview()['bundle_revision'])
    def test_invalid_pcm(self):
        p=self.root/'a.wav';p.write_bytes(b'not a wav');self.d['assets']['a']['sha256']=hashlib.sha256(p.read_bytes()).hexdigest();self.assertEqual(self.runreview()['reason'],'INVALID_ASSET')
    def test_choice_spoiler(self):
        self.d['choice_labels']['continue']['ar']['facts']=['g'];self.assertEqual(self.runreview()['reason'],'CHOICE_PREMATURE_FACT')
    def test_missing_choice_locale(self):
        del self.d['choice_labels']['continue']['ar'];self.assertEqual(self.runreview()['reason'],'CHOICE_LOCALE_COVERAGE')
    def test_missing_choice(self):
        self.d['choice_labels']={};self.assertEqual(self.runreview()['reason'],'CHOICE_COVERAGE')
    def test_wrong_choice_target(self):
        self.g['views']['0']['choices']['continue']='missing';self.d['graph_sha256']=digest(self.g);self.assertEqual(self.runreview()['reason'],'INVALID_GRAPH')
    def test_choice_text(self):
        self.d['choice_labels']['continue']['ar']['text']='';self.assertEqual(self.runreview()['reason'],'MISSING_CHOICE_TEXT')
    def test_wrong_choice_order(self):
        self.g['views']['0']['choice_order']=[];self.d['graph_sha256']=digest(self.g);self.assertEqual(self.runreview()['reason'],'INVALID_GRAPH')
