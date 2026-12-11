import copy
import json
from pathlib import Path
import unittest
from prompt_library import digest, is_menu_request, menu, propose_update, resolve, validate

STARTERS = Path(__file__).resolve().parents[1]/'references/prompt-starters.json'


class PromptLibraryTests(unittest.TestCase):
    def setUp(self):
        self.r = json.loads(STARTERS.read_text(encoding='utf-8'))
        self.custom = dict(schema=1, registry_id='personal', scope='project-a', revision=1,
                           entries=copy.deepcopy(self.r['entries'][:1]))

    def test_exact_aliases_only(self):
        for x in ('/prompts',' PROMPTS ','prompt library','\u0628\u0631\u0648\u0645\u0628\u062a\u0627\u062a','biblioth\u00e8que de prompts'):
            self.assertTrue(is_menu_request(x))
        for x in ('write prompts','"/prompts"','/prompts now','continue'):
            self.assertFalse(is_menu_request(x))

    def test_starters_exact_text_and_language(self):
        for lang in ('ar','en','fr'):
            m=menu(self.r,['public'],lang)
            self.assertEqual(len(m['items']),6)
            self.assertEqual(m['selection_effect'],'PREVIEW_ONLY')
            self.assertFalse(m['execution_performed'])
            for row,e in zip(m['items'],self.r['entries']):
                self.assertEqual(row['prompt'],e['variants'][lang]['prompt'])
                out=resolve(self.r,['public'],row['binding'])
                self.assertEqual(out['prompt'],row['prompt']);self.assertFalse(out['execution_performed']);self.assertFalse(out['authority_granted'])

    def test_filter_and_locale_fallback(self):
        self.assertEqual(len(menu(self.r,['public'],'fr','continuity')['items']),2)
        self.custom['entries'][0]['variants']={'fr':{'title':'Titre','prompt':'Texte exact'}}
        self.assertEqual(menu(self.custom,['project-a'],'ar')['items'][0]['binding']['locale'],'fr')

    def test_scope_and_cross_registry_binding(self):
        with self.assertRaises(ValueError): menu(self.custom,['project-b'],'en')
        b=menu(self.r,['public'],'en')['items'][0]['binding']
        with self.assertRaises(ValueError): resolve(self.custom,['project-a'],b)

    def test_changed_removed_and_unrelated(self):
        b=menu(self.r,['public'],'en')['items'][0]['binding']; other=copy.deepcopy(self.r)
        other['revision']+=1;other['entries'][1]['variants']['en']['prompt']='Unrelated edit'
        self.assertEqual(resolve(other,['public'],b)['status'],'REQUEST_READY')
        other['entries'][0]['variants']['en']['prompt']='Changed'
        self.assertEqual(resolve(other,['public'],b)['status'],'REFRESH_SELECTION')
        del other['entries'][0]
        self.assertEqual(resolve(other,['public'],b)['status'],'REFRESH_SELECTION')

    def test_update_is_proposal_and_stale_write_rejected(self):
        e=copy.deepcopy(self.custom['entries'][0]);e['variants']['en']['prompt']='exact {literal} text\n'
        u=propose_update(self.custom,['project-a'],digest(self.custom),'put',e)
        self.assertFalse(u['saved']);self.assertEqual(u['registry']['revision'],2)
        self.assertNotEqual(self.custom,u['registry']);self.assertEqual(u['registry']['entries'][0],e)
        with self.assertRaises(ValueError): propose_update(u['registry'],['project-a'],digest(self.custom),'put',e)
        v=propose_update(u['registry'],['project-a'],u['sha256'],'remove',{'id':e['id']})
        self.assertEqual(v['registry']['entries'],[])
        with self.assertRaises(ValueError): propose_update(self.r,['public'],digest(self.r),'put',e)

    def test_invalid_data_and_duplicate_ids(self):
        r=copy.deepcopy(self.r);r['entries'].append(r['entries'][0])
        with self.assertRaises(ValueError): validate(r)
        r=copy.deepcopy(self.r);r['revision']=True
        with self.assertRaises(ValueError): validate(r)
        r=copy.deepcopy(self.r);r['entries'][0]['variants']['en']['prompt']=' '
        with self.assertRaises(ValueError): validate(r)

if __name__=='__main__': unittest.main()
