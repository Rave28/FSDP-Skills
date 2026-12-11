import copy
import json
import unittest
from pathlib import Path
from build_receipt_workbench import build, validate


def fixture():
    return {'schema':1,'unit':'seconds','title':'<script>literal</script>','subtitle':'local','scope':'reviewed',
            'selectors':[{'id':k,'label':k,'default':'one','options':[{'value':'one','label':'one'}]} for k in ('source','target','batch')],
            'views':{'one|one|one':{'rows':[{'id':'r','in_scope':True,'status':'NOT_RETURNED','decision':'UNKNOWN','old_value':None,'current_value':None,'direct_value':0}],
                  'summary':{'proved_true':0,'proved_false':0,'unknown':1},'captured':0,'retained':0,'changed':0,'outside':0,'unreturned':1,'remaining':1,'direct_count':1,'direct_summary':{'proved_true':0,'proved_false':1,'unknown':0}}}}


class TestOfflineReceiptBuilder(unittest.TestCase):
    def test_valid_and_escaped_data(self):
        data=fixture();self.assertEqual(validate(data),1)
        out=build(data,'<script type="application/json">__AID_DATA__</script>')
        self.assertNotIn('<script>literal',out);self.assertEqual(json.loads(out.split('>',1)[1].rsplit('</script>',1)[0]),data)

    def test_incomplete_menu_holds(self):
        data=fixture();data['selectors'][0]['options'].append({'value':'two','label':'two'})
        with self.assertRaises(ValueError):validate(data)

    def test_mismatched_counts_hold(self):
        data=fixture();data['views']['one|one|one']['summary']['unknown']=0
        with self.assertRaises(ValueError):validate(data)

    def test_units_and_non_integer_values_hold(self):
        data=fixture();data['unit']='hours'
        with self.assertRaises(ValueError):validate(data)
        data=fixture();data['views']['one|one|one']['rows'][0]['direct_value']=True
        with self.assertRaises(ValueError):validate(data)

if __name__=='__main__':unittest.main()
