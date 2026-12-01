"""Synthetic exact-model composition of three admitted scientific operations.

No model trial, installation, field experiment or router-activation inference.
The sibling Skill scripts remain their owners' unmodified implementations.
"""
import importlib.util
from fractions import Fraction as Q
from itertools import product
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


def load(owner, script):
    path = ROOT / 'skills' / owner / 'scripts' / (script + '.py')
    spec = importlib.util.spec_from_file_location(script, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


moments = load('fsdp-creativity-first', 'moment_slack')
choice = load('be-creative', 'choice_interface')
order = load('frontier-scientific-discovery-protocol', 'order_probe')
C = (1, 0, 0)
# State is (readout, exact third moment, regime), not an actual instrument.
H = ((0, 0, 1), (0, 1, 0), (0, 0, 1))
K = ((0, 1, 0), (0, 1, 0), (0, 0, 1))
LIB = [('H', H), ('K', K)]
MAPS = dict(LIB)
M, S = Q(1, 2), Q(1, 3)
LOW, HIGH = moments.bounds(M, S)
WORLDS = {f'{i}{j}': (Q(0), t, Q(j))
          for i, t in enumerate((LOW, HIGH)) for j in (0, 1)}


def mv(mat, x):
    return tuple(sum(a*b for a, b in zip(row, x)) for row in mat)


def signals(word, history=True):
    result = {}
    for name, initial in WORLDS.items():
        state, readings = initial, [initial[0]]
        for op in word:
            state = mv(MAPS[op], state)
            readings.append(state[0])
        result[name] = [','.join(map(str, readings if history else readings[-1:]))]
    return result


def decide(word, mode='moment', history=True):
    if mode == 'moment':
        accept = {w: ['P' if t < Q(1, 4) else 'Q']
                  for w, (_, t, _) in WORLDS.items()}
    elif mode == 'joint':
        accept = {w: ['P' if w[0] == w[1] else 'Q'] for w in WORLDS}
    else:
        raise ValueError('unsupported worked example target')
    return choice.analyze(accept, signals(word, history))


class ConsumerComposition(unittest.TestCase):
    def test_moment_certificate_feasible_worlds(self):
        laws = moments.endpoint_laws(M, S)
        for law, target in zip(laws, (LOW, HIGH)):
            self.assertEqual(sum(p for x, p in law), 1)
            self.assertEqual(sum(x*p for x, p in law), M)
            self.assertEqual(sum(x*x*p for x, p in law), S)
            self.assertEqual(sum(x**3*p for x, p in law), target)
        self.assertEqual((LOW, HIGH), (Q(2, 9), Q(5, 18)))

    def test_revealing_suffix_for_wrong_pair_not_decision(self):
        contrast = order.shortest_suffix((0, 0, 1), C, LIB)
        self.assertEqual(contrast['word'], ('H',))
        self.assertEqual(contrast['contrast'], 1)
        self.assertFalse(decide(('H',))['observation_policy_feasible'])

    def test_target_sufficient_without_full_state(self):
        contrast = order.shortest_suffix((0, HIGH-LOW, 0), C, LIB)
        self.assertEqual(contrast['word'], ('K',))
        result = decide(('K',))
        self.assertTrue(result['observation_policy_feasible'])
        self.assertEqual(len(result['observations']), 2)
        self.assertTrue(all(len(c['worlds']) == 2 for c in result['observations'].values()))
        self.assertFalse(decide(())['observation_policy_feasible'])

    def test_new_consumer_changes_required_information(self):
        self.assertTrue(decide(('K',), 'moment')['observation_policy_feasible'])
        self.assertFalse(decide(('K',), 'joint')['observation_policy_feasible'])
        self.assertFalse(decide(('H',), 'joint')['observation_policy_feasible'])
        self.assertTrue(decide(('H', 'K'), 'joint')['observation_policy_feasible'])
        self.assertTrue(decide(('K', 'H'), 'joint')['observation_policy_feasible'])

    def test_endpoint_projection_loses_history(self):
        self.assertTrue(decide(('H', 'K'), 'joint')['observation_policy_feasible'])
        self.assertFalse(decide(('H', 'K'), 'joint', False)['observation_policy_feasible'])
        for n in range(5):
            for word in product(('H', 'K'), repeat=n):
                self.assertFalse(decide(word, 'joint', False)['observation_policy_feasible'])

    def test_complete_observation_does_not_invent_action(self):
        accept = {w: ['P'] for w in WORLDS}
        accept['11'] = []
        result = choice.analyze(accept, signals(('H', 'K')))
        self.assertFalse(result['observation_policy_feasible'])
        self.assertEqual(result['uncovered_worlds'], ['11'])

    def test_noisy_outcomes_can_destroy_decoder(self):
        accept = {w: ['P' if w[0] == '0' else 'Q'] for w in WORLDS}
        # Both moment classes can yield label 'overlap'. These are declared
        # possible outcomes, not probabilities or measured sensor error.
        possible = {w: [w[0], 'overlap'] for w in WORLDS}
        result = choice.analyze(accept, possible)
        self.assertFalse(result['observation_policy_feasible'])
        self.assertEqual(result['observations']['overlap']['common_actions'], [])

    def test_direct_sufficient_needs_no_peer_chain(self):
        accept = {w: ['P'] for w in WORLDS}
        result = choice.analyze(accept, signals(()))
        self.assertEqual(result['common_actions'], ['P'])
        self.assertTrue(result['observation_policy_feasible'])


if __name__ == '__main__':
    unittest.main()
