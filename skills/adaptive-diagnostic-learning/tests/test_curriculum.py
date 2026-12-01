import sys,unittest,copy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from adaptive_transfer import curriculum,InputError

def case():
    return {'concepts':['fractions','ratio','proportion','scale','unrelated'],
        'prerequisites':[['fractions','proportion'],['ratio','proportion'],['proportion','scale']],
        'targets':['scale'],'teachable':['fractions','ratio','proportion','scale','unrelated'],
        'profiles':[{'id':'a','mastered':['fractions']},{'id':'b','mastered':['fractions','ratio','proportion']}]}
class CurriculumTests(unittest.TestCase):
    def test_minimum_common(self):
        r=curriculum(case());self.assertEqual(r['status'],'MINIMUM_COMMON_SEQUENCE');self.assertEqual(r['plan'],['ratio','proportion','scale']);self.assertEqual(r['length'],3)
    def test_preserve_known(self):
        r=curriculum(case());self.assertNotIn('fractions',r['plan']);self.assertNotIn('unrelated',r['plan'])
    def test_already(self):
        m=case();m['profiles']=[{'id':'a','mastered':['fractions','ratio','proportion','scale']}];m['teachable']=[];self.assertEqual(curriculum(m)['plan'],[])
    def test_unavailable_action(self):
        m=case();m['teachable'].remove('ratio');r=curriculum(m);self.assertEqual(r['status'],'NO_COMMON_SEQUENCE');self.assertEqual(r['blocking'][0]['concept'],'ratio');self.assertIn('a',r['blocking'][0]['profiles'])
    def test_bad_profile(self):
        m=case();m['profiles']=[{'id':'a','mastered':['proportion']}];self.assertRaises(InputError,curriculum,m)
    def test_empty_compatible_set(self):
        m=case();m['profiles']=[];self.assertRaises(InputError,curriculum,m)
    def test_duplicate_profile(self):
        m=case();m['profiles'].append(copy.deepcopy(m['profiles'][0]));self.assertRaises(InputError,curriculum,m)
    def test_unknown_teach(self):
        m=case();m['teachable'].append('bad');self.assertRaises(InputError,curriculum,m)
    def test_cycle(self):
        m=case();m['prerequisites'].append(['scale','fractions']);self.assertRaises(InputError,curriculum,m)
if __name__=='__main__':unittest.main()
