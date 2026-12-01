"""Public W03B development checks; exact finite/symbolic model, not model trials."""
import importlib.util
import itertools
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1] / 'skills'


def load(owner, script):
    path = ROOT / owner / 'scripts' / (script + '.py')
    sys.path.insert(0, str(path.parent))
    try:
        spec = importlib.util.spec_from_file_location('w03b_' + script, path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod
    finally:
        sys.path.pop(0)


closure = load('representation-escape', 'boolean_closure')
infer = load('target-first-inference', 'finite_target')
design = load('fsdp-observability-design', 'finite_target_design')
synth = load('constraint-guided-constructive-synthesis', 'synthesize')
bridge = load('mechanism-bridge-validator', 'finite_bridge')

WORLDS = list(itertools.product((0, 1), repeat=2))
IDS = [''.join(map(str, w)) for w in WORLDS]
TARGETS = dict(zip(IDS, [int(x == y) for x, y in WORLDS]))


def finite_case(table, observed=None):
    # Only this singleton menu is jointly available: do not relax the one-bit budget.
    return {'models': [{'id': k, 'target': v} for k, v in TARGETS.items()],
            'measurements': {'read': dict(zip(IDS, map(int, table)))},
            'observations': {} if observed is None else {'read': observed}}


def bridge_case(table, split=False):
    s = {'0': {'observation': '0', 'property': 'pending', 'actions': {'choose1': 'done'}},
         '1': {'observation': '1', 'property': 'pending', 'actions': {'choose0': 'done'}},
         'done': {'observation': 'done', 'property': 'complete', 'actions': {'hold': 'done'}}}
    t = {k: {'observation': str(v), 'property': 'pending',
             'actions': {('alt0' if split and k == '11' else 'act' + str(1 - TARGETS[k])): 'd'}}
         for k, v in zip(IDS, table)}
    t['d'] = {'observation': 'done', 'property': 'complete', 'actions': {'hold': 'd'}}
    am = {'act0': 'choose0', 'act1': 'choose1', 'hold': 'hold'}
    if split:
        am['alt0'] = 'choose0'
    return {'source': {'states': s, 'initial': ['0', '1']},
            'target': {'states': t, 'initial': IDS},
            'state_map': {**{k: str(v) for k, v in TARGETS.items()}, 'd': 'done'},
            'action_map': am}


class W03BConsumerComposition(unittest.TestCase):
    def test_exact_closure_independent_fixed_point(self):
        # Independent vector semantics for every subset of the four offered gates.
        for n in range(5):
            for ops in itertools.combinations(closure.VALID_OPERATORS, n):
                seen = {(0, 0, 1, 1), (0, 1, 0, 1)}
                while True:
                    nxt = set(seen)
                    for a in seen:
                        if 'not' in ops:
                            nxt.add(tuple(1 - v for v in a))
                        for b in seen:
                            for gate, fn in [('and', min), ('or', max), ('xor', lambda x, y: int(x != y))]:
                                if gate in ops:
                                    nxt.add(tuple(map(fn, a, b)))
                    if nxt == seen:
                        break
                    seen = nxt
                r = closure.analyze(ops, 'xnor')
                self.assertEqual(set(r['reachable_tables']), {''.join(map(str, a)) for a in seen})
                self.assertEqual(r['target_reachable'], (1, 0, 0, 1) in seen)

    def test_one_bit_obstruction_and_admitted_escape(self):
        old = closure.analyze(['and', 'or'], 'xnor')
        self.assertFalse(old['target_reachable'])
        for table in old['reachable_tables']:
            # Even an unrestricted downstream decoder cannot identify equality.
            payload = finite_case(table)
            self.assertEqual(design.analyze(payload)['design']['status'],
                             'IMPOSSIBLE_WITH_OFFERED_MEASUREMENTS')
            self.assertEqual(infer.analyze(payload)['design']['status'],
                             'IMPOSSIBLE_WITH_OFFERED_MEASUREMENTS')
        new = closure.analyze(['and', 'or', 'not'], 'xnor')
        self.assertTrue(new['target_reachable'])
        self.assertEqual(new['target_truth_table'], '1001')
        self.assertEqual(closure.eval_tree(new['witness_tree']), closure.TARGET_TABLES['xnor'])
        self.assertEqual(design.analyze(finite_case('1001'))['design']['minimum_count'], 1)
        for r in (0, 1):
            result = infer.analyze(finite_case('1001', r))
            self.assertEqual((result['status'], result['target']), ('TARGET_IDENTIFIED', r))
        # Changed requirement: AND is expressible with the original grammar.
        self.assertTrue(closure.analyze(['and', 'or'], 'and')['target_reachable'])
        # Changed budget: the original leaves jointly distinguish all four worlds.
        payload = {'models': finite_case('1001')['models'], 'measurements': {
            'x': dict(zip(IDS, [x for x, y in WORLDS])),
            'y': dict(zip(IDS, [y for x, y in WORLDS]))}}
        self.assertEqual(design.analyze(payload)['design']['minimum_count'], 2)

    def test_nonproduct_feasible_family(self):
        F = {w for w in itertools.product((0, 1), repeat=3) if sum(w) % 2 == 0}
        # Any sound product covering F must contain every coordinate projection.
        self.assertEqual(len(set(itertools.product(*[set(w[i] for w in F) for i in range(3)]))), 8)
        self.assertEqual(len(F), 4)
        self.assertEqual({(x, y, x ^ y) for x, y in WORLDS}, F)
        # If third control must remain independent the coupled decoder is not admissible.
        self.assertNotIn((1, 0, 0), F)
        product = {(x, y, 0) for x, y in WORLDS}
        self.assertEqual(product, set(itertools.product((0, 1), (0, 1), (0,))))

    def test_synthesis_consumes_the_admitted_observation(self):
        m = {'variables': ['r'], 'constants': [0, 1], 'operators': ['add', 'sub'],
             'rows': [{'id': 'r0', 'values': [0]}, {'id': 'r1', 'values': [1]}],
             'constraints': [{'id': 'sum', 'terms': {'r0': 1, 'r1': 1}, 'lower': 1, 'upper': 1},
                             {'id': 'origin', 'terms': {'r0': 1}, 'lower': 1, 'upper': 1}],
             'initial_constraints': ['origin'], 'max_nodes': 3, 'max_attempts': 10000}
        r = synth.solve(m)
        self.assertEqual(r['status'], 'VERIFIED_FINITE')
        # Use independent evaluations, not the helper's display formula as code.
        def evaluate(expr, v):
            op = expr[0]
            if op == 'var':
                self.assertEqual(expr[1], 'r')
                return v
            if op == 'const':
                return expr[1]
            self.assertIn(op, ('add', 'sub'))
            a, b = (evaluate(child, v) for child in expr[1:])
            return a + b if op == 'add' else a - b
        self.assertEqual(tuple(evaluate(r['expression'], v) for v in (0, 1)), (1, 0))
        self.assertEqual(r['values'], {'r0': 1, 'r1': 0})
        m['max_nodes'] = 1
        self.assertEqual(synth.solve(m)['status'], 'NO_SOLUTION_WITHIN_BOUND')

    def test_bridge_direction_and_information_timing(self):
        positive = bridge.solve(bridge_case('1001'))
        self.assertTrue(positive['trace_transfer'])
        self.assertEqual(positive['uniform_lift_certificate'], 'CERTIFIED')
        late = bridge.solve(bridge_case('0000'))
        self.assertTrue(late['trace_transfer'])
        self.assertEqual(late['uniform_lift_certificate'], 'NOT_CERTIFIED')
        self.assertTrue(late['observation_collisions'])
        split = bridge.solve(bridge_case('1001', split=True))
        self.assertTrue(split['trace_transfer'])
        self.assertEqual(split['uniform_lift_certificate'], 'NOT_CERTIFIED')
        self.assertTrue(split['missing_lifts'])
        for obs in ('0000', '1001'):
            # No false physical claim: compare pre-action observations only.
            compatible = {k for k, v in zip(IDS, obs) if v == obs[0]}
            self.assertEqual(len({TARGETS[k] for k in compatible}) == 1, obs == '1001')


if __name__ == '__main__':
    unittest.main()
