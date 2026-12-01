"""Exact finite development contrasts; not observed model routing or efficacy."""
import importlib.util
import itertools
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


def load(owner, name):
    spec = importlib.util.spec_from_file_location(name, ROOT / 'skills' / owner / 'scripts' / (name + '.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


ace = load('adaptive-intellectual-effort', 'effort_policy')
monitor = load('conversation-continuity-monitor', 'monitor')


def cells(worlds, probes):
    result = {}
    for w in worlds:
        result.setdefault(tuple(p[w] for p in probes), []).append(w)
    return list(result.values())


def conflicts(feasible):
    """Inclusion-minimal incompatible world subsets; a finite proof witness."""
    found = []
    for size in range(1, len(feasible) + 1):
        for subset in itertools.combinations(feasible, size):
            group = frozenset(subset)
            if not any(old <= group for old in found) and not set.intersection(*(feasible[w] for w in group)):
                found.append(group)
    return found


def separates(group, probe):
    return len({probe[w] for w in group}) > 1


def decoder_exists(feasible, probes):
    # Independent oracle: enumerate actual choices on each information cell.
    partition = cells(feasible, probes)
    actions = sorted(set.union(*feasible.values()))
    return any(all(a in feasible[w] for a, group in zip(choices, partition) for w in group)
               for choices in itertools.product(actions, repeat=len(partition)))


def model(feasible, probes, budget=1, blocked=None):
    ops = {k: 1 for k in probes}
    return dict(schema_version=1, model_id='joint-commitment',
                target='Synthetic exact common executable action; partial report is not completion',
                budget=budget, initial=list(feasible), operations=ops,
                states={w: dict(terminals={'partial': 0, **{a: 2 for a in actions}},
                                transitions={k: dict(next=w, observation=str(p[w]))
                                             for k, p in probes.items() if (w, k) != blocked})
                        for w, actions in feasible.items()})


class EffortComposition(unittest.TestCase):
    def setUp(self):
        self.f = {'u': {'a', 'b'}, 'v': {'b', 'c'}, 'w': {'a', 'c'}}
        self.split = {'u': 0, 'v': 0, 'w': 1}
        self.constant = {w: 0 for w in self.f}

    def test_pairwise_compatibility_not_joint(self):
        self.assertTrue(all(self.f[u] & self.f[v] for u, v in itertools.combinations(self.f, 2)))
        self.assertEqual(conflicts(self.f), [frozenset(self.f)])
        self.assertFalse(decoder_exists(self.f, []))
        self.assertTrue(decoder_exists(self.f, [self.split]))
        self.assertFalse(decoder_exists(self.f, [self.constant]))

    def test_conflict_hitting_equivalence_to_actual_decoder(self):
        worlds = ('u', 'v', 'w')
        actions = ('a', 'b', 'c')
        # Include empty feasible sets: single-world obstruction cannot be separated.
        subsets = [{a for a, b in zip(actions, mask) if b} for mask in itertools.product((0, 1), repeat=3)]
        probes = [dict(zip(worlds, bits)) for bits in itertools.product((0, 1), repeat=3)]
        count = 0
        for sets in itertools.product(subsets, repeat=3):
            f = dict(zip(worlds, sets)); bad = conflicts(f)
            for chosen in [()] + [(p,) for p in probes] + list(itertools.combinations(probes, 2)):
                hit = all(any(separates(c, p) for p in chosen) for c in bad)
                self.assertEqual(hit, decoder_exists(f, chosen))
                count += 1
        self.assertEqual(count, 18944)

    def test_joint_constraints_inside_world(self):
        # Each obligation has a witness; there is no shared witness for both.
        left, right = {0}, {1}
        self.assertTrue(left and right)
        self.assertFalse(left & right)
        f = {'world': left & right}
        self.assertEqual(conflicts(f), [frozenset(('world',))])
        self.assertFalse(decoder_exists(f, [{'world': 1}]))

    def test_adaptive_effort_uses_sufficient_not_complete_information(self):
        m = model(self.f, {'split': self.split, 'nuisance': self.constant})
        r = ace.solve(m)
        self.assertEqual(r['guaranteed_rank'], 2)
        self.assertEqual(r['worst_additional_effort'], 1)
        self.assertEqual(r['policy']['action'], 'split')
        self.assertEqual(r['policy']['on_observation']['0']['action'], 'b')
        self.assertIn(r['policy']['on_observation']['1']['action'], {'a', 'c'})
        # The useless observation exhausts the declared bound but does not resolve anything.
        t = dict(schema_version=1, model_id=m['model_id'], model_sha256=ace.model_digest(m),
                 steps=[dict(operation='nuisance', observation='0')])
        self.assertEqual(ace.solve(m, t)['guaranteed_rank'], 0)

    def test_blocked_operation_does_not_block_independent_route(self):
        m = model(self.f, {'recover-source': self.split, 'split': self.split}, blocked=('v', 'recover-source'))
        r = ace.solve(m)
        self.assertEqual(r['policy']['action'], 'split')
        self.assertEqual(r['guaranteed_rank'], 2)
        t = dict(schema_version=1, model_id=m['model_id'], model_sha256=ace.model_digest(m),
                 steps=[dict(operation='recover-source', observation='0')])
        with self.assertRaises(ace.OutsideModel):
            ace.solve(m, t)

    def test_correct_stop_with_retained_unknown(self):
        f = {w: a | {'common'} for w, a in self.f.items()}
        m = model(f, {'split': self.split})
        r = ace.solve(m)
        self.assertEqual((r['policy']['action'], r['worst_additional_effort']), ('common', 0))
        self.assertEqual(len(r['compatible_states']), 3)
        # The same unknown still matters to another decision with no common route.
        self.assertFalse(decoder_exists(self.f, []))
        self.assertTrue(decoder_exists(self.f, [self.split]))

    def test_revision_reentry_not_replay_under_old_model(self):
        m = model(self.f, {'split': self.split})
        t = dict(schema_version=1, model_id=m['model_id'], model_sha256=ace.model_digest(m),
                 steps=[dict(operation='split', observation='0')])
        self.assertEqual(ace.solve(m, t)['policy']['action'], 'b')
        changed = {w: set(a) for w, a in self.f.items()}
        changed['v'] = {'c'}
        m2 = model(changed, {'split': self.split})
        with self.assertRaises(ace.OutsideModel):
            ace.solve(m2, t)
        self.assertFalse(decoder_exists(changed, [self.split]))
        self.assertEqual(ace.solve(m2)['guaranteed_rank'], 0)
        self.assertEqual(self.f['w'], changed['w'])

    def test_byte_verified_checkpoint_not_acceptance_evidence(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'report.md').write_text('Provisional result; mandatory observed approval missing.\n')
            monitor.seal(root, ['report.md'])
            self.assertEqual(monitor.verify(root)['status'], 'BYTE_MATCH')
            self.assertEqual(monitor.measure(root / 'report.md', 'excerpt')['remaining_chat_capacity'], 'UNKNOWN')
            # A correct handoff does not create the required permission or observed action.
            f = {'approval-missing': set()}
            self.assertFalse(decoder_exists(f, []))

    def test_restored_reference_is_reachable(self):
        root = ROOT / 'skills/obligation-graph-router'
        entry = (root / 'SKILL.md').read_text()
        ref = root / 'references/joint-obligations-w4h.md'
        self.assertIn('references/joint-obligations-w4h.md', entry)
        self.assertTrue(ref.is_file())
        self.assertIn('Minimal incompatible world sets', ref.read_text())


if __name__ == '__main__':
    unittest.main()
