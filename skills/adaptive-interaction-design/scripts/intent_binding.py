"""Optional receiver guard for independent current goal selection.

The caller supplies current goals from an admitted current intent, not from the
submitted preview. This local helper never authenticates UI state, grants
permission, performs effects or stores anything.
"""
from cognitive_workspace import receive


def receive_for_intent(expected, submitted, current, active_goals):
    def valid_goals(v):
        return (isinstance(v, (list, tuple)) and bool(v) and
                all(isinstance(g, str) and bool(g.strip()) for g in v) and
                len(set(v)) == len(v))

    def hold(status):
        return {'valid': False, 'status': status, 'external_effects': 'NONE'}

    if not valid_goals(active_goals):
        return hold('CURRENT_INTENT_UNAVAILABLE_OR_INVALID')
    if not isinstance(expected, dict) or not valid_goals(expected.get('goals')):
        return hold('INVALID_EXPECTED_INTENT')
    if set(expected['goals']) != set(active_goals):
        return hold('CURRENT_GOALS_CHANGED')
    try:
        result = receive(expected, submitted, current)
    except (ValueError, TypeError, KeyError, AttributeError):
        return hold('INVALID_RECEIVER_INPUT')
    return {**result, 'intent_match': True}
