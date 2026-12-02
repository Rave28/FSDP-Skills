"""Fresh authored finite contrasts; no prose parsing or reader-response claim."""
import copy
import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location(
    'w05d2_story_continuity',
    ROOT / 'skills/literary-narrative-aesthetic-reasoning/scripts/story_continuity.py',
)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


def scene(earlier_source):
    """Same presented action, different unpresented access to a true fact.

    A narrator tells the reader that the route has closed. A porter sets a
    sealed notice on Alya's desk. She slips it into a drawer. Later she reads
    it. In one declared history she already learned the closure independently.
    Neither history declares her motive. Knowledge is not motive.
    """
    return {
        'characters': ['Alya'],
        'facts': [{'id': 'route_closed', 'available': 'notice_written'},
                  {'id': 'notice_delivered', 'available': 'delivery'}],
        'initial_knowledge': {}, 'initial_reader': [],
        'events': [
            {'id': 'notice_written', 'require': {}, 'learn':
                {'Alya': ['route_closed']} if earlier_source else {}},
            {'id': 'delivery', 'require': {}, 'learn': {'Alya': ['notice_delivered']}},
            {'id': 'opening', 'require': {'Alya': ['notice_delivered']},
             'learn': {'Alya': ['route_closed']}},
        ],
        'discourse': [
            {'id': 'prologue', 'event': 'notice_written', 'phase': 'after',
             'viewpoint': None, 'viewpoint_requires': [], 'reader_requires': [],
             'reveal': ['route_closed']},
            {'id': 'drawer', 'event': 'delivery', 'phase': 'after',
             'viewpoint': 'Alya', 'viewpoint_requires': ['notice_delivered'],
             'reader_requires': [], 'reveal': ['notice_delivered']},
            {'id': 'reading', 'event': 'opening', 'phase': 'after',
             'viewpoint': 'Alya', 'viewpoint_requires': ['route_closed'],
             'reader_requires': ['route_closed'], 'reveal': []},
        ],
    }


class LiteraryDisclosureTests(unittest.TestCase):
    def test_same_disclosure_distinct_character_histories(self):
        a, b = (MODULE.run(scene(x)) for x in (True, False))
        self.assertEqual(a['status'], 'CONSISTENT_DECLARED_LEDGER')
        self.assertEqual(b['status'], 'CONSISTENT_DECLARED_LEDGER')
        self.assertEqual(a['reader_ledger'], b['reader_ledger'])
        self.assertIn('route_closed', a['story_knowledge']['delivery']['after']['Alya'])
        self.assertNotIn('route_closed', b['story_knowledge']['delivery']['after']['Alya'])

    def test_literal_knowledge_claim_discriminates(self):
        a, b = scene(True), scene(False)
        for d in (a, b):
            d['discourse'][1]['viewpoint_requires'].append('route_closed')
        self.assertEqual(MODULE.run(a)['issues'], [])
        self.assertEqual(MODULE.run(b)['issues'], [{
            'kind': 'VIEWPOINT_KNOWLEDGE_PREREQUISITE', 'location': 'drawer',
            'facts': ['route_closed'], 'character': 'Alya',
        }])

    def test_disclosure_order_is_independent_of_story_knowledge(self):
        d = scene(False)
        before = MODULE.run(d)
        d['discourse'].append(d['discourse'].pop(0))
        after = MODULE.run(d)
        self.assertEqual(before['story_knowledge'], after['story_knowledge'])
        self.assertEqual(after['issues'], [{
            'kind': 'READER_DISCLOSURE_PREREQUISITE', 'location': 'reading',
            'facts': ['route_closed'],
        }])

    def test_repeated_reveal_does_not_create_character_knowledge(self):
        d = scene(False)
        original = MODULE.run(d)
        changed = copy.deepcopy(d)
        changed['discourse'][1]['reveal'].append('route_closed')
        after = MODULE.run(changed)
        self.assertEqual(after['issues'], [])
        self.assertEqual(after['story_knowledge'], original['story_knowledge'])
        self.assertEqual(after['first_reader_disclosure']['route_closed'], 'prologue')


if __name__ == '__main__':
    unittest.main()
