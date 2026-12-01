import copy
import unittest
from test_field_measurements import data, C
from field_measurements import sha
from joint_field_packet import build


def fixture(shared=True):
    p, c, rs = data()
    c[0]['hard_errors'] = {'reference':'1','reading':'1/10','mounting':'0'}
    rs[0]['reading']=11
    rs.append(copy.deepcopy(rs[0]))
    rs[1].update(observation_id='o2',event_id='e2',reading='25/2',source='fixture/o2')
    factors={}; mappings=[]
    for r in rs:
        terms={}
        for term in c[0]['hard_errors']:
            fid='common-reference' if shared and term=='reference' else r['observation_id']+'-'+term
            factors[fid]={'basis':'SHARED_DECLARED' if fid=='common-reference' else 'ROW_LOCAL_OUTER', 'source':'synthetic declared primitive '+fid}
            terms[term]={'factor_id':fid,'sign':1}
        mappings.append({'observation_id':r['observation_id'],'record_sha256':sha(r),'calibration_sha256':sha(c[0]),'terms':terms})
    return {'policy':p,'calibrations':c,'records':rs,'cutoff':C,'selected_ids':['o1','o2'],'mappings':mappings,'factors':factors}

class PacketTests(unittest.TestCase):
    def test_shared_preserved(self):
        p=build(fixture()); b=p['body']; self.assertEqual(b['schema'],'joint-hard-field/v1')
        self.assertEqual([r['corrected_value'] for r in b['rows']],['10','23/2'])
        col=next(x for x in b['factors'] if x['id']=='common-reference');self.assertEqual(col['loadings'],['1','1'])
        self.assertEqual(p['sha256'],sha(b))
    def test_independent_outer_not_inferred_common(self):
        b=build(fixture(False))['body'];self.assertFalse(any(all(x!='0' for x in f['loadings']) for f in b['factors']))
    def test_stale_record(self):
        x=fixture();x['records'][0]['reading']=12
        with self.assertRaises(ValueError):build(x)
    def test_stale_calibration(self):
        x=fixture();x['calibrations'][0]['offset']='0'
        with self.assertRaises(ValueError):build(x)
    def test_missing_component(self):
        x=fixture();del x['mappings'][0]['terms']['reference']
        with self.assertRaises(ValueError):build(x)
    def test_row_local_cannot_be_reused(self):
        x=fixture();x['factors']['common-reference']['basis']='ROW_LOCAL_OUTER'
        with self.assertRaises(ValueError):build(x)
    def test_held_reading(self):
        x=fixture();x['records'][0]['available_at']='2026-11-29T13:00:00Z';x['mappings'][0]['record_sha256']=sha(x['records'][0])
        with self.assertRaises(ValueError):build(x)
    def test_unknown_factor(self):
        x=fixture();x['mappings'][0]['terms']['reference']['factor_id']='missing'
        with self.assertRaises(ValueError):build(x)
    def test_order_is_explicit(self):
        x=fixture();x['selected_ids'].reverse();b=build(x)['body'];self.assertEqual([r['observation_id'] for r in b['rows']],['o2','o1'])
    def test_boolean_sign_rejected(self):
        x=fixture();x['mappings'][0]['terms']['reference']['sign']=True
        with self.assertRaises(ValueError):build(x)
    def test_wrong_basis(self):
        x=fixture();x['factors']['common-reference']['basis']='ASSUME_SAME_LABEL'
        with self.assertRaises(ValueError):build(x)
