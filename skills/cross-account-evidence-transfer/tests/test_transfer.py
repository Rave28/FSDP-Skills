"""Behavioral contracts for the optional local transfer projection."""
import copy
import hashlib
import itertools
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'scripts'))
from transfer_projection import binding, fingerprint, project

D = hashlib.sha256(b'original').hexdigest()
S = hashlib.sha256(b'derivative').hexdigest()
P = {'packet_id': 'packet-1', 'origin': 'origin-a', 'destination': 'receiver-b',
     'purpose': 'research-continuity'}


def source(i='s1', mode='COPIED_ALLOWED', classification='ORDINARY'):
    return {'id': i, 'revision': 'r1', 'kind': 'SOURCE', 'classification': classification,
            'mode': mode, 'evidence_class': 'CONDITIONAL',
            'source_status': 'OPENED_ORIGINAL_BYTES', 'original_sha256': D,
            'payload_sha256': D if mode == 'COPIED_ALLOWED' else S if mode in
            ('SANITIZED_DERIVATIVE', 'POINTER_ONLY') else None}


def claim(i='c1', routes=None, kind='CLAIM'):
    return {'id': i, 'revision': 'r1', 'kind': kind, 'classification': 'ORDINARY',
            'mode': 'SANITIZED_DERIVATIVE', 'evidence_class': 'SOURCE_REPORTED',
            'payload_sha256': S, 'routes': routes if routes is not None else [[ref('s1')]]}


def ref(i, basis='REFERENCE'):
    item = source(i) if isinstance(i, str) else i
    return {'id': item['id'], 'basis': basis, 'record_sha256': fingerprint(item)}


def receipt(item, kind, outcome='PASS', scope=P, sha=None):
    return {'binding': binding(scope, item), 'kind': kind, 'outcome': outcome,
            'sha256': sha if sha is not None else (item.get('original_sha256') if
            kind == 'ORIGINAL_CHECK' else item.get('payload_sha256') if kind == 'PACKET_CHECK' else None)}


def good(item, original=False):
    return [receipt(item, 'TRANSFER_REVIEW'), receipt(item, 'PACKET_CHECK')] + (
        [receipt(item, 'ORIGINAL_CHECK')] if original else [])


def run(items, receipts=(), scope=P):
    return project({'scope': scope, 'items': items, 'receipts': list(receipts)})


class TransferTests(unittest.TestCase):
    def test_no_receipts(self):
        s = source()
        self.assertEqual(run([s])['items']['s1']['transfer'], 'REQUEST_SCOPE')

    def test_transfer_review_not_packet_presence(self):
        s = source()
        r = run([s], [receipt(s, 'TRANSFER_REVIEW')])['items']['s1']
        self.assertEqual((r['transfer'], r['destination']), ('ELIGIBLE_FOR_LOCAL_PREPARATION', 'VERIFY_PACKET'))

    def test_packet_presence_not_transfer_review(self):
        s = source()
        self.assertEqual(run([s], [receipt(s, 'PACKET_CHECK')])['items']['s1']['destination'], 'REQUEST_SCOPE')

    def test_exact_copy_reference_not_original_review(self):
        s = source()
        r = run([s], good(s))['items']['s1']
        self.assertEqual(r['destination'], 'ACCEPT_AS_REFERENCE')
        self.assertFalse(r['original_checked_at_destination'])

    def test_exact_original_receipt(self):
        s = source()
        self.assertTrue(run([s], good(s, True))['items']['s1']['original_checked_at_destination'])

    def test_derivative_digest_is_not_original_digest(self):
        s = source(mode='SANITIZED_DERIVATIVE')
        self.assertFalse(run([s], good(s)+[receipt(s, 'ORIGINAL_CHECK', sha=S)])['items']['s1']['original_checked_at_destination'])

    def test_wrong_packet_digest(self):
        s = source()
        r = run([s], [receipt(s, 'TRANSFER_REVIEW'), receipt(s, 'PACKET_CHECK', sha=S)])
        self.assertEqual(r['items']['s1']['destination'], 'HOLD_CONFLICT')

    def test_conflicting_packet_receipt(self):
        s = source()
        self.assertEqual(run([s], good(s)+[receipt(s, 'PACKET_CHECK', 'FAIL')])['items']['s1']['destination'], 'HOLD_CONFLICT')

    def test_conflicting_review(self):
        s = source()
        self.assertEqual(run([s], good(s)+[receipt(s, 'TRANSFER_REVIEW', 'FAIL')])['items']['s1']['transfer'], 'HOLD_CONFLICT')

    def test_wrong_destination(self):
        s = source()
        self.assertEqual(run([s], good(s), {**P, 'destination': 'other'})['items']['s1']['destination'], 'REQUEST_SCOPE')

    def test_wrong_purpose(self):
        s = source()
        self.assertEqual(run([s], good(s), {**P, 'purpose': 'publish'})['items']['s1']['destination'], 'REQUEST_SCOPE')

    def test_wrong_packet(self):
        s = source()
        self.assertEqual(run([s], good(s), {**P, 'packet_id': 'p2'})['items']['s1']['destination'], 'REQUEST_SCOPE')

    def test_wrong_origin(self):
        s = source()
        self.assertEqual(run([s], good(s), {**P, 'origin': 'other'})['items']['s1']['destination'], 'REQUEST_SCOPE')

    def test_changed_revision(self):
        s = source()
        self.assertEqual(run([{**s, 'revision': 'r2'}], good(s))['items']['s1']['transfer'], 'REQUEST_SCOPE')

    def test_changed_payload(self):
        s = source(mode='SANITIZED_DERIVATIVE')
        self.assertEqual(run([{**s, 'payload_sha256': D}], good(s))['items']['s1']['transfer'], 'REQUEST_SCOPE')

    def test_protected_never_allowed(self):
        s = source(classification='PROTECTED')
        self.assertEqual(run([s], good(s, True))['items']['s1']['transfer'], 'EXCLUDE')

    def test_unknown_classification_hold(self):
        s = source(classification='UNKNOWN')
        self.assertEqual(run([s], good(s))['items']['s1']['transfer'], 'REQUEST_SCOPE')

    def test_missing_mode(self):
        s = source(mode='MISSING')
        self.assertEqual(run([s], [receipt(s, 'TRANSFER_REVIEW')])['items']['s1']['destination'], 'VERIFY_SOURCE')

    def test_excluded_mode(self):
        s = source(mode='EXCLUDED')
        self.assertEqual(run([s])['items']['s1']['transfer'], 'EXCLUDE')

    def test_pointer_not_source_access(self):
        s = source(mode='POINTER_ONLY')
        self.assertEqual(run([s], good(s))['items']['s1']['destination'], 'VERIFY_SOURCE')

    def test_pointer_plus_exact_original(self):
        s = source(mode='POINTER_ONLY')
        self.assertEqual(run([s], good(s, True))['items']['s1']['destination'], 'ACCEPT_AS_REFERENCE')

    def test_uninspected_original_no_hash_binding(self):
        s = {**source(mode='POINTER_ONLY'), 'source_status': 'SOURCE_REPORTED', 'original_sha256': None}
        self.assertEqual(run([s], good(s)+[receipt(s, 'ORIGINAL_CHECK', sha=D)])['items']['s1']['destination'], 'VERIFY_SOURCE')

    def test_exact_copy_requires_original_bytes(self):
        with self.assertRaises(ValueError):
            run([{**source(), 'source_status': 'SOURCE_REPORTED'}])

    def test_copy_requires_equal_digest(self):
        with self.assertRaises(ValueError):
            run([{**source(), 'payload_sha256': S}])

    def test_claim_preserves_evidence_class(self):
        s, c = source(), claim()
        r = run([s,c], good(s,True)+good(c))['items']['c1']
        self.assertEqual((r['destination'], r['evidence_class']), ('ACCEPT_AS_REFERENCE','SOURCE_REPORTED'))

    def test_no_original_basis_substitution(self):
        s,c = source(),claim(routes=[[ref('s1','ORIGINAL')]])
        self.assertEqual(run([s,c],good(s)+good(c))['items']['c1']['destination'],'HOLD_DEPENDENCY')

    def test_original_basis_satisfied(self):
        s,c = source(),claim(routes=[[ref('s1','ORIGINAL')]])
        self.assertEqual(run([s,c],good(s,True)+good(c))['items']['c1']['destination'],'ACCEPT_AS_REFERENCE')

    def test_missing_dependency_no_promotion(self):
        c=claim(routes=[[ref('missing')]])
        self.assertEqual(run([c],good(c))['items']['c1']['destination'],'HOLD_DEPENDENCY')

    def test_alternative_route_survives(self):
        a,b=source('a',classification='PROTECTED'),source('b')
        c=claim(routes=[[ref(a)],[ref(b)]])
        self.assertEqual(run([a,b,c],good(a)+good(b)+good(c))['items']['c1']['satisfied_routes'],[1])

    def test_and_requires_all(self):
        a,b=source('a'),source('b'); c=claim(routes=[[ref(a),ref(b)]])
        self.assertEqual(run([a,b,c],good(a)+good(c))['items']['c1']['destination'],'HOLD_DEPENDENCY')

    def test_transitive_dependency(self):
        s,c=source(),claim(); d=claim('c2',[[ref(c)]])
        self.assertEqual(run([d,c,s],good(s)+good(c)+good(d))['items']['c2']['destination'],'ACCEPT_AS_REFERENCE')

    def test_transitive_missing(self):
        c=claim();d=claim('c2',[[ref(c)]])
        self.assertEqual(run([d,c],good(c)+good(d))['items']['c2']['destination'],'HOLD_DEPENDENCY')

    def test_native_authority_never_transfers(self):
        s,c=source(),claim(kind='AUTHORITY')
        r=run([s,c],good(s)+good(c))
        self.assertEqual(r['items']['c1']['destination'],'RECHECK_AT_DESTINATION')
        self.assertFalse(r['native_authority_granted'])

    def test_state_never_transfers_as_current(self):
        s,c=source(),claim(kind='STATE')
        self.assertEqual(run([s,c],good(s)+good(c))['items']['c1']['destination'],'RECHECK_AT_DESTINATION')

    def test_authority_cannot_unlock_downstream(self):
        s,c=source(),claim(kind='AUTHORITY');d=claim('c2',[[ref(c)]])
        self.assertEqual(run([s,c,d],good(s)+good(c)+good(d))['items']['c2']['destination'],'HOLD_DEPENDENCY')

    def test_empty_support_not_vacuous(self):
        c=claim(routes=[])
        self.assertEqual(run([c],good(c))['items']['c1']['destination'],'HOLD_DEPENDENCY')

    def test_empty_route_invalid(self):
        with self.assertRaises(ValueError): run([claim(routes=[[]])])

    def test_duplicate_id_invalid(self):
        with self.assertRaises(ValueError): run([source(),source()])

    def test_cycle_invalid_even_with_alternative(self):
        a,b=claim('a',[[ref('b')],[ref('s1')]]),claim('b',[[ref('a')]])
        with self.assertRaises(ValueError): run([a,b,source()])

    def test_original_basis_for_claim_invalid(self):
        a=claim('a'); b=claim('b',[[ref(a,'ORIGINAL')]])
        with self.assertRaises(ValueError): run([a,b])

    def test_opaque_result_no_payload_or_locator(self):
        s=source(); result=run([s],good(s))
        self.assertNotIn('payload_sha256',result['items']['s1'])
        self.assertFalse(result['transfer_performed'])

    def test_no_mutation(self):
        s,c=source(),claim(); items=[s,c]; before=copy.deepcopy(items)
        run(items,good(s)+good(c)); self.assertEqual(items,before)

    def test_replaced_dependency_not_accepted_even_with_fresh_receipts(self):
        s,c=source(),claim()
        new={**s,'revision':'r2'}
        self.assertEqual(run([new,c],good(new,True)+good(c))['items']['c1']['destination'],'HOLD_DEPENDENCY')

    def test_same_revision_changed_bytes_not_accepted(self):
        s,c=source(),claim()
        new={**s,'payload_sha256':S,'original_sha256':S}
        self.assertEqual(run([new,c],good(new,True)+good(c))['items']['c1']['destination'],'HOLD_DEPENDENCY')

    def test_same_revision_different_evidence_class_not_accepted(self):
        s,c=source(),claim()
        new={**s,'evidence_class':'PROPOSED_ONLY'}
        self.assertEqual(run([new,c],good(new,True)+good(c))['items']['c1']['destination'],'HOLD_DEPENDENCY')

    def test_rebound_claim_can_be_reviewed_separately(self):
        s,c=source(),claim()
        new={**s,'revision':'r2'}
        changed={**c,'routes':[[ref(new)]]}
        self.assertEqual(run([new,changed],good(new)+good(c))['items']['c1']['destination'],'REQUEST_SCOPE')
        self.assertEqual(run([new,changed],good(new)+good(changed))['items']['c1']['destination'],'ACCEPT_AS_REFERENCE')

    def test_64_route_combinations_against_boolean_oracle(self):
        for bits in itertools.product([False,True],repeat=6):
            with self.subTest(bits=bits):
                sources=[source(str(i),mode='SANITIZED_DERIVATIVE') for i in range(3)]
                c=claim(routes=[[ref(sources[0]),ref(sources[1],'ORIGINAL')],[ref(sources[2],'ORIGINAL')]])
                rec=good(c)
                for i,s in enumerate(sources):
                    if bits[i]: rec+=good(s)
                    if bits[3+i]:rec.append(receipt(s,'ORIGINAL_CHECK'))
                expected=(bits[0] and bits[1] and bits[4]) or (bits[2] and bits[5])
                self.assertEqual(run(sources+[c],rec)['items']['c1']['destination']=='ACCEPT_AS_REFERENCE',expected)

if __name__=='__main__':unittest.main()
