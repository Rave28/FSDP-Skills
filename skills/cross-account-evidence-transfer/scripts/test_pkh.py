"""Synthetic package and return tests. No external accounts or protected data."""
import copy
import json
from pathlib import Path
import stat
import tempfile
import unittest
import warnings
import zipfile
import pkh
import transfer_projection as legacy


def scope(purpose='CONTINUATION',kind='HANDOFF',mode='NONE',parent=None):
    return dict(packet_id='packet-a' if kind=='HANDOFF' else 'packet-return',revision='r1',origin='origin-a' if kind=='HANDOFF' else 'receiver-b',destination='receiver-b' if kind=='HANDOFF' else 'origin-a',branch='main' if kind=='HANDOFF' else 'review-branch',purpose=purpose,kind=kind,evaluation_mode=mode,parent=parent)


def record(value,kind='FACT',grade='SOURCE_REPORTED'):
    return dict(kind=kind,evidence_class=grade,value=value)


def state(records):
    return dict(schema='PKH-state/1',scope={'project':'project-1','branch':'main'},records=records)


def add(root,items,id,path,role,raw=None,mode='SANITIZED_DERIVATIVE',routes=None):
    raw=raw if raw is not None else ('Synthetic '+id+'\n').encode()
    if isinstance(raw,str):raw=raw.encode()
    if not isinstance(raw,bytes):raw=pkh.canonical(raw)
    p=root/path;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(raw)
    i=dict(id=id,path=path,role=role,revision='r1',classification='ORDINARY',mode=mode,source_status='OPENED_ORIGINAL_BYTES' if mode=='COPIED_ALLOWED' else 'PRODUCED_LOCAL',evidence_class='SYNTHETIC_FIXTURE',original_sha256=pkh.sha(raw) if mode=='COPIED_ALLOWED' else None,sha256=pkh.sha(raw),size=len(raw),routes=routes or [])
    items.append(i);return i


def approved(s,items):
    # Test-only declaration: fixtures are authored for the test and intentionally shareable.
    return dict(schema=pkh.SCHEMA,scope=s,items=items,reviews=[dict(binding=pkh.review_key(s,i),outcome='PASS') for i in items]+[dict(binding=pkh.packet_review_key(s,items),outcome='PASS')])


def dep(i,basis='PAYLOAD'):
    return dict(id=i['id'],record_sha256=pkh.fingerprint(i),basis=basis)


def core(root, s, base=None):
    items=[]
    add(root,items,'start','START_HERE.md','START')
    add(root,items,'task','RECEIVER_TASK.md','TASK')
    add(root,items,'gaps','GAPS_AND_EXCLUSIONS.md','GAPS')
    if s['kind']=='RETURN':return items
    if s['purpose']=='CONTINUATION':add(root,items,'state','CURRENT_STATE.json','STATE',base if base is not None else state({'a':record(1)}))
    if s['purpose'] in {'VERIFICATION','KNOWLEDGE_TRANSFER'}:add(root,items,'claim','CLAIMS.md','CLAIMS')
    if s['purpose']=='REPRODUCTION':add(root,items,'recipe','RUN_CARD.md','RUN_CARD')
    if s['purpose']=='INDEPENDENT_EVALUATION' and s['evaluation_mode']=='JUDGE':add(root,items,'candidate','CANDIDATE.md','CANDIDATE')
    return items


class PKHTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.r=Path(self.tmp.name);self.stage=self.r/'stage';self.stage.mkdir();self.out=self.r/'p.zip'
        self.s=scope();self.items=core(self.stage,self.s);self.plan=approved(self.s,self.items)
    def pack(self,plan=None,output=None,root=None):
        return pkh.pack(root or self.stage,plan if plan is not None else self.plan,output or self.out)
    def fail(self,plan):
        with self.assertRaises(ValueError):self.pack(plan)
        self.assertFalse(self.out.exists())
    def test_profile_roundtrips(self):
        profiles=[('CONTINUATION','NONE'),('VERIFICATION','NONE'),('INDEPENDENT_EVALUATION','SOLVE'),('INDEPENDENT_EVALUATION','JUDGE'),('ADVISORY','NONE'),('KNOWLEDGE_TRANSFER','NONE'),('REPRODUCTION','NONE')]
        for n,(p,m) in enumerate(profiles):
            with self.subTest(profile=(p,m)):
                r=self.r/f's{n}';r.mkdir();s=scope(p,mode=m);items=core(r,s);out=self.r/f'{n}.zip';v=self.pack(approved(s,items),out,r)
                self.assertEqual(v,pkh.verify(out));self.assertEqual(v['members'],len(items)+1);self.assertFalse(v['native_authority_granted']);self.assertFalse(v['independence_established']);self.assertTrue(pkh.verify(out,v['archive_sha256'])['external_pin_matched'])
    def test_unlisted_private_not_copied(self):
        (self.stage/'private_answer.txt').write_text('test-only withheld answer')
        self.pack()
        with zipfile.ZipFile(self.out) as z:self.assertNotIn('private_answer.txt',z.namelist());self.assertNotIn('reviews',json.loads(z.read(pkh.MANIFEST)))
    def test_destination_change_invalidates_receipts(self):
        q=copy.deepcopy(self.plan);q['scope']['destination']='other';self.fail(q)
    def test_purpose_change_invalidates_receipts(self):
        q=copy.deepcopy(self.plan);q['scope']['purpose']='ADVISORY';self.fail(q)
    def test_revision_change_invalidates_receipts(self):
        q=copy.deepcopy(self.plan);q['items'][0]['revision']='r2';self.fail(q)
    def test_changed_payload_rejected(self):
        (self.stage/'START_HERE.md').write_text('changed');self.fail(self.plan)
    def test_missing_item_review(self):
        q=copy.deepcopy(self.plan);q['reviews'].pop(0);self.fail(q)
    def test_conflicting_item_review(self):
        q=copy.deepcopy(self.plan);q['reviews'].append({'binding':q['reviews'][0]['binding'],'outcome':'FAIL'});self.fail(q)
    def test_missing_whole_review(self):
        q=copy.deepcopy(self.plan);q['reviews'].pop();self.fail(q)
    def test_joint_review_needed_for_combination(self):
        q=copy.deepcopy(self.plan);extra=add(self.stage,q['items'],'extra','extra.md','METHOD');q['reviews'].append({'binding':pkh.review_key(q['scope'],extra),'outcome':'PASS'});self.fail(q)
    def test_conflicting_joint_review(self):
        q=copy.deepcopy(self.plan);q['reviews'].append({'binding':q['reviews'][-1]['binding'],'outcome':'FAIL'});self.fail(q)
    def test_protected_unknown_even_with_declared_pass(self):
        for classification in ('PROTECTED','UNKNOWN'):
            q=copy.deepcopy(self.items);q[0]['classification']=classification;self.fail(approved(self.s,q))
    def test_blind_excludes_prior_material(self):
        s=scope('INDEPENDENT_EVALUATION',mode='SOLVE');items=core(self.stage,s)
        for role in ('HISTORY','PRIOR_EVALUATION','REFERENCE_ANSWER','EXPECTED_OUTPUT','HOLDOUT','CANDIDATE','POINTER','STATE','RESULT'):
            q=copy.deepcopy(items);add(self.stage,q,'extra','extra.md',role,mode='POINTER_ONLY' if role=='POINTER' else 'SANITIZED_DERIVATIVE');self.fail(approved(s,q))
    def test_blind_declared_input_cannot_be_nested_zip(self):
        s=scope('INDEPENDENT_EVALUATION',mode='SOLVE');i=core(self.stage,s);add(self.stage,i,'input','source.zip','INPUT',b'PK\x03\x04');self.fail(approved(s,i))
    def test_blind_disguised_binary(self):
        s=scope('INDEPENDENT_EVALUATION',mode='SOLVE');i=core(self.stage,s);add(self.stage,i,'input','data.txt','INPUT',b'PK\x03\x04\x00');self.fail(approved(s,i))
    def test_declared_reviews_do_not_prove_semantic_disclosure_safety(self):
        # A deliberately false classification of synthetic content is not detectable by hashing.
        s=scope('INDEPENDENT_EVALUATION',mode='SOLVE');items=core(self.stage,s)
        add(self.stage,items,'input','permitted.txt','INPUT','SYNTHETIC PREVIOUS ANSWER MISLABELLED AS INPUT')
        result=self.pack(approved(s,items));self.assertFalse(result['semantic_review_established']);self.assertFalse(result['independence_established'])
    def test_judge_requires_candidate(self):
        s=scope('INDEPENDENT_EVALUATION',mode='JUDGE');items=core(self.stage,s)[:-1];self.fail(approved(s,items))
    def test_reproduction_requires_recipe(self):
        s=scope('REPRODUCTION');self.fail(approved(s,core(self.stage,s)[:-1]))
    def test_duplicate_id_case_collision(self):
        for path,id in [('extra.md','start'),('start_here.md','extra')]:
            q=copy.deepcopy(self.items);add(self.stage,q,id,path,'METHOD');self.fail(approved(self.s,q))
    def test_path_rejects_traversal_and_reserved(self):
        for path in ('../escape','/abs','C:/x','a\\b','a/../b','a//b','NUL.txt','x.','a\x00b','MANIFEST.json/child'):
            q=copy.deepcopy(self.items);q[0]['path']=path;self.fail(approved(self.s,q))
    def test_file_directory_collision(self):
        q=copy.deepcopy(self.items);i=copy.deepcopy(q[0]);i.update(id='extra',role='METHOD',path='START_HERE.md/child');q.append(i);self.fail(approved(self.s,q))
    def test_symlink_staging_refused(self):
        p=self.stage/'START_HERE.md';raw=p.read_bytes();p.unlink();external=self.r/'other';external.write_bytes(raw);p.symlink_to(external);self.fail(self.plan)
    def test_copy_requires_original_digest(self):
        q=copy.deepcopy(self.items);q[0]['mode']='COPIED_ALLOWED';self.fail(approved(self.s,q))
    def test_unavailable_original_not_content(self):
        q=copy.deepcopy(self.items);q[0]['source_status']='UNAVAILABLE';self.fail(approved(self.s,q))
    def test_non_overwrite(self):
        self.out.write_bytes(b'keep')
        with self.assertRaises(ValueError):self.pack()
        self.assertEqual(self.out.read_bytes(),b'keep')
    def test_output_inside_staging_refused(self):
        with self.assertRaises(ValueError):self.pack(output=self.stage/'out.zip')
    def test_mutation_extra_missing_duplicate_traversal(self):
        self.pack()
        with zipfile.ZipFile(self.out) as z:contents={n:z.read(n) for n in z.namelist()}
        for variant in ('tamper','extra','missing','duplicate','traversal','symlink'):
            with self.subTest(variant=variant):
                p=self.r/f'{variant}.zip'
                with warnings.catch_warnings():
                    warnings.simplefilter('ignore',UserWarning)
                    with zipfile.ZipFile(p,'w') as z:
                        for n,b in contents.items():
                            if variant=='missing' and n=='START_HERE.md':continue
                            if variant=='symlink' and n=='START_HERE.md':
                                i=zipfile.ZipInfo(n);i.create_system=3;i.external_attr=(stat.S_IFLNK|0o777)<<16;z.writestr(i,b);continue
                            z.writestr(n,b+b'!' if variant=='tamper' and n=='START_HERE.md' else b)
                        if variant=='extra':z.writestr('extra.txt','extra')
                        if variant=='duplicate':z.writestr('START_HERE.md',contents['START_HERE.md'])
                        if variant=='traversal':z.writestr('../x','x')
                with self.assertRaises(ValueError):pkh.verify(p)
    def test_outer_pin_mismatch(self):
        self.pack()
        with self.assertRaises(ValueError):pkh.verify(self.out,'0'*64)
    def test_missing_dependency_does_not_block_independent(self):
        q=copy.deepcopy(self.items);q[1]['routes']=[[dict(id='missing',record_sha256='0'*64,basis='ORIGINAL')]];r=self.pack(approved(self.s,q))['closure'];self.assertEqual(r['task']['status'],'HOLD_DEPENDENCY');self.assertEqual(r['state']['status'],'PAYLOAD_PRESENT')
    def test_alternative_route_and_transitive_hold(self):
        q=copy.deepcopy(self.items);a=add(self.stage,q,'a','a.md','SOURCE',mode='COPIED_ALLOWED');p=add(self.stage,q,'p','p.md','POINTER',mode='POINTER_ONLY');c=add(self.stage,q,'c','c.md','CLAIMS',routes=[[dep(p,'ORIGINAL')],[dep(a,'ORIGINAL')]]);add(self.stage,q,'d','d.md','METHOD',routes=[[dep(c)]])
        v=pkh.closure(self.s,q);self.assertEqual(v['c']['satisfied_routes'],[1]);self.assertEqual(v['d']['status'],'PAYLOAD_PRESENT')
        q.remove(a);v=pkh.closure(self.s,q);self.assertEqual(v['c']['status'],'HOLD_DEPENDENCY');self.assertEqual(v['d']['status'],'HOLD_DEPENDENCY')
    def test_changed_dependency_metadata(self):
        q=copy.deepcopy(self.items);a=add(self.stage,q,'a','a.md','SOURCE',mode='COPIED_ALLOWED');add(self.stage,q,'c','c.md','CLAIMS',routes=[[dep(a,'ORIGINAL')]]);a['revision']='r2';self.assertEqual(pkh.closure(self.s,q)['c']['blocked_routes'][0]['blocked'][0]['reason'],'RECORD_MISMATCH')
    def test_derivative_not_original(self):
        q=copy.deepcopy(self.items);a=add(self.stage,q,'a','a.md','SOURCE');add(self.stage,q,'c','c.md','CLAIMS',routes=[[dep(a,'ORIGINAL')]]);self.assertEqual(pkh.closure(self.s,q)['c']['status'],'HOLD_DEPENDENCY')
    def test_cycle_rejected(self):
        q=copy.deepcopy(self.items);q[0]['routes']=[[dep(q[1])]];q[1]['routes']=[[dep(q[0])]];self.fail(approved(self.s,q))
    def test_json_duplicate_and_nonfinite(self):
        for b in (b'{"a":1,"a":2}',b'{"a":NaN}'):
            with self.assertRaises(ValueError):pkh.parse(b)
    def test_independent_text_unicode(self):
        s=scope('INDEPENDENT_EVALUATION',mode='SOLVE');i=core(self.stage,s);add(self.stage,i,'input','مدخلات.txt','INPUT','دonnées\nEnglish');self.pack(approved(s,i))

    def return_fixture(self, *, parent_override=None, change_override=None, current_branch='main', scope_override=None, base_state_override=None):
        base=base_state_override or state({'same':record(1),'conflict':record(1),'delete':record(1),'noop':record(1),'already':record(1),'authority':record('old','AUTHORITY'),'typed':record(1),'null':record(None)})
        current=copy.deepcopy(base);current['records']['conflict']=record(3);current['records']['already']=record(2);current['records']['typed']=record(True);current['scope']['branch']=current_branch;cp=self.r/'current.json';cp.write_bytes(pkh.canonical(current))
        bs=scope();bi=core(self.stage,bs,base);bp=self.r/'base.zip';br=self.pack(approved(bs,bi),bp)
        s=scope(kind='RETURN',parent=parent_override or {'packet_id':bs['packet_id'],'archive_sha256':br['archive_sha256']});s.update(scope_override or {})
        root=self.r/'return';root.mkdir();items=core(root,s);add(root,items,'result','RESULT.md','RESULT')
        targets=[('same',record(2)),('conflict',record(2)),('delete',None),('noop',record(1)),('already',record(2)),('authority',record('new','AUTHORITY')),('typed',record(2)),('null',record(5)),('new',record(None))]
        changes=[]
        for k,after in targets:
            before=base['records'].get(k);changes.append(dict(id=k,before_sha256=pkh.fingerprint(before) if before is not None else None,op='DELETE' if after is None else 'UPSERT',after=after))
        if change_override:change_override(changes)
        delta={'base_state_sha256':pkh.sha(pkh.canonical(base)),'changes':changes};add(root,items,'delta','RETURN_DELTA.json','RETURN_DELTA',delta);rp=self.r/'return.zip';self.pack(approved(s,items),rp,root)
        return bp,rp,cp,br['archive_sha256']
    def test_return_threeway_preserves_conflict_and_replay(self):
        args=self.return_fixture();before=args[2].read_bytes();r=pkh.reconcile(*args);actual={c['id']:c['status'] for c in r['changes']}
        expected={'same':'PROPOSE_CHANGE_REVIEW','conflict':'HOLD_CONFLICT','delete':'PROPOSE_TOMBSTONE_REVIEW','noop':'NO_CHANGE','already':'ALREADY_REFLECTED','authority':'HOLD_AUTHORITY','typed':'HOLD_CONFLICT','null':'PROPOSE_CHANGE_REVIEW','new':'PROPOSE_CHANGE_REVIEW'}
        self.assertEqual(actual,expected);self.assertEqual(r,pkh.reconcile(*args));self.assertEqual(before,args[2].read_bytes());self.assertFalse(r['state_mutated'])
    def test_return_wrong_parent(self):
        args=self.return_fixture(parent_override={'packet_id':'old','archive_sha256':'a'*64})
        with self.assertRaises(ValueError):pkh.reconcile(*args)
    def test_return_wrong_direction(self):
        args=self.return_fixture(scope_override={'destination':'other'})
        with self.assertRaises(ValueError):pkh.reconcile(*args)
    def test_return_other_branch(self):
        args=self.return_fixture(current_branch='other')
        with self.assertRaises(ValueError):pkh.reconcile(*args)
    def test_return_duplicate_change(self):
        args=self.return_fixture(change_override=lambda c:c.append(copy.deepcopy(c[0])))
        with self.assertRaises(ValueError):pkh.reconcile(*args)
    def test_return_wrong_before_pin(self):
        args=self.return_fixture(change_override=lambda c:c[0].update(before_sha256='a'*64))
        with self.assertRaises(ValueError):pkh.reconcile(*args)
    def test_return_kind_change(self):
        args=self.return_fixture(change_override=lambda c:c[0].update(after=record(2,'TASK')));r=pkh.reconcile(*args);self.assertEqual(r['changes'][0]['status'],'HOLD_KIND_CHANGE')
    def test_return_requires_independent_base_pin(self):
        args=self.return_fixture()
        with self.assertRaises(ValueError):pkh.reconcile(*args[:3],None)


class LegacyRegression(unittest.TestCase):
    def setUp(self):
        self.data=json.loads((Path(__file__).resolve().parent.parent/'examples/receiver-closure.json').read_text())
    def test_original_example(self):
        r=legacy.project(self.data);self.assertEqual([r['items'][k]['destination'] for k in ('a','b','c','h')],['VERIFY_SOURCE','ACCEPT_AS_REFERENCE','ACCEPT_AS_REFERENCE','RECHECK_AT_DESTINATION']);self.assertEqual(r['items']['c']['satisfied_routes'],[1]);self.assertFalse(r['native_authority_granted'])
    def test_legacy_changed_destination(self):
        self.data['scope']['destination']='new';r=legacy.project(self.data);self.assertTrue(all(x['destination']=='REQUEST_SCOPE' for x in r['items'].values()))
    def test_legacy_missing_original_blocks_route(self):
        self.data['receipts']=[r for r in self.data['receipts'] if r['kind']!='ORIGINAL_CHECK'];r=legacy.project(self.data);self.assertEqual(r['items']['c']['destination'],'HOLD_DEPENDENCY')
    def test_legacy_conflicting_receipt(self):
        self.data['receipts'].append(dict(self.data['receipts'][2],outcome='FAIL'));r=legacy.project(self.data);self.assertEqual(r['items']['b']['destination'],'HOLD_CONFLICT');self.assertEqual(r['items']['c']['destination'],'HOLD_DEPENDENCY')
    def test_legacy_protected_derivative(self):
        self.data['items'][2]['classification']='PROTECTED';r=legacy.project(self.data);self.assertEqual(r['items']['c']['destination'],'EXCLUDE')


if __name__=='__main__':unittest.main()
