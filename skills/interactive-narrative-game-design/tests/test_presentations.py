import copy,sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from presentations import compile_views,replay

def variant(id,known=(),unknown=(),requires=(),reveals=(),when=None):
    return dict(id=id,when=when or {},known=list(known),unknown=list(unknown),requires=list(requires),reveals=list(reveals))
def fixture():
    def c(i,to):return dict(id=i,label=i,to=to)
    def n(*cs):return dict(text='scene',choices=list(cs))
    story=dict(flags=['light'],start='start',nodes={'start':n(c('listen','clue'),c('skip','join')),'clue':n(c('continue','join')),'join':n(c('use','end'),c('wait','pause')),'end':dict(text='end',ending='return'),'pause':dict(text='pause',ending='pause')})
    return dict(story=story,facts=['signal'],initial_known=[],variants={'start':[variant('start')],'clue':[variant('clue',reveals=['signal'])],'join':[variant('informed',known=['signal'],requires=['signal']),variant('uninformed',unknown=['signal'])],'end':[variant('return',requires=['signal'])],'pause':[variant('pause')]},choice_requires={i:(['signal'] if i=='use' else []) for i in ['listen','skip','continue','use','wait']})
class Views(unittest.TestCase):
    def test_convergence(self):
        r=compile_views(fixture());self.assertEqual(r['status'],'COMPILED');j=[v for v in r['views'].values() if v['scene']=='join'];self.assertEqual(len(j),2);self.assertEqual(j[0]['flags'],j[1]['flags']);self.assertEqual({v['variant'] for v in j},{'informed','uninformed'});self.assertEqual({tuple(v['choices']) for v in j},{('use','wait'),('wait',)})
    def test_replay(self):
        r=compile_views(fixture());v=replay(r,r['revision'],['listen','continue','use']);self.assertEqual(v['ending'],'return')
    def test_wrong_path(self):
        r=compile_views(fixture());self.assertRaises(ValueError,replay,r,r['revision'],['skip','use'])
    def test_stale_revision(self):
        r=compile_views(fixture());self.assertRaises(ValueError,replay,r,'old',[])
    def test_leak(self):
        d=fixture();d['variants']['join'][1]['requires']=['signal'];r=compile_views(d);self.assertEqual(r['status'],'PRESENTATION_CONFLICT');self.assertEqual(r['reason'],'UNKNOWN_REQUIRED_FACT');self.assertEqual(r['history'],['skip'])
    def test_no_variant(self):
        d=fixture();d['variants']['join'].pop();self.assertEqual(compile_views(d)['reason'],'MISSING_VARIANT')
    def test_overlap(self):
        d=fixture();d['variants']['join'][1]['unknown']=[];self.assertEqual(compile_views(d)['reason'],'AMBIGUOUS_VARIANT')
    def test_duplicate_variant(self):
        d=fixture();d['variants']['clue'][0]['id']='start';self.assertRaises(ValueError,compile_views,d)
    def test_unknown_fact(self):
        d=fixture();d['variants']['clue'][0]['reveals']=['no'];self.assertRaises(ValueError,compile_views,d)
    def test_missing_choice_contract(self):
        d=fixture();del d['choice_requires']['wait'];self.assertRaises(ValueError,compile_views,d)
    def test_dead_end(self):
        d=fixture();d['choice_requires']['wait']=['signal'];self.assertEqual(compile_views(d)['reason'],'NO_AVAILABLE_CHOICE')
    def test_cycle(self):
        d=fixture();d['story']['nodes']['join']['choices'].append({'id':'loop','label':'loop','to':'join'});d['choice_requires']['loop']=[];self.assertFalse(compile_views(d)['all_maximal_traces_end'])
    def test_guard_type(self):
        d=fixture();d['variants']['clue'][0]['when']={'light':1};self.assertRaises(ValueError,compile_views,d)
    def test_duplicate_fact(self):
        d=fixture();d['facts']=['signal','signal'];self.assertRaises(ValueError,compile_views,d)
    def test_source_change(self):
        d=fixture();a=compile_views(d);d['story']['nodes']['join']['text']='revised';self.assertNotEqual(a['revision'],compile_views(d)['revision'])
    def test_knowledge_is_not_world_flag(self):
        d=fixture();d['story']['initial']={'light':True};d['variants']['join'][1]['requires']=['signal'];self.assertEqual(compile_views(d)['reason'],'UNKNOWN_REQUIRED_FACT')
    def test_post_end(self):
        r=compile_views(fixture());self.assertRaises(ValueError,replay,r,r['revision'],['skip','wait','use'])
    def test_initial_known(self):
        d=fixture();d['initial_known']=['signal'];r=compile_views(d);self.assertEqual(r['status'],'COMPILED');self.assertEqual(len([v for v in r['views'].values() if v['scene']=='join']),1)
    def test_unknown_and_known_overlap(self):
        d=fixture();d['variants']['join'][0]['unknown']=['signal'];self.assertRaises(ValueError,compile_views,d)
    def test_duplicate_reveals(self):
        d=fixture();d['variants']['clue'][0]['reveals']=['signal','signal'];self.assertRaises(ValueError,compile_views,d)
    def test_authored_order(self):
        d=fixture();d['story']['nodes']['start']['choices'].reverse();r=compile_views(d);self.assertEqual(r['views']['v0']['choice_order'],['skip','listen'])
