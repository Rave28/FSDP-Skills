import itertools
import unittest

from test_composition_frontier import digest, evaluate, need, obs, offer, plan


class CommonInputTests(unittest.TestCase):
    def test_slotwise_against_direct_oracle(self):
        # Each branch supplies both slots through separate admissible providers.
        # 'branch' is an intentional design option between providers, not an input
        # of the byte-only consumer. The two slots may have correlated choices.
        for values in itertools.product('01', repeat=4):
            for enabled in [(True, True), (True, False), (False, True), (False, False)]:
                rows = []
                states = {}
                for branch, active, pair in zip('ab', enabled, [values[:2], values[2:]]):
                    for slot, value in zip('xy', pair):
                        o = offer(branch + slot, [slot], mode='REUSE', shared={'branch': branch})
                        o['payload_sha256'] = digest(value)
                        rows.append(o)
                        if not active:
                            states[o['id']] = 'REVIEW'
                p = plan([need(k) for k in ('x', 'y', 'answer', 'note')],
                         rows + [offer('run', ['answer'], requires=['x', 'y']), offer('note', ['note'])],
                         targets=['answer', 'note'])
                report = evaluate(p, obs(p, states=states), digest(p), bind_run_inputs=True)
                answer = report['common_run_inputs']
                self.assertTrue(answer['note']['same_slot_providers_and_payloads'])
                live = [pair for pair, active in zip([values[:2], values[2:]], enabled) if active]
                if not live:
                    self.assertNotIn('run', answer)
                    continue
                self.assertEqual(answer['run']['same_slot_payloads'], len(set(live)) == 1)
                self.assertEqual(answer['run']['same_slot_providers_and_payloads'], len(live) == 1)

    def test_prospective_and_pending_inputs(self):
        from test_composition_frontier import S
        for mode in ('REUSE', 'DIRECT'):
            p = plan([need('x', reads=[S]), need('answer')], [
                offer('producer', ['x'], mode=mode),
                offer('run', ['answer'], requires=['x'])], targets=['answer'])
            for cap in ('AVAILABLE', 'READ'):
                answer = evaluate(p, obs(p, {S: cap}), digest(p), bind_run_inputs=True)
                self.assertEqual('run' in answer['common_run_inputs'], mode == 'REUSE' and cap == 'READ')
