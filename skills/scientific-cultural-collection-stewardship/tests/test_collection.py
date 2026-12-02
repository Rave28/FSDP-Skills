import unittest,json,sys
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R/'scripts'))
from collection import solve

def load():return json.loads((R/'examples/rain-gauge-catalog.json').read_text())
class TestCollection(unittest.TestCase):
    def test_conflict(self):
        r=solve(load());f=r['display_preview'][0]['fields'][0];self.assertEqual(f['status'],'DISPUTED');self.assertIn('1962 / 1964',f['text']);self.assertEqual(r['records_kept_distinct'],7)
    def test_restricted_derivative(self):
        r=solve(load());self.assertIsNone(r['display_preview'][1]['media']);self.assertNotIn('PRIVATE_PLACEHOLDER',json.dumps(r));self.assertEqual(r['display_preview'][0]['media']['kind'],'digitization')
    def test_hidden_values_do_not_change_preview(self):
        d=load();base=solve(d)['display_preview'];d['assertions'][3]['value']='NEW_PRIVATE_VALUE';d['assertions'].append(dict(id='secret-date',subject='gauge',source='private_note',field='manufacture_year',value='2099',kind='reported'));self.assertEqual(base,solve(d)['display_preview'])
    def test_hypothesis_not_fact(self):
        d=load();d['assertions'][2]['kind']='hypothesis';self.assertEqual(solve(d)['display_preview'][0]['fields'][1]['status'],'HYPOTHESIS_ONLY')
    def test_cycle(self):
        d=load();d['records'][0]['parents']=['photo'];self.assertRaises(ValueError,solve,d)
    def test_model_label(self):
        r=solve(load());self.assertEqual(r['display_preview'][2]['media']['label'],'Model output, not measured evidence')
    def test_unrelated_media(self):
        d=load();d['exhibit'][0]['media']='model';self.assertRaises(ValueError,solve,d)
if __name__=='__main__':unittest.main()
