import copy,json,sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from curriculum_delivery import plan

def case():
    return {'revision':'R1','concepts':{'G':[],'J':['G']},'targets':['G','J'],'min_delay':60,
        'stages':[{'id':'grain','skip_entry':['G'],'options':[{'id':'g','minutes':10,'needs':[],'covers':['G'],'resources':['text'],'locales':['en','ar'],'exposes':['worked'],'materials':['g']} ]},
                  {'id':'join','skip_entry':[],'options':[{'id':'j','minutes':15,'needs':['G'],'covers':['J'],'resources':['text'],'locales':['en','ar'],'exposes':['practice'],'materials':['j']}]}],
        'bank':[{'id':f,'family':f,'minutes':5,'targets':['G','J'],'resources':['text'],'locales':['en','ar'],'materials':[f]} for f in ['F1','F2','F3']],
        'routes':[{'id':'entry','locale':'en','resources':['text'],'entry':{},'exposed':[],'history_complete':True,'sessions':[[0,40],[100,15]]},
                  {'id':'fast','locale':'ar','resources':['text'],'entry':{'G':'rubric-G'},'exposed':['F1'],'history_complete':True,'sessions':[[0,25],[100,15]]}]}
class Tests(unittest.TestCase):
    def test_common_pair(self):
        r=plan(case()); self.assertEqual(r['status'],'PLANNED_COMMON_PAIR'); self.assertEqual([r['immediate_family'],r['delayed_family']],['F2','F3'])
    def test_skip_entry(self):
        r=plan(case()); self.assertEqual([x['id'] for x in r['routes']['fast']['activities']],['j','F2','F3']); self.assertEqual(r['routes']['fast']['entry_evidence'],{'G':'rubric-G'})
    def test_novice_preserved(self):
        self.assertEqual([x['id'] for x in plan(case())['routes']['entry']['activities']],['g','j','F2','F3'])
    def test_prerequisites_not_magic(self):
        d=case();d['stages'].reverse();self.assertEqual(plan(d)['status'],'NO_COMMON_PAIR_IN_MENU')
    def test_reserved_family_taught(self):
        d=case();d['stages'][1]['options'][0]['exposes']=['F2'];self.assertEqual(plan(d)['status'],'NO_COMMON_PAIR_IN_MENU')
    def test_alternative_avoids_exposure(self):
        d=case();alt=copy.deepcopy(d['stages'][1]['options'][0]);d['stages'][1]['options'][0]['exposes']=['F2'];alt['id']='j2';alt['minutes']=16;d['stages'][1]['options'].append(alt);r=plan(d);self.assertEqual(r['routes']['entry']['activities'][1]['id'],'j2')
    def test_unknown_history(self):
        d=case();d['routes'][0]['history_complete']=False;self.assertEqual(plan(d)['status'],'CONDITIONAL_EXPOSURE_HISTORY')
    def test_inaccessible_material(self):
        d=case();d['stages'][0]['options'][0]['resources']=['video'];self.assertEqual(plan(d)['status'],'NO_COMMON_PAIR_IN_MENU')
    def test_language_missing(self):
        d=case();d['bank'][1]['locales']=['en'];self.assertEqual(plan(d)['status'],'NO_COMMON_PAIR_IN_MENU')
    def test_time_budget(self):
        d=case();d['routes'][0]['sessions']=[[0,25]];self.assertEqual(plan(d)['status'],'NO_COMMON_PAIR_IN_MENU')
    def test_delay_measured_from_end(self):
        d=case();d['min_delay']=200;self.assertEqual(plan(d)['status'],'NO_COMMON_PAIR_IN_MENU')
    def test_delayed_later(self):
        r=plan(case());a=r['routes']['entry']['activities'];self.assertGreaterEqual(a[-1]['start']-a[-2]['end'],60)
    def test_same_family_alias(self):
        d=case();d['bank'][2]['family']='F2';self.assertEqual(plan(d)['status'],'NO_COMMON_PAIR_IN_MENU')
    def test_unknown_target(self):
        d=case();d['targets']=['typo'];self.assertRaises(ValueError,plan,d)
    def test_bad_entry_closure(self):
        d=case();d['routes'][1]['entry']={'J':'E'};self.assertRaises(ValueError,plan,d)
    def test_cycle(self):
        d=case();d['concepts']['G']=['J'];self.assertRaises(ValueError,plan,d)
    def test_overlap_sessions(self):
        d=case();d['routes'][0]['sessions']=[[0,40],[39,20]];self.assertRaises(ValueError,plan,d)
    def test_non_integer_duration(self):
        d=case();d['bank'][0]['minutes']=True;self.assertRaises(ValueError,plan,d)
    def test_missing_goal_assessment(self):
        d=case();d['bank'][1]['targets']=['G'];self.assertEqual(plan(d)['status'],'NO_COMMON_PAIR_IN_MENU')
    def test_no_mastery_claim(self):
        self.assertIn('not demonstrated learning',plan(case())['limits'])
    def test_route_specific_variants(self):
        d=case();alt=copy.deepcopy(d['bank'][1]);alt['id']='F2-ar';alt['locales']=['ar'];d['bank'][1]['locales']=['en'];d['bank'].append(alt);r=plan(d);self.assertEqual(r['status'],'PLANNED_COMMON_PAIR');self.assertEqual(r['routes']['entry']['activities'][-2]['id'],'F2');self.assertEqual(r['routes']['fast']['activities'][-2]['id'],'F2-ar')
    def test_variant_target_mismatch(self):
        d=case();alt=copy.deepcopy(d['bank'][1]);alt['id']='F2-alt';alt['targets']=['G'];d['bank'].append(alt);self.assertRaises(ValueError,plan,d)
