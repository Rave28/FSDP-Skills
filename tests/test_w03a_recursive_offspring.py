"""Exact synthetic scientific offspring of W03A.4, not a model trial.

The prior fixture and actual admitted helpers supply the same four worlds.
Only the declared control/receiver interface changes.
"""
from fractions import Fraction as Q
from itertools import product
import unittest

import test_w03a_consumer_composition as parent

WORLDS = parent.WORLDS
ACTIONS = {w: ['P' if w[0] == w[1] else 'Q'] for w in WORLDS}
OPS = ('H', 'K')


def run_policy(policy):
    """Observe exact scalar after each map; emit last scalar only on stop."""
    outputs = {}
    for w, start in WORLDS.items():
        state, history = start, ()
        for _ in range(4):
            op = policy(history)
            if op is None:
                outputs[w] = state[0]
                break
            state = parent.mv(parent.MAPS[op], state)
            history += ((op, state[0]),)
        else:
            raise AssertionError('fixture policy did not stop within three steps')
    return outputs


def decode(outputs):
    return parent.choice.analyze(ACTIONS, {w: [str(y)] for w, y in outputs.items()})


def adaptive(history):
    if not history:
        return 'H'
    if len(history) == 1:
        return 'K'
    if len(history) == 2:
        r, t = history[0][1], history[1][1]
        i = int(t == parent.HIGH)
        return 'H' if i == r else 'K'
    return None


def perfect_outputs(lo=parent.LOW, hi=parent.HIGH):
    """Upper bound: even a fully informed sender must choose H or K output."""
    possible = {w: (Q(int(w[1])), lo if w[0] == '0' else hi) for w in WORLDS}
    for chosen in product(*(possible[w] for w in WORLDS)):
        yield dict(zip(WORLDS, chosen))


def gap(outputs):
    return min(abs(outputs[w]-outputs[v]) for w in WORLDS for v in WORLDS
               if ACTIONS[w] != ACTIONS[v])


def final_error_cells(outputs, e):
    """Exact finite representatives of closed scalar interval arrangement."""
    bounds = sorted({y+d for y in outputs.values() for d in (-e, e)})
    samples = sorted(set(bounds) | {(a+b)/2 for a, b in zip(bounds, bounds[1:])})
    return {w: [str(s) for s in samples if abs(s-y) <= e] for w, y in outputs.items()}


class RecursiveOffspring(unittest.TestCase):
    def test_preserve_exact_parent_worlds(self):
        self.assertEqual((parent.LOW, parent.HIGH), (Q(2,9), Q(5,18)))
        self.assertEqual(len(WORLDS), 4)
        self.assertFalse(parent.decide((), 'joint', False)['observation_policy_feasible'])
        for op in OPS:
            self.assertFalse(parent.decide((op,), 'joint', False)['observation_policy_feasible'])

    def test_original_last_map_obstruction(self):
        for length in range(1,6):
            for word in product(OPS, repeat=length):
                self.assertEqual(parent.signals(word, False), parent.signals(word[-1:], False))
                self.assertFalse(parent.decide(word, 'joint', False)['observation_policy_feasible'])

    def test_adaptive_three_step_witness(self):
        out = run_policy(adaptive)
        self.assertEqual(out, {'00':Q(0),'01':parent.LOW,'10':parent.HIGH,'11':Q(1)})
        self.assertTrue(decode(out)['observation_policy_feasible'])
        self.assertEqual({decode(out)['observation_policy'][str(y)] for w,y in out.items() if ACTIONS[w]==['P']}, {'P'})

    def test_all_deterministic_policies_stopping_by_two_fail(self):
        candidates = [lambda h: None]
        for first in OPS:
            readings = sorted({parent.mv(parent.MAPS[first], s)[0] for s in WORLDS.values()})
            for choices in product((None,)+OPS, repeat=len(readings)):
                table = dict(zip(readings, choices))
                def policy(h, f=first, tab=table):
                    return f if not h else tab[h[-1][1]] if len(h)==1 else None
                candidates.append(policy)
        self.assertEqual(len(candidates),19)
        for p in candidates:
            self.assertFalse(decode(run_policy(p))['observation_policy_feasible'])

    def test_exactly_two_informed_collision_free_encoders(self):
        good = [o for o in perfect_outputs() if decode(o)['observation_policy_feasible']]
        self.assertEqual(len(good),2)
        self.assertIn(run_policy(adaptive),good)
        self.assertTrue(all(gap(o)==Q(2,9) for o in good))

    def test_general_margin_over_rational_endpoint_grid(self):
        vals = [Q(i,8) for i in range(1,8)]
        for lo in vals:
            for hi in vals:
                if lo>=hi:
                    continue
                codes = list(perfect_outputs(lo,hi))
                self.assertEqual(len(codes),16)
                self.assertEqual(sum(gap(o)>0 for o in codes),2)
                self.assertEqual(max(map(gap,codes)),min(lo,1-hi))

    def test_robust_final_readout_strict_bound(self):
        out=run_policy(adaptive)
        for e,expected in ((Q(0),True),(Q(1,10),True),(Q(1,9),False),(Q(1,8),False)):
            actual=parent.choice.analyze(ACTIONS,final_error_cells(out,e))
            self.assertEqual(actual['observation_policy_feasible'],expected)
        self.assertIn('1/9',parent.choice.analyze(ACTIONS,final_error_cells(out,Q(1,9)))['observations'])

    def test_no_encoder_exceeds_sharp_error_threshold(self):
        for o in perfect_outputs():
            self.assertFalse(parent.choice.analyze(ACTIONS,final_error_cells(o,Q(1,9)))['observation_policy_feasible'])

    def test_quantizer_removes_even_perfect_information_encoding(self):
        quant={Q(0):Q(0),parent.LOW:Q(0),parent.HIGH:Q(1),Q(1):Q(1)}
        for o in perfect_outputs():
            q={w:quant[y] for w,y in o.items()}
            self.assertEqual((q['00'],q['11']),(0,1))
            self.assertFalse(decode(q)['observation_policy_feasible'])

    def test_controller_memory_is_material(self):
        # If both exact values are not retained, the third choice is a function
        # only of the last K reading. All deterministic such choices fail.
        for ops in product(OPS,repeat=2):
            table=dict(zip((parent.LOW,parent.HIGH),ops))
            def forgetful(h):
                return 'H' if not h else 'K' if len(h)==1 else table[h[-1][1]] if len(h)==2 else None
            self.assertFalse(decode(run_policy(forgetful))['observation_policy_feasible'])

    def test_direct_or_original_history_still_suffices_where_applicable(self):
        self.assertTrue(parent.decide(('K',), 'moment')['observation_policy_feasible'])
        self.assertTrue(parent.decide(('H','K'), 'joint', True)['observation_policy_feasible'])
        self.assertFalse(parent.decide(('H','K'), 'joint', False)['observation_policy_feasible'])


if __name__=='__main__':
    unittest.main()
