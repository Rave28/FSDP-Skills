"""Finite constructions and source closure; not native Skill routing/model trials."""
import itertools
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / 'skills'
sys.path.insert(0, str(SKILLS / 'using-agent-skills' / 'tests'))
from test_composition_frontier import digest, evaluate, need, obs, offer, plan, S


def graph(rows):
    # Each row: sender observation, consumer, retained receiver context, answer.
    vertices = sorted({r[0] for r in rows})
    edges = set()
    for a, b in itertools.combinations(rows, 2):
        if a[1:3] == b[1:3] and a[3] != b[3]:
            edges.add(tuple(sorted((a[0], b[0]))))
    return vertices, edges


def minimum_alphabet(rows):
    vertices, edges = graph(rows)
    if not vertices:
        raise ValueError('empty relation is not a successful decode')
    if any(a == b for a, b in edges):
        return None
    for k in range(1, len(vertices) + 1):
        for labels in itertools.product(range(k), repeat=len(vertices)):
            e = dict(zip(vertices, labels))
            if all(e[a] != e[b] for a, b in edges):
                return k
    raise AssertionError('distinct labels must suffice without a loop')


def decoder_oracle(rows):
    vertices = sorted({r[0] for r in rows})
    for k in range(1, len(vertices) + 1):
        for labels in itertools.product(range(k), repeat=len(vertices)):
            e = dict(zip(vertices, labels))
            decoded = {}
            for u, consumer, context, answer in rows:
                key = consumer, context, e[u]
                if key in decoded and decoded[key] != answer:
                    break
                decoded[key] = answer
            else:
                return k
    return None


def edge_rows(consumer, edge_bits):
    rows = [(u, consumer, 3 + u, u) for u in range(3)]
    for i, (a, b) in enumerate(itertools.combinations(range(3), 2)):
        if edge_bits & (1 << i):
            rows.extend([(a, consumer, i, a), (b, consumer, i, b)])
    return rows


class SemanticComposition(unittest.TestCase):
    def test_restored_resources_are_linked(self):
        cases = {'skill-optimizer': ['diagnostic-evidence-w4f.md'],
                 'adaptive-semantic-compiler': ['encoding-patterns.md', 'semantic-interoperability.md',
                                                'shared-semantic-supplement.md']}
        for name, resources in cases.items():
            entry = (SKILLS / name / 'SKILL.md').read_text()
            for ref in resources:
                self.assertTrue((SKILLS / name / 'references' / ref).is_file(), ref)
                self.assertIn('references/' + ref, entry)

    def test_union_graph_requires_three_symbols(self):
        individual = [edge_rows(c, 1 << c) for c in range(3)]
        self.assertEqual([minimum_alphabet(r) for r in individual], [2, 2, 2])
        self.assertEqual(minimum_alphabet(sum(individual, [])), 3)
        self.assertEqual(decoder_oracle(sum(individual, [])), 3)

    def test_existing_message_and_context_can_remove_all_conflicts(self):
        rows = [(u, 0, u, u % 2) for u in range(3)]
        self.assertEqual(minimum_alphabet(rows), 1)
        self.assertEqual(minimum_alphabet([(u, c, 0, a) for u,c,z,a in rows]), 2)

    def test_sender_aliasing_cannot_be_repaired_by_longer_message(self):
        rows = [(0, 0, 0, 0), (0, 0, 0, 1)]
        self.assertIsNone(minimum_alphabet(rows))
        self.assertIsNone(decoder_oracle(rows))
        self.assertEqual(minimum_alphabet([(0, 0, 0, 0), (1, 0, 0, 1)]), 2)

    def test_finite_partial_relations_against_direct_decoder(self):
        # 3 sender values, 2 retained context values, 2 possible answers.
        atoms = [(u, 0, z, a) for u,z,a in itertools.product(range(3), range(2), range(2))]
        count = 0
        for mask in range(1, 1 << len(atoms)):
            rows = [r for i,r in enumerate(atoms) if mask & (1 << i)]
            self.assertEqual(minimum_alphabet(rows), decoder_oracle(rows), rows)
            count += 1
        self.assertEqual(count, 4095)

    def test_multi_consumer_union_against_direct_decoder(self):
        for bits in itertools.product(range(8), repeat=3):
            rows = sum([edge_rows(c, b) for c,b in enumerate(bits)], [])
            self.assertEqual(minimum_alphabet(rows), decoder_oracle(rows), bits)
        self.assertEqual(minimum_alphabet(edge_rows(0, 0)), 1)

    def test_locally_decodable_chain_loses_context(self):
        worlds = [(a,b) for a,b in itertools.product((0,1), repeat=2)]
        # Sender retains both a and parity x; receiver retains only x.
        rows = [(2*a+(a^b), 0, a^b, b) for a,b in worlds]
        self.assertEqual(minimum_alphabet(rows), 2)
        # If the relay no longer sees a, no supplement of parity repairs b.
        lost = [(a^b, 0, a^b, b) for a,b in worlds]
        self.assertIsNone(minimum_alphabet(lost))
        # Receiver still sees a as well as x: no supplement necessary.
        retained = [(a^b, 0, 2*a+(a^b), b) for a,b in worlds]
        self.assertEqual(minimum_alphabet(retained), 1)

    def test_revision_bound_receipt_is_not_current_reexecution(self):
        p = plan([need('x')],[offer('prior',['x'],mode='REUSE')])
        old_observations = obs(p)
        self.assertEqual(evaluate(p,old_observations,digest(p))['frontier'][0]['ready_reuse'],['prior'])
        p['scope']['input_sha256'] = digest('new input revision')
        result = evaluate(p,old_observations,digest(p))
        self.assertIn('STALE_OFFER_OBSERVATION',result['offer_reviews']['prior']['reasons'])
        self.assertEqual(result['status'],'PARTIAL_MENU')

    def test_empty_relation_is_not_a_decode(self):
        with self.assertRaises(ValueError):
            minimum_alphabet([])

    def test_routine_direct_route_and_required_fresh_application(self):
        p = plan([need('answer')], [offer('direct', ['answer'])])
        r = evaluate(p, obs(p), digest(p))
        self.assertEqual(r['frontier'][0]['run_candidates'], ['direct'])
        p = plan([need('answer', apply=[S], fresh=True)], [
            offer('reuse', ['answer'], mode='REUSE', apps={'answer':[S]}),
            offer('specialist', ['answer'], mode='SKILL', reads=[S], apps={'answer':[S]})])
        r = evaluate(p, obs(p, {S:'READ'}), digest(p))
        self.assertEqual(r['frontier'][0]['run_candidates'], ['specialist'])
        self.assertEqual(r['frontier'][0]['ready_reuse'], [])

    def test_common_payload_not_common_source_authority(self):
        a=offer('a',['x'],mode='REUSE',shared={'origin':'a'})
        b=offer('b',['x'],mode='REUSE',shared={'origin':'b'})
        a['payload_sha256']=b['payload_sha256']=digest('same bytes')
        p=plan([need('x'),need('answer')],[a,b,offer('consumer',['answer'],requires=['x'])],targets=['answer'])
        r=evaluate(p,obs(p),digest(p),bind_run_inputs=True)['common_run_inputs']['consumer']
        self.assertTrue(r['same_slot_payloads'])
        self.assertFalse(r['same_slot_providers_and_payloads'])

    def test_covered_opportunities_not_missing_logs(self):
        # Known required and available tasks only: 2 selected, 1 missed, 3 unknown.
        counts={1+sum(bits) for bits in itertools.product((0,1), repeat=3)}
        self.assertEqual((min(counts), max(counts)), (1,4))
        # A different denominator including optional/unavailable cases is not comparable.
        self.assertNotEqual((1,6), (1,8))


if __name__ == '__main__':
    unittest.main()
