#!/usr/bin/env python3
"""Conditional ordered checkpoint arithmetic. No actual checkpoint or host telemetry."""
import argparse
import json
import math


def durations_checked(values):
    xs = list(values)
    if not xs or any(type(x) is not int or x < 0 for x in xs):
        raise ValueError('durations must be a nonempty sequence of nonnegative integers')
    return xs


def bounded_plan(values, bound):
    """Minimum number of nonempty contiguous batches for this exposure bound."""
    xs = durations_checked(values)
    if type(bound) is not int or bound < 0:
        raise ValueError('bound must be a nonnegative integer')
    if max(xs) > bound:
        raise ValueError('single step exceeds bound: split the step or relax the target')
    cuts, subtotal = [], 0
    for i, x in enumerate(xs):
        if subtotal + x > bound:
            cuts.append(i)
            subtotal = 0
        subtotal += x
    return cuts + [len(xs)]


def fixed_count_plan(values, saves):
    """Minimize maximum batch sum at exactly this many saves (final save included)."""
    xs = durations_checked(values)
    if type(saves) is not int or not 1 <= saves <= len(xs):
        raise ValueError('saves must be an integer between 1 and the step count')
    low, high = max(xs), sum(xs)
    while low < high:
        mid = (low + high) // 2
        if len(bounded_plan(xs, mid)) <= saves:
            high = mid
        else:
            low = mid + 1
    cuts = set(bounded_plan(xs, low))
    # Refinement cannot increase exposure for nonnegative durations.
    for i in range(1, len(xs)):
        if len(cuts) == saves:
            break
        cuts.add(i)
    return sorted(cuts)


def exposure(values, cuts):
    """Exposure just before saves; uniform completion-boundary mean, not time mean."""
    xs = durations_checked(values)
    cuts = list(cuts)
    if (not cuts or any(type(c) is not int or c < 1 or c > len(xs) for c in cuts)
            or cuts != sorted(set(cuts)) or cuts[-1] != len(xs)):
        raise ValueError('cuts must be increasing valid boundaries including final step')
    exposed, step_count, totals, counts = 0, 0, [], []
    cutset = set(cuts)
    for i, x in enumerate(xs, 1):
        exposed += x
        step_count += 1
        totals.append(exposed)
        counts.append(step_count)
        if i in cutset:
            exposed = step_count = 0
    return {'cuts_after_steps': cuts, 'save_count_including_final': len(cuts),
            'total_work': sum(xs), 'max_work_exposed': max(totals),
            'max_completed_steps_exposed': max(counts),
            'mean_at_uniform_completion_boundaries': sum(totals)/len(xs),
            'pre_save_exposure': totals}


def conditional_risk(steps, hazard, target):
    """Constant conditional hazard scenario; not an estimated real failure rate."""
    if type(steps) is not int or steps < 1:
        raise ValueError('steps must be a positive integer')
    if not math.isfinite(hazard) or not 0 <= hazard <= 1:
        raise ValueError('hazard must be between 0 and 1')
    if not math.isfinite(target) or not 0 < target <= 1:
        raise ValueError('target must be greater than 0 and at most 1')
    success = 0.0 if hazard == 1 else math.exp(steps * math.log1p(-hazard))
    pmax = -math.expm1(math.log(target)/steps)
    return {'steps': steps, 'assumed_conditional_hazard': hazard,
            'target_survival': target, 'conditional_survival': success,
            'max_constant_hazard_for_target': pmax,
            'scope': 'hypothetical constant conditional hazard; no platform estimate'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    plan = commands.add_parser('plan')
    plan.add_argument('--durations', required=True, help='comma-separated nonnegative integers')
    plan.add_argument('--unit', default='work units')
    group = plan.add_mutually_exclusive_group(required=True)
    group.add_argument('--bound', type=int)
    group.add_argument('--saves', type=int)
    risk = commands.add_parser('risk')
    risk.add_argument('--steps', required=True, type=int)
    risk.add_argument('--hazard', required=True, type=float)
    risk.add_argument('--target', required=True, type=float)
    a = parser.parse_args()
    try:
        if a.command == 'plan':
            xs = durations_checked(int(v) for v in a.durations.split(','))
            cuts = bounded_plan(xs, a.bound) if a.bound is not None else fixed_count_plan(xs, a.saves)
            out = exposure(xs, cuts)
            out.update(unit=a.unit, scope='supplied ordered nonnegative work durations; successful saves at boundaries; no save overhead, concurrency or actual telemetry',
                       objective='minimum saves under bound' if a.bound is not None else 'minimum maximum exposure at fixed save count; mean not optimized')
        else:
            out = conditional_risk(a.steps, a.hazard, a.target)
    except (ValueError, TypeError, OverflowError) as exc:
        parser.error(str(exc))
    print(json.dumps(out, indent=2, allow_nan=False))


if __name__ == '__main__':
    main()
