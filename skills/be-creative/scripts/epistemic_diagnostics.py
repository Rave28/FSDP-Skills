#!/usr/bin/env python3
"""Finite, known-likelihood information diagnostic; no agent or learning claims.

Run: python scripts/epistemic_diagnostics.py --out result.json
The demonstration uses synthetic sensors with exactly specified likelihoods.
It does not estimate probabilities from language-model confidence.
"""
import argparse
import json
import math
from pathlib import Path
from typing import Sequence


def _distribution(values: Sequence[float]) -> list[float]:
    try:
        values = list(values)
    except TypeError as exc:
        raise ValueError('Expected a finite probability sequence') from exc
    if not values:
        raise ValueError('Empty probability distribution')
    if any(isinstance(x, bool) or not isinstance(x, (int, float))
           or not math.isfinite(x) or not 0 <= x <= 1 for x in values):
        raise ValueError('Probabilities must be finite real numbers in [0, 1]')
    if not math.isclose(math.fsum(values), 1.0, rel_tol=0.0, abs_tol=1e-12):
        raise ValueError('Probabilities must sum to one; no implicit normalization')
    return [float(x) for x in values]


def entropy_bits(probabilities: Sequence[float]) -> float:
    """Shannon entropy in bits of a normalized finite distribution."""
    probabilities = _distribution(probabilities)
    return -math.fsum(p * math.log2(p) for p in probabilities if p > 0)


def information_metrics(prior: Sequence[float],
                        likelihoods: Sequence[Sequence[float]]) -> dict[str, float]:
    """Compute I(H;Y) and expected posterior entropy for known P(Y|H).

    Rows index hypotheses; columns index observation outcomes. Input numbers
    are assumptions supplied by the caller, not verified scientific evidence.
    """
    prior = _distribution(prior)
    try:
        likelihoods = [_distribution(row) for row in likelihoods]
    except TypeError as exc:
        raise ValueError('Likelihoods must be a finite rectangular matrix') from exc
    if len(likelihoods) != len(prior):
        raise ValueError('One likelihood row is required per hypothesis')
    widths = {len(row) for row in likelihoods}
    if len(widths) != 1:
        raise ValueError('Likelihood matrix must be rectangular')
    width = next(iter(widths))
    marginal = [math.fsum(prior[h] * likelihoods[h][y]
                         for h in range(len(prior))) for y in range(width)]
    observed_entropy = entropy_bits(marginal)
    conditional_entropy = math.fsum(p * entropy_bits(row)
                                   for p, row in zip(prior, likelihoods))
    gain = observed_entropy - conditional_entropy
    prior_entropy = entropy_bits(prior)
    if gain < -1e-10 or gain > prior_entropy + 1e-10:
        raise ArithmeticError('Information bounds violated numerically')
    gain = min(prior_entropy, max(0.0, gain))
    return {
        'prior_entropy_bits': prior_entropy,
        'expected_surprisal_bits': observed_entropy,
        'conditional_observation_entropy_bits': conditional_entropy,
        'information_gain_bits': gain,
        'expected_posterior_entropy_bits': prior_entropy - gain,
    }


def demo() -> dict:
    prior = [0.25] * 4
    sensors = {
        'irreducible_noise': [[1 / 256] * 256 for _ in prior],
        'balanced_test': [[1, 0], [1, 0], [0, 1], [0, 1]],
    }
    metrics = {name: information_metrics(prior, matrix)
               for name, matrix in sensors.items()}
    return {
        'evidence_type': 'SYNTHETIC_FINITE_MODEL_EXACT_ENUMERATION',
        'assumptions': 'Four equally likely hypotheses; known likelihoods; equal unit costs.',
        'sensors': metrics,
        'raw_surprise_choice': max(metrics, key=lambda n: metrics[n]['expected_surprisal_bits']),
        'information_gain_choice': max(metrics, key=lambda n: metrics[n]['information_gain_bits']),
        'skill_performance_established': False,
        'boundary': 'Known information-theory identity; not a new theorem or an LLM trial.',
    }


def stepping_stone_demo() -> dict:
    """Compare two fully specified synthetic plans at equal two-action cost.

    The existing test reveals only a fixed half-partition of four hypotheses.
    Repeating it or building an instrument after it cannot reveal more before
    the budget ends. Building first enables a perfect one-action diagnostic.
    This is a constructed counterexample to a myopic rule, not a benchmark.
    """
    prior = [0.25] * 4
    partition = [[1, 0], [1, 0], [0, 1], [0, 1]]
    reveal = [[int(i == j) for j in range(4)] for i in range(4)]
    immediate = {
        'existing_test': information_metrics(prior, partition)['information_gain_bits'],
        'build_instrument': information_metrics(prior, [[1]] * 4)['information_gain_bits'],
    }
    plans = {
        'repeat_existing_test': {
            'cost_units': 2,
            'information_bits': information_metrics(prior, partition)['information_gain_bits'],
        },
        'build_then_new_test': {
            'cost_units': 2,
            'information_bits': information_metrics(prior, reveal)['information_gain_bits'],
        },
    }
    return {
        'evidence_type': 'SYNTHETIC_FINITE_MODEL_EXACT_ENUMERATION',
        'budget_units': 2,
        'initial_information_bits': immediate,
        'greedy_first_action': max(immediate, key=immediate.get),
        'plans': plans,
        'skill_performance_established': False,
        'boundary': 'Toy likelihoods and capabilities are assumptions, not observed engineering outcomes.',
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', help='Create a new JSON report; refuse overwrites')
    args = parser.parse_args()
    report = demo()
    report['capability_enabling_example'] = stepping_stone_demo()
    text = json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + '\n'
    if args.out:
        path = Path(args.out)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open('x', encoding='utf-8') as stream:
            stream.write(text)
    print(text, end='')


if __name__ == '__main__':
    main()
