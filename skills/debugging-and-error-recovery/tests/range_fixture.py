"""Synthetic, deliberately small API; no external effects or dependencies."""

class RangeService:
    def __init__(self, *, faulty=False):
        self.state = {'lower': 0, 'upper': 10, 'label': 'draft'}
        self.faulty = faulty

    def call(self, operation, payload=None):
        if operation == 'read':
            return 200, dict(self.state)
        if operation != 'patch' or not isinstance(payload, dict):
            return 400, {'error': 'BAD_REQUEST'}
        if any(k not in self.state for k in payload):
            return 400, {'error': 'UNKNOWN_FIELD'}
        if any(type(v) is not (str if k == 'label' else int) for k, v in payload.items()):
            return 422, {'error': 'INVALID_TYPE'}
        # Deliberately faulty version mutates before enforcing the joint invariant.
        candidate = self.state if self.faulty else dict(self.state)
        candidate.update(payload)
        if candidate['lower'] > candidate['upper']:
            return 422, {'error': 'INVALID_RANGE'}
        self.state = candidate
        return 200, dict(self.state)


def replay(events, *, faulty=False):
    service = RangeService(faulty=faulty)
    return [service.call(op, payload) for op, payload in events]
