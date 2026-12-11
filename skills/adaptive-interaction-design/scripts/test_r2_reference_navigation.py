"""New interaction contract only; no historical scientific study replay."""
import unittest, copy, hashlib
from r2_reference_navigation import preview, consume

P='a'*64
A=b'one shared document'; B=b'another';
def ref(loc,b): return {'locator':loc,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}

def case():
    return ({'routes':[{'id':'r1','record_ids':['k1','k2']},{'id':'r2','record_ids':['k2','k3']}]},
            {'records':[{'id':'k1','primary':ref('x.zip!a',A),'related':[]},
                        {'id':'k2','primary':ref('x.zip!a',A),'related':[ref('b',B)]},
                        {'id':'k3','primary':ref('y.zip!a',A),'related':[]}]})

class ReferenceNavigation(unittest.TestCase):
    def test_shared_exact_locator_once(self):
        r,k=case();v=preview(P,r,k,['r1'],['k1','k2'])
        self.assertEqual((v['logical_refs'],len(v['sources']),v['selected_payload_bytes']),(2,1,len(A)))
        self.assertEqual(v['sources'][0]['record_ids'],['k1','k2'])
    def test_identical_bytes_different_origin(self):
        r,k=case();v=preview(P,r,k,['r1','r2'],['k1','k3'])
        self.assertEqual(len(v['sources']),2)
    def test_changed_goal_preserves_excluded_selection(self):
        r,k=case();v=preview(P,r,k,['r2'],['k1','k2'])
        self.assertEqual(v['active_records'],['k2']);self.assertEqual(v['outside_records'],['k1'])
        self.assertEqual(v['retained_selection'],['k1','k2'])
    def test_related_is_explicit(self):
        r,k=case();a=preview(P,r,k,['r1'],['k2']);b=preview(P,r,k,['r1'],['k2'],True)
        self.assertEqual((len(a['sources']),len(b['sources'])),(1,2))
        self.assertNotEqual(a['view_sha256'],b['view_sha256'])
    def test_unknown_id_and_conflicting_pin(self):
        r,k=case()
        with self.assertRaises(ValueError):preview(P,r,k,['r1'],['missing'])
        k['records'][1]['primary']['sha256']='b'*64
        with self.assertRaises(ValueError):preview(P,r,k,['r1'],['k1','k2'])
    def test_stale_request_no_reads(self):
        r,k=case();v=preview(P,r,k,['r1'],['k1','k2']);calls=[]
        def read(loc):calls.append(loc);return A
        out=consume(v,P,r,k,['r2'],['k1','k2'],False,read)
        self.assertEqual(out['status'],'HOLD_STALE_VIEW');self.assertEqual(calls,[])
        out=consume(v,'c'*64,r,k,['r1'],['k1','k2'],False,read)
        self.assertEqual(out['status'],'HOLD_STALE_VIEW');self.assertEqual(calls,[])
    def test_exact_read_and_pin_hold(self):
        r,k=case();v=preview(P,r,k,['r1'],['k1','k2']);calls=[]
        def read(loc):calls.append(loc);return A
        o=consume(v,P,r,k,['r1'],['k1','k2'],False,read)
        self.assertEqual(o['status'],'LOCAL_BYTES_CHECKED');self.assertEqual(calls,['x.zip!a']);self.assertEqual(o['payloads'],{'x.zip!a':A});self.assertFalse(o['authority_granted'])
        o=consume(v,P,r,k,['r1'],['k1','k2'],False,lambda _:B)
        self.assertEqual(o['status'],'HOLD_SOURCE_PIN');self.assertNotIn('payloads',o)
    def test_empty_and_mutated_view(self):
        r,k=case();v=preview(P,r,k,['r1'],[])
        self.assertEqual(consume(v,P,r,k,['r1'],[],False,lambda _:A)['status'],'NO_SELECTION')
        v=preview(P,r,k,['r1'],['k1']);bad=copy.deepcopy(v);bad['sources'][0]['bytes']=0
        self.assertEqual(consume(bad,P,r,k,['r1'],['k1'],False,lambda _:A)['status'],'HOLD_STALE_VIEW')

if __name__=='__main__':unittest.main()
