import hashlib
import json
import pathlib
import sys
import tempfile
import unittest
import zipfile
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
import library

class LibraryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = pathlib.Path(self.temp.name)
        self.skill = self.root / 'skills' / 'demo-skill'
        (self.skill / 'agents').mkdir(parents=True)
        (self.skill / 'SKILL.md').write_text('---\nname: demo-skill\ndescription: A test fixture.\n---\n# Demo\n', encoding='utf-8')
        (self.skill / 'agents/openai.yaml').write_text('interface:\n  display_name: Demo\n', encoding='utf-8')
        (self.root / 'catalog').mkdir()
        self.catalog = {'schema': 1, 'state': 'IMPORTED', 'skills': [{'name':'demo-skill','status':'ADMITTED','source':'fixture','files':library.file_map(self.skill)}]}
        self.save()
    def save(self):
        (self.root/'catalog/library.json').write_text(json.dumps(self.catalog),encoding='utf-8')
    def test_valid(self):
        self.assertEqual(library.check(self.root)['admitted'],1)
    def test_tamper(self):
        (self.skill/'SKILL.md').write_text('changed',encoding='utf-8')
        with self.assertRaises(ValueError): library.check(self.root)
    def test_extra(self):
        (self.skill/'extra.txt').write_text('extra',encoding='utf-8')
        with self.assertRaises(ValueError): library.check(self.root)
    def test_missing(self):
        (self.skill/'agents/openai.yaml').unlink()
        with self.assertRaises(ValueError): library.check(self.root)
    def test_duplicate(self):
        self.catalog['skills'] *= 2; self.save()
        with self.assertRaises(ValueError): library.check(self.root)
    def test_wrong_name_even_when_rehashed(self):
        p=self.skill/'SKILL.md'; p.write_text(p.read_text().replace('demo-skill','wrong-skill'))
        self.catalog['skills'][0]['files']=library.file_map(self.skill); self.save()
        with self.assertRaises(ValueError): library.check(self.root)
    def test_hold_no_tree(self):
        self.catalog['skills'].append({'name':'held-skill','status':'HOLD','reason':'protected source','files':{}}); self.save()
        self.assertEqual(library.check(self.root)['held'],1)
        with self.assertRaises(ValueError): library.package(self.root,'held-skill',self.root/'dist')
    def test_traversal(self):
        for p in ['../x','a/../x','/abs','a\\b','a//b','C:/secret']:
            with self.subTest(p=p), self.assertRaises(ValueError): library.safe_path(p)
    def test_symlink(self):
        (self.skill/'link').symlink_to(self.skill/'SKILL.md')
        with self.assertRaises(ValueError): library.file_map(self.skill)
    def test_protected_member(self):
        (self.skill/'heldout_frozen.json').write_text('{}')
        with self.assertRaises(ValueError): library.file_map(self.skill)
    def test_package_exact_and_reproducible(self):
        a=library.package(self.root,'demo-skill',self.root/'out1')
        b=library.package(self.root,'demo-skill',self.root/'out2')
        self.assertEqual(a.read_bytes(),b.read_bytes())
        with zipfile.ZipFile(a) as z:
            self.assertEqual(z.testzip(),None)
            for fn,digest in library.file_map(self.skill).items():
                self.assertEqual(hashlib.sha256(z.read('demo-skill/'+fn)).hexdigest(),digest)
    def test_package_respects_redistribution_hold(self):
        self.catalog['skills'][0]['redistribution_hold'] = 'Awaiting upstream notice'
        self.save()
        destination = self.root / 'dist'
        with self.assertRaisesRegex(ValueError, 'redistribution hold: Awaiting upstream notice'):
            library.package(self.root, 'demo-skill', destination)
        self.assertFalse(destination.exists())

    def test_package_obeys_adoption_scope(self):
        records = self.root / 'provenance/reconciliation'
        records.mkdir(parents=True)
        workfront = records / 'WORKFRONT.csv'
        scope = records / 'RM1_OWNER_SCOPE_EXCLUSIONS_20261201.json'
        scope.write_text(json.dumps({'excluded_rows': [{'name': 'demo-skill'}]}), encoding='utf-8')
        out = self.root / 'dist'
        for workfront_text, error in [
            (None, 'adoption scope records disagree'),
            ('name,status\ndemo-skill,RECONCILED_MERGED\n', 'adoption scope records disagree'),
            ('name,status\ndemo-skill,EXCLUDED_OWNER_SCOPE\n', 'skill excluded from adoption'),
        ]:
            with self.subTest(workfront=workfront_text):
                if workfront_text is not None:
                    workfront.write_text(workfront_text, encoding='utf-8')
                with self.assertRaisesRegex(ValueError, error):
                    library.package(self.root, 'demo-skill', out)
                self.assertFalse(out.exists())
                self.assertEqual(library.check(self.root)['admitted'], 1)

        workfront.write_text(
            'name,status\ndemo-skill,RECONCILED_MERGED\nother-skill,EXCLUDED_OWNER_SCOPE\n',
            encoding='utf-8',
        )
        scope.write_text(json.dumps({'excluded_rows': [{'name': 'other-skill'}]}), encoding='utf-8')
        self.assertTrue(library.package(self.root, 'demo-skill', out).is_file())
    def test_batch_reindex_multiple_owners_atomically(self):
        other = self.root / 'skills' / 'other-skill'
        (other / 'agents').mkdir(parents=True)
        (other / 'SKILL.md').write_text('---\nname: other-skill\ndescription: Another fixture.\n---\n# Other\n', encoding='utf-8')
        (other / 'agents/openai.yaml').write_text('interface:\n  display_name: Other\n', encoding='utf-8')
        self.catalog['skills'].append({'name':'other-skill','status':'ADMITTED','source':'fixture','files':library.file_map(other)})
        self.save()
        # Change both owners: reindexing only one must fail the closing check and roll back.
        (self.skill/'SKILL.md').write_text('---\nname: demo-skill\ndescription: Changed.\n---\n# Demo\n', encoding='utf-8')
        (other/'SKILL.md').write_text('---\nname: other-skill\ndescription: Changed too.\n---\n# Other\n', encoding='utf-8')
        before = (self.root/'catalog/library.json').read_bytes()
        with self.assertRaises(ValueError): library.reindex(self.root, 'demo-skill', 'single owner')
        self.assertEqual((self.root/'catalog/library.json').read_bytes(), before)
        # An unknown owner in the batch must also leave the catalog untouched.
        with self.assertRaises(ValueError): library.reindex(self.root, ['demo-skill', 'missing-skill'], 'bad batch')
        self.assertEqual((self.root/'catalog/library.json').read_bytes(), before)
        result = library.reindex(self.root, ['demo-skill', 'other-skill'], 'batch change')
        self.assertEqual(result['admitted'], 2)
        saved = json.loads((self.root/'catalog/library.json').read_text(encoding='utf-8'))
        self.assertTrue(all(r['last_change_note'] == 'batch change' for r in saved['skills']))
    def test_bad_seed_rejected_before_write(self):
        p=self.root/'bad.zip'
        with zipfile.ZipFile(p,'w') as z: z.writestr('../x','x')
        with self.assertRaises(ValueError): library.read_seed(p)
    def test_seed_import(self):
        p=self.root/'good.zip'; data={f'skills/demo-skill/{fn}':(self.skill/fn).read_bytes() for fn in library.file_map(self.skill)}
        data['catalog/library.json']=json.dumps(self.catalog).encode(); data['provenance/initial-import.json']=b'{}'
        with zipfile.ZipFile(p,'w') as z:
            for n,b in data.items(): z.writestr(n,b)
            z.writestr('SEED_MANIFEST.json',json.dumps({n:hashlib.sha256(b).hexdigest() for n,b in data.items()}))
        dest=self.root/'dest'; dest.mkdir(); library.import_seed(dest,p,hashlib.sha256(p.read_bytes()).hexdigest())
        self.assertEqual(library.check(dest)['admitted'],1)
        self.assertRaises(ValueError,library.import_seed,dest,p,hashlib.sha256(p.read_bytes()).hexdigest())
if __name__=='__main__': unittest.main()
