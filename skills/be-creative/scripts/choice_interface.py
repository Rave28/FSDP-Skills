"""Optional exact finite choice-interface construction; pure advisory logic.

Only declared worlds, acceptable actions, and possible observation labels are
used. No sensing, permissions, physical feasibility, or world completeness is
inferred. A perfect-informed encoder is a conditional construction, not a
claim that a real observer knows the world.
"""
from itertools import combinations

MAX_WORLDS = 128
MAX_ACTIONS = 16
MAX_LABELS = 256


def _sets(mapping, *, allow_empty, limit):
    if not isinstance(mapping, dict) or not 1 <= len(mapping) <= MAX_WORLDS:
        raise ValueError("expected nonempty bounded world mapping")
    result = {}
    for world, values in mapping.items():
        if not isinstance(world, str) or not world.strip():
            raise ValueError("world names must be nonblank strings")
        if (not isinstance(values, (list, tuple)) or len(values) > limit
                or (not allow_empty and not values)
                or any(not isinstance(x, str) or not x.strip() for x in values)):
            raise ValueError("expected bounded string-label sequence")
        if len(set(values)) != len(values):
            raise ValueError("duplicate label in world")
        result[world] = set(values)
    if len(set().union(*result.values())) > limit:
        raise ValueError("declared alphabet exceeds search bound")
    return result


def _common(sets, worlds):
    return set.intersection(*(sets[w] for w in worlds))


def _conflict(sets, worlds):
    """Deletion-minimal, not necessarily minimum-cardinality empty intersection."""
    core = list(worlds)
    for world in worlds:
        rest = [w for w in core if w != world]
        if rest and not _common(sets, rest):
            core = rest
    return core


def analyze(acceptable, signals=None):
    """Return a conditional informed-encoder witness and actual signal policy.

    `acceptable[world]` lists actions already justified as acceptable in that
    world; `signals[world]`, if supplied, lists every possible received label.
    A policy must choose one acceptable action for every world compatible with
    each received label. Empty acceptable lists represent a missing mechanism.
    """
    a = _sets(acceptable, allow_empty=True, limit=MAX_ACTIONS)
    worlds = sorted(a)
    actions = sorted(set().union(*a.values()))
    missing = [w for w in worlds if not a[w]]
    menu = encoder = None
    if not missing:
        for size in range(1, len(actions) + 1):
            for candidate in combinations(actions, size):
                if all(a[w].intersection(candidate) for w in worlds):
                    menu = list(candidate)
                    encoder = {w: next(x for x in menu if x in a[w]) for w in worlds}
                    break
            if menu is not None:
                break
    cells, policy, feasible = {}, None, None
    if signals is not None:
        s = _sets(signals, allow_empty=False, limit=MAX_LABELS)
        if set(s) != set(a):
            raise ValueError("signal world coverage differs from action model")
        for label in sorted(set().union(*s.values())):
            possible = [w for w in worlds if label in s[w]]
            common = sorted(_common(a, possible))
            cells[label] = {"worlds": possible, "common_actions": common,
                            "conflict": [] if common else _conflict(a, possible)}
        feasible = all(c["common_actions"] for c in cells.values())
        if feasible:
            policy = {label: c["common_actions"][0] for label, c in cells.items()}
    return {"common_actions": sorted(_common(a, worlds)),
            "uncovered_worlds": missing,
            "minimum_menu_size": None if menu is None else len(menu),
            "informed_menu": menu, "informed_encoder": encoder,
            "observations": cells, "observation_policy_feasible": feasible,
            "observation_policy": policy,
            "scope": "Declared finite action model; informed encoder conditional on world knowledge; actual observations require complete stated outcome sets; no implementation or authorization claim."}
