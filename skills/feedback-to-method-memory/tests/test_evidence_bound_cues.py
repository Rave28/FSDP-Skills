import copy
import hashlib
import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from evidence_bound_cues import screen
from cue_selection import digest

def context():
    return {'schema_version':1,'scope':{'project':'lab','branch':'a','operation':'choose'},'facts':{'live':True},'allowed_moves':['direct','reuse','construct'],'direct_alternative':'direct'}
def cue(cid,move,ref,group='choice',unit='obs'):
    return {'id':cid,'scope':context()['scope'],'move':move,'choice_group':group,'when':{'live':True},'unless':[],'source':ref,'observations':[{'unit':unit,'verdict':'SUPPORT','regime':'LOCAL_CHECKED','when':{},'ref':ref}]}
class EvidenceBound(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name)
        self.c=context();self.q=[cue('first','reuse','a'),cue('other','construct','b','complement','obs2')]
        self.m={'schema_version':1,'sources':{}}
        for key in ('a','b','negative'):
            path=self.root/(key+'.txt');path.write_text(key)
            self.m['sources'][key]={'path':path.name,'sha256':hashlib.sha256(path.read_bytes()).hexdigest()}
    def run_screen(self):return screen(self.c,self.q,self.m,self.root,digest(self.c),digest(self.m))
    def test_matching_sources_keep_distinct_operations(self):
        result=self.run_screen();self.assertEqual([result['cues'][k]['status'] for k in ('first','other')],['OPTIONAL_CANDIDATE']*2);self.assertEqual(result['direct_alternative'],'direct');self.assertFalse(result['automatic_application'])
    def test_revision_change_only_holds_affected_cue(self):
        (self.root/'a.txt').write_text('changed');r=self.run_screen();self.assertEqual(r['cues']['first']['status'],'SOURCE_REVIEW_REQUIRED');self.assertEqual(r['cues']['other']['status'],'OPTIONAL_CANDIDATE');self.assertEqual(r['source_status']['a'],'STALE_SOURCE')
    def test_missing_negative_is_not_discarded(self):
        self.q[0]['observations'].append({'unit':'counter','verdict':'COUNTER','regime':'LOCAL_CHECKED','when':{},'ref':'negative'});self.assertEqual(self.run_screen()['cues']['first']['status'],'REVIEW_COUNTEREVIDENCE');(self.root/'negative.txt').unlink();self.assertEqual(self.run_screen()['cues']['first']['status'],'SOURCE_REVIEW_REQUIRED')
    def test_alternate_group_remains_available(self):
        self.q[1]['choice_group']='choice';self.assertEqual(self.run_screen()['cues']['first']['status'],'COMPARE_ALTERNATIVES');(self.root/'a.txt').unlink();r=self.run_screen();self.assertEqual(r['cues']['other']['status'],'OPTIONAL_CANDIDATE');self.assertEqual(r['choice_conflicts'],{})
    def test_known_nonapplicability_is_preserved(self):
        self.c['facts']['live']=False;(self.root/'a.txt').unlink();self.assertEqual(self.run_screen()['cues']['first']['status'],'NOT_APPLICABLE')
    def test_typed_predicate(self):
        self.c['facts']['live']=1;self.assertEqual(self.run_screen()['cues']['first']['status'],'NOT_APPLICABLE')
    def test_pin_rejects_modified_manifest(self):
        old=digest(self.m);self.m['sources']['a']['sha256']='0'*64
        with self.assertRaises(ValueError):screen(self.c,self.q,self.m,self.root,digest(self.c),old)
    def test_unknown_ref_and_unsafe_path(self):
        self.q[0]['source']='missing';self.assertEqual(self.run_screen()['source_status']['missing'],'UNBOUND_SOURCE');self.m['sources']['a']['path']='../outside'
        with self.assertRaises(ValueError):self.run_screen()
    def test_symlink_not_read(self):
        (self.root/'a.txt').unlink();(self.root/'a.txt').symlink_to(self.root/'b.txt');self.assertEqual(self.run_screen()['source_status']['a'],'UNSAFE_PATH')
if __name__=='__main__':unittest.main()
