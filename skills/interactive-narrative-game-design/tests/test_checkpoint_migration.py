import base64, copy, hashlib, json, sys, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from checkpoint_migration import migrate, digest, sha

# Tiny data-only rendition of the W032 runtime contract; the integration fixture
# separately uses the actual archived HTML and real browser.
MARK='<script id="bundle" type="application/json">'
TEMPLATE=('<html>'+MARK+'__BUNDLE__</script><p>fixed runtime</p></html>').encode()
def html(change=None):
    def view(scene,choices):
        return dict(scene=scene,flags={'closed':scene!='start'},variant=scene,known_before=[],known_after=[],reveals=[],choices=choices,choice_order=list(choices),ending=scene if not choices else None,witness=[])
    g=dict(status='COMPILED',revision='graph-1',start='v0',views={'v0':view('start',{'a':'v1','b':'v2'}),'v1':view('a',{}),'v2':view('b',{})},all_maximal_traces_end=True,unused_variants=[])
    raw=b'<svg xmlns="http://www.w3.org/2000/svg"/>'
    asset=dict(path='assets/card.svg',kind='svg',sha256=sha(raw),facts=[],scope='local_preview')
    m=dict(graph_sha256=digest(g),locales=['en','fr'],assets={'card':asset},variants={k:{l:dict(text=k+' '+l,text_facts=[],visual='card',alt='card',alt_facts=[],audio=None,audio_fallback='',fallback_facts=[],audio_budget_ms=None) for l in ['en','fr']} for k in ['start','a','b']},choice_labels={k:{l:dict(text=k+' '+l,facts=[]) for l in ['en','fr']} for k in ['a','b']})
    b=dict(graph=g,media=m,ui={'en':{'title':'Story'},'fr':{'title':'Histoire'}},embedded={'card':'data:image/svg+xml;base64,'+base64.b64encode(raw).decode()})
    if change:change(b)
    b['media']['graph_sha256']=digest(b['graph'])
    b['revision']=digest({'media':digest(b['media']),'ui':b['ui'],'template':sha(TEMPLATE)})
    return TEMPLATE.replace(b'__BUNDLE__',json.dumps(b,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()),b['revision']
class MigrationTests(unittest.TestCase):
    def run_case(self,change=None,history=None,**kwargs):
        old,rev=html();new,nrev=html(change);cp={'revision':rev,'history':['a'] if history is None else history};cp.update(kwargs.pop('checkpoint_changes',{}));r=migrate(old,new,cp,kwargs.pop('old_sha',sha(old)),kwargs.pop('new_sha',sha(new)));return r,nrev
    def test_unvisited_locale_edit_preserved(self):
        r,rev=self.run_case(lambda b:b['media']['variants']['b']['fr'].update(text='new B'));self.assertEqual(r['status'],'PREFIX_PRESERVED');self.assertEqual(r['checkpoint'],{'revision':rev,'history':['a']})
    def test_current_locale_edit_not_preserved(self):
        r,_=self.run_case(lambda b:b['media']['variants']['a']['fr'].update(text='new A'));self.assertEqual(r['status'],'REVIEW_REQUIRED');self.assertEqual(r['first_changed_frame'],1);self.assertIsNone(r['checkpoint'])
    def test_past_edit(self):
        r,_=self.run_case(lambda b:b['media']['variants']['start']['en'].update(text='new start'));self.assertEqual(r['first_changed_frame'],0)
    def test_choice_order(self):
        r,_=self.run_case(lambda b:b['graph']['views']['v0'].update(choice_order=['b','a']));self.assertEqual(r['status'],'REVIEW_REQUIRED')
    def test_changed_choice_label(self):
        r,_=self.run_case(lambda b:b['media']['choice_labels']['a']['fr'].update(text='different'));self.assertEqual(r['status'],'REVIEW_REQUIRED')
    def test_changed_world_effect(self):
        r,_=self.run_case(lambda b:b['graph']['views']['v1']['flags'].update(closed=False));self.assertEqual(r['first_changed_frame'],1)
    def test_changed_disclosure(self):
        r,_=self.run_case(lambda b:b['graph']['views']['v1'].update(known_after=['secret'],reveals=['secret']));self.assertEqual(r['status'],'REVIEW_REQUIRED')
    def test_internal_view_ids_can_change(self):
        def rename(b):
            v=b['graph']['views'];v['new-a']=v.pop('v1');v['v0']['choices']['a']='new-a'
        r,_=self.run_case(rename);self.assertEqual(r['status'],'PREFIX_PRESERVED')
    def test_wrong_checkpoint_revision(self):
        with self.assertRaises(ValueError):self.run_case(checkpoint_changes={'revision':'old'})
    def test_invalid_history(self):
        with self.assertRaises(ValueError):self.run_case(history=['missing'])
    def test_wrong_requested_target(self):
        with self.assertRaises(ValueError):self.run_case(new_sha='0'*64)
    def test_missing_embedded_asset(self):
        with self.assertRaises(ValueError):self.run_case(lambda b:b['embedded'].clear())
    def test_asset_content_mismatch(self):
        with self.assertRaises(ValueError):self.run_case(lambda b:b['embedded'].update(card='data:image/svg+xml;base64,eA=='))
    def test_changed_runtime(self):
        o,rev=html();n=o.replace(b'fixed runtime',b'new runtime');
        with self.assertRaises(ValueError):migrate(o,n,{'revision':rev,'history':[]},sha(o),sha(n))
    def test_checkpoint_extra_fields_rejected(self):
        with self.assertRaises(ValueError):self.run_case(checkpoint_changes={'flags':{}})
    def test_no_history_start_still_protected(self):
        r,_=self.run_case(lambda b:b['media']['variants']['start']['en'].update(text='changed'),history=[]);self.assertEqual(r['first_changed_frame'],0)
    def test_changed_current_ending(self):
        r,_=self.run_case(lambda b:b['graph']['views']['v1'].update(ending='other'));self.assertEqual(r['status'],'REVIEW_REQUIRED')
    def test_ui_change_conservative_review(self):
        r,_=self.run_case(lambda b:b['ui']['en'].update(title='changed'));self.assertEqual(r['status'],'REVIEW_REQUIRED')
    def test_same_bytes(self):
        r,_=self.run_case();self.assertEqual(r['status'],'PREFIX_PRESERVED');self.assertEqual(r['future_scope'],'NOT_CERTIFIED')
if __name__=='__main__':unittest.main()
