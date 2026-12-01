"""Bounded reduction of a reproducible, signature-specific local failure trace.

The caller owns reset/isolation, the probe, admissibility and exact signature.
No code execution from input data, remote operations or implicit retries.
"""
from dataclasses import dataclass
from itertools import combinations
from typing import Callable, Optional, Sequence, Tuple, TypeVar

T = TypeVar('T')


@dataclass(frozen=True)
class Observation:
    kind: str
    signature: Optional[str] = None

    def __post_init__(self):
        if self.kind not in ('PASS', 'FAIL', 'INADMISSIBLE', 'UNKNOWN'):
            raise ValueError('invalid observation kind')
        if self.kind == 'FAIL':
            if not isinstance(self.signature, str) or not self.signature.strip():
                raise ValueError('FAIL requires a nonempty exact signature')
        elif self.signature is not None:
            raise ValueError('only FAIL carries a signature')


@dataclass(frozen=True)
class Reduction:
    status: str
    indices: Optional[Tuple[int, ...]]
    trials: int
    unresolved_shorter: int


def reduce_trace(events: Sequence[T], probe: Callable[[Tuple[T, ...]], Observation],
                 signature: str, *, budget: int = 4096) -> Reduction:
    """Find a shortest target-failing order-preserving subsequence when certified.

    The trace has at most 16 events. Budget includes the original probe. An
    UNKNOWN shorter candidate prevents a shortest claim; exhausting budget
    retains the original witnessed trace. INADMISSIBLE is a positive assertion
    about the declared preconditions, not a synonym for failed setup.
    """
    events = tuple(events)
    if len(events) > 16 or type(budget) is not int or budget < 1:
        raise ValueError('expected at most 16 events and a positive integer budget')
    if not isinstance(signature, str) or not signature.strip():
        raise ValueError('empty target signature')
    original = tuple(range(len(events)))
    trials = 0

    def observe(indices):
        nonlocal trials
        trials += 1
        try:
            result = probe(tuple(events[i] for i in indices))
        except Exception:
            return Observation('UNKNOWN')
        if not isinstance(result, Observation):
            raise TypeError('probe must return Observation')
        return result

    target = Observation('FAIL', signature)
    if observe(original) != target:
        return Reduction('BASELINE_NOT_REPRODUCED', None, trials, 0)
    unknown = 0
    for length in range(len(events)):
        unknown_this_length = 0
        for indices in combinations(original, length):
            if trials == budget:
                return Reduction('WITNESS_ONLY', original, trials, unknown + unknown_this_length)
            result = observe(indices)
            if result == target:
                # Unknown same-length candidates cannot yield a shorter witness.
                return Reduction('WITNESS_ONLY' if unknown else 'SHORTEST_IN_SUBSEQUENCES',
                                 indices, trials, unknown)
            unknown_this_length += result.kind == 'UNKNOWN'
        unknown += unknown_this_length
    return Reduction('WITNESS_ONLY' if unknown else 'SHORTEST_IN_SUBSEQUENCES',
                     original, trials, unknown)
