"""Exposed development cases, not isolated behavioral experiments."""
import copy,json,tempfile,unittest,itertools,hashlib
from pathlib import Path
from retained_support import evaluate,digest,Invalid

H=lambda x:hashlib.sha256(x).hexdigest()
class SupportTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)
        self.scope={'project':'P','branch':'B','goal':'threshold'}
        self.write('a.json',{'cost':6,'advance':2,'opening':4});self.write('w.txt','reviewed fixed-order proof');self.write('history.txt','closed negative comparison')
        self.raw=H((self.root/'a.json').read_bytes());self.core=digest({'cost':6,'advance':2});self.w=H((self.root/'w.txt').read_bytes());self.h=H((self.root/'history.txt').read_bytes())
        facts={'raw':{'source':'model','mode':'BYTES','keys':[],'fields':[]},'core':{'source':'model','mode':'JSON_FIELDS','keys':['cost','advance','opening'],'fields':['cost','advance']},'proof':{'source':'witness','mode':'BYTES','keys':[],'fields':[]},'history':{'source':'history','mode':'BYTES','keys':[],'fields':[]}}
        threshold={'property':'minimum','value':4,'unit':'CU'}
        self.c={'schema_version':1,'scope':self.scope,'facts':facts,'claims':{
            'threshold':{'claim':threshold,'routes':[self.route('full',{'raw':self.raw,'proof':self.w}),self.route('core',{'core':self.core,'proof':self.w})]},
            'instance':{'claim':{'property':'old instance','input':self.raw},'routes':[self.route('full',{'raw':self.raw,'proof':self.w},{'threshold':digest(threshold)})]},
            'history':{'claim':{'property':'historical tie'},'routes':[self.route('history',{'history':self.h},witness='history')]}}}
    def route(self,id,facts,deps=None,witness='proof'):return {'id':id,'facts':facts,'depends':deps or {},'witness':witness}
    def write(self,n,v):
        (self.root/n).write_text(json.dumps(v,sort_keys=True) if isinstance(v,dict) else v)
    def snap(self):
        return {'schema_version':1,'scope':self.scope,'sources':{k:{'state':'ADMITTED','path':p,'sha256':H((self.root/p).read_bytes()),'ref':'local:'+p} for k,p in [('model','a.json'),('witness','w.txt'),('history','history.txt')]}}
    def runcheck(self,s=None,c=None):
        s=self.snap() if s is None else s;c=self.c if c is None else c
        return evaluate(c,s,self.root,digest(c),digest(s))
    def status(self,r,k):return r['claims'][k]['status']
    def test_original_both_routes(self):
        r=self.runcheck();self.assertEqual(r['claims']['threshold']['matched_routes'],['full','core']);self.assertEqual(self.status(r,'instance'),'RETAINED_DECLARED_SUPPORT')
    def test_changed_irrelevant_field_retains_property_not_instance(self):
        self.write('a.json',{'cost':6,'advance':2,'opening':5});r=self.runcheck()
        self.assertEqual(r['claims']['threshold']['matched_routes'],['core']);self.assertEqual(self.status(r,'instance'),'REVIEW_REQUIRED');self.assertEqual(self.status(r,'history'),'RETAINED_DECLARED_SUPPORT')
    def test_relevant_field_change(self):
        self.write('a.json',{'cost':7,'advance':2,'opening':4});r=self.runcheck();self.assertEqual(self.status(r,'threshold'),'REVIEW_REQUIRED');self.assertEqual(self.status(r,'instance'),'REVIEW_REQUIRED')
    def test_admitted_hash_not_same_as_truth(self):
        r=self.runcheck();self.assertFalse(r['semantic_validity_certified']);self.assertFalse(r['native_memory_changed'])
    def test_source_changed_after_snapshot(self):
        s=self.snap();self.write('a.json',{'cost':6,'advance':2,'opening':5});r=self.runcheck(s);self.assertEqual(r['facts']['core']['status'],'SOURCE_HASH_MISMATCH');self.assertEqual(self.status(r,'threshold'),'REVIEW_REQUIRED')
    def test_missing_source_holds_only_dependents(self):
        s=self.snap();del s['sources']['model'];r=self.runcheck(s);self.assertEqual(self.status(r,'threshold'),'REVIEW_REQUIRED');self.assertEqual(self.status(r,'history'),'RETAINED_DECLARED_SUPPORT')
    def test_held_source_not_read(self):
        s=self.snap();s['sources']['model']={'state':'HELD','path':None,'sha256':None,'ref':'model unresolved'};r=self.runcheck(s);self.assertEqual(r['facts']['core']['status'],'HELD')
    def test_unknown_new_schema_field(self):
        self.write('a.json',{'cost':6,'advance':2,'opening':4,'fee':1});r=self.runcheck();self.assertEqual(r['facts']['core']['status'],'PROJECTION_SCHEMA_MISMATCH');self.assertEqual(self.status(r,'threshold'),'REVIEW_REQUIRED')
    def test_duplicate_json_key(self):
        self.write('a.json','{"cost":6,"cost":7,"advance":2,"opening":4}');r=self.runcheck();self.assertEqual(r['facts']['core']['status'],'INVALID_JSON')
    def test_no_bool_int_coercion(self):
        self.write('a.json',{'cost':6,'advance':True,'opening':4});self.assertEqual(self.status(self.runcheck(),'threshold'),'REVIEW_REQUIRED')
    def test_missing_witness(self):
        s=self.snap();del s['sources']['witness'];r=self.runcheck(s);self.assertEqual(self.status(r,'threshold'),'REVIEW_REQUIRED')
    def test_dependent_exact_claim_changed(self):
        c=copy.deepcopy(self.c);c['claims']['threshold']['claim']['value']=5;r=self.runcheck(c=c);self.assertEqual(self.status(r,'instance'),'REVIEW_REQUIRED')
    def test_wrong_scope(self):
        s=self.snap();s['scope']=dict(self.scope,branch='other');self.assertRaises(Invalid,self.runcheck,s)
    def test_contract_pin(self):
        self.assertRaises(Invalid,evaluate,self.c,self.snap(),self.root,'0'*64,digest(self.snap()))
    def test_snapshot_pin(self):
        self.assertRaises(Invalid,evaluate,self.c,self.snap(),self.root,digest(self.c),'0'*64)
    def test_cycle(self):
        c=copy.deepcopy(self.c);c['claims']['threshold']['routes'][0]['depends']={'instance':digest(c['claims']['instance']['claim'])};self.assertRaises(Invalid,self.runcheck,c=c)
    def test_witness_not_in_route(self):
        c=copy.deepcopy(self.c);del c['claims']['threshold']['routes'][0]['facts']['proof'];self.assertRaises(Invalid,self.runcheck,c=c)
    def test_path_traversal(self):
        s=self.snap();s['sources']['model']['path']='../outside';r=self.runcheck(s);self.assertEqual(r['facts']['raw']['status'],'REJECTED_PATH')
    def test_symlink_rejected(self):
        (self.root/'link').symlink_to(self.root/'a.json');s=self.snap();s['sources']['model']['path']='link';r=self.runcheck(s);self.assertEqual(r['facts']['raw']['status'],'REJECTED_PATH')
    def test_missing_file_after_admission(self):
        s=self.snap();(self.root/'a.json').unlink();r=self.runcheck(s);self.assertEqual(r['facts']['core']['status'],'MISSING_FILE')
    def test_provider_identity_when_required(self):
        c=copy.deepcopy(self.c);c['facts']['raw']['mode']='IDENTITY_BYTES'
        old_identity=digest({'ref':'local:a.json','sha256':self.raw})
        for name in ('threshold','instance'):
            c['claims'][name]['routes'][0]['facts']['raw']=old_identity
        self.assertEqual(self.status(self.runcheck(c=c),'instance'),'RETAINED_DECLARED_SUPPORT')
        s=self.snap();s['sources']['model']['ref']='other-provider:a.json';r=self.runcheck(s,c)
        self.assertEqual(self.status(r,'instance'),'REVIEW_REQUIRED');self.assertEqual(r['claims']['threshold']['matched_routes'],['core'])
    def test_same_bytes_permitted_for_value_only_target(self):
        s=self.snap();s['sources']['model']['ref']='different-admitted-copy:a.json';r=self.runcheck(s)
        self.assertEqual(self.status(r,'instance'),'RETAINED_DECLARED_SUPPORT')
    def test_route_conjunction_and_disjunction_all_subsets(self):
        # Independent truth table for the explicit guarded support graph.
        for m,w,h in itertools.product((False,True),repeat=3):
            for changed in (False,True):
                self.write('a.json',{'cost':6,'advance':2,'opening':5 if changed else 4});s=self.snap()
                for k,present in [('model',m),('witness',w),('history',h)]:
                    if not present:del s['sources'][k]
                r=self.runcheck(s)
                self.assertEqual(self.status(r,'threshold')=='RETAINED_DECLARED_SUPPORT',m and w)
                self.assertEqual(self.status(r,'instance')=='RETAINED_DECLARED_SUPPORT',m and w and not changed)
                self.assertEqual(self.status(r,'history')=='RETAINED_DECLARED_SUPPORT',h)
if __name__=='__main__':unittest.main()
