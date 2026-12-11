"""Additive current-cap guard for a Cognitive Studio PLAN_ONLY request.

The caller must independently admit the current goal set, current workspace and
remaining scalar cap in the exact resource unit of the reviewed plan. The cap
is an upper bound, not an exact selection field. Preserve the original preview;
never convert a locally valid request into authorization or an external effect.
"""
from intent_binding import receive_for_intent


def receive_for_constraints(expected, submitted, current, active_goals, active_budget):
    if type(active_budget) is not int or active_budget < 0:
        return {'valid': False, 'status': 'CURRENT_BUDGET_UNAVAILABLE_OR_INVALID',
                'external_effects': 'NONE'}
    result = receive_for_intent(expected, submitted, current, active_goals)
    if not result['valid']:
        return result
    # The unchanged receiver has freshly recomputed and matched the complete
    # plan, including its cost. Only now may we compare it to the new cap.
    cost = expected['cost']
    if type(cost) is not int or cost < 0:
        return {'valid': False, 'status': 'INVALID_REVIEWED_COST',
                'external_effects': 'NONE'}
    if cost > active_budget:
        return {**result, 'valid': False, 'status': 'CURRENT_BUDGET_INSUFFICIENT',
                'current_budget': active_budget, 'required_cost': cost,
                'shortfall': cost - active_budget, 'external_effects': 'NONE'}
    return {**result, 'current_budget': active_budget, 'required_cost': cost,
            'remaining_headroom': active_budget - cost, 'current_cap_satisfied': True,
            'admission': 'PLAN_ONLY', 'external_effects': 'NONE'}
