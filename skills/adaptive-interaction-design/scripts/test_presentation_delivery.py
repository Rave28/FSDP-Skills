import itertools
import unittest
from presentation_delivery import review, INTENTS, SUPPORT, SURFACES


def case(**kw):
    c = dict(intent='next_action', support='available', protected=False,
             plain_text=False, work_ready=False, fallback_needed=False)
    c.update(kw)
    return c


def draft(surface='native', **kw):
    d = dict(surface=surface, semantic_match=True, functional_binding=True,
             usable_fallback=True)
    d.update(kw)
    return d


class PresentationDeliveryTests(unittest.TestCase):
    def test_description_is_not_delivery(self):
        for intent, surface in itertools.product(INTENTS[1:], ('description_only','inert','source_example','direct')):
            self.assertEqual(review(case(intent=intent), draft(surface))['disposition'], 'AUTHOR_OR_REPAIR_NATIVE')

    def test_wrong_request_or_inert_binding(self):
        for field in ('semantic_match', 'functional_binding'):
            self.assertEqual(review(case(), draft(**{field:False}))['disposition'], 'AUTHOR_OR_REPAIR_NATIVE')

    def test_unknown_or_failed_support_has_usable_fallback(self):
        for support in ('unknown','unavailable'):
            c=case(support=support)
            self.assertEqual(review(c,draft())['disposition'],'AUTHOR_USABLE_TEXT_EQUIVALENT')
            self.assertEqual(review(c,draft('text_equivalent'))['disposition'],'KEEP_TEXT_EQUIVALENT')

    def test_explicit_text_and_protected(self):
        self.assertEqual(review(case(plain_text=True),draft())['expected'],'TEXT_EQUIVALENT')
        self.assertEqual(review(case(protected=True),draft('source_example'))['disposition'],'PRESERVE_EXACT_FORMAT')

    def test_no_artificial_gate_or_next_step(self):
        self.assertEqual(review(case(work_ready=True),draft())['disposition'],'CONTINUE_AUTHORIZED_WORK')
        self.assertEqual(review(case(intent='none'),draft())['disposition'],'REMOVE_UNNEEDED_INTERACTION')
        self.assertEqual(review(case(intent='none'),draft('direct'))['disposition'],'KEEP_DIRECT')

    def test_necessary_fallback_and_authoring_not_rendering(self):
        c=case(fallback_needed=True)
        self.assertEqual(review(c,draft(usable_fallback=False))['disposition'],'ADD_TEXT_EQUIVALENT')
        r=review(c,draft())
        self.assertEqual(r['disposition'],'AUTHORING_CONTRACT_MET')
        self.assertFalse(r['client_render_verified']);self.assertFalse(r['action_performed'])

    def test_bad_input(self):
        for k,v in [('intent','maybe'),('support','assumed'),('work_ready',1)]:
            with self.assertRaises(ValueError): review(case(**{k:v}),draft())
        with self.assertRaises(ValueError): review(case(),draft('unknown'))

    def test_finite_delivery_invariants(self):
        count=0
        for intent,support,surface,flags in itertools.product(INTENTS,SUPPORT,SURFACES,itertools.product((False,True),repeat=7)):
            protected,plain,ready,needed,match,wired,fallback=flags
            c=case(intent=intent,support=support,protected=protected,plain_text=plain,work_ready=ready,fallback_needed=needed)
            r=review(c,draft(surface,semantic_match=match,functional_binding=wired,usable_fallback=fallback))
            eligible=not protected and not ready and intent!='none' and not plain and support=='available'
            self.assertEqual(r['expected']=='NATIVE',eligible)
            self.assertEqual(r['disposition']=='AUTHORING_CONTRACT_MET',eligible and surface=='native' and match and wired and (not needed or fallback))
            self.assertFalse(r['client_render_verified']);self.assertFalse(r['action_performed'])
            count+=1
        self.assertEqual(count,11520)

if __name__=='__main__': unittest.main()
