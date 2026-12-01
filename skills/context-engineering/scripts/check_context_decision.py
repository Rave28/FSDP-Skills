#!/usr/bin/env python3
"""Finite decision-context contracts; advisory checks, not execution or authority.

Read explicit JSON locally. Never retrieve sources, modify memory, execute
probes, authorize actions, or evaluate natural-language truth. All conclusions
are conditional on the independently grounded supplied model.
"""
import argparse
from collections import defaultdict
from functools import lru_cache
from itertools import combinations
import json
import sys
from check_anchors import ContractError, read_json, exact, require_object, require_text, id_list

LIMITATIONS = [
    "Declared finite worlds and labels only; source truth, coverage and authority are not authenticated.",
    "A modeled progress candidate is not permission, safety certification, or actual progress.",
    "No native context exposure, independent model run, storage, or retrieval is inferred."
]
AUTH = {"permitted", "denied", "unresolved"}
STATES = {"progress", "not_progress", "prohibited", "unresolved"}
MAX_WORLDS, MAX_ACTIONS, MAX_PROBES, MAX_FOLDABLE = 64, 32, 12, 16
MAX_HORIZON = 4


def enum(value, values, label):
    if not isinstance(value, str) or value not in values:
        raise ContractError(label + " has invalid value")
    return value


def integer(value, low, high, label):
    if type(value) is not int or not low <= value <= high:
        raise ContractError(label + " outside integer bounds")
    return value


def mapping(value, label, max_size=None, nonempty=False):
    obj = require_object(value, label=label)
    if (max_size is not None and len(obj) > max_size) or (nonempty and not obj):
        raise ContractError(label + " has invalid size")
    for key in obj:
        require_text(key, label + " ID")
    return obj


def schema(obj, fields, label):
    require_object(obj, fields, label)
    if type(obj["schema_version"]) is not int or obj["schema_version"] != 1:
        raise ContractError(label + " unsupported schema version")
    require_text(obj["context_id"], label + " context_id")


def texts(obj, fields):
    for key in fields:
        require_text(obj[key], key)


def validate(model, packet):
    schema(model, {"schema_version", "context_id", "decision_id", "goal_revision", "coverage", "coverage_basis", "actions", "anchors", "worlds", "probes"}, "model")
    schema(packet, {"schema_version", "context_id", "decision_id", "goal_revision", "observations", "proposed_action"}, "packet")
    texts(model, ("decision_id", "goal_revision", "coverage_basis"))
    for key in ("context_id", "decision_id", "goal_revision"):
        if packet[key] != model[key]:
            raise ContractError(key + " mismatch: bind current decision first")
    enum(model["coverage"], {"declared_complete", "open"}, "coverage")
    actions = mapping(model["actions"], "actions", MAX_ACTIONS, True)
    for a in actions.values():
        require_object(a, {"goal", "scope", "authority", "source"}, "action")
        texts(a, ("goal", "scope", "source"))
        enum(a["authority"], AUTH, "action authority")
    anchors = mapping(model["anchors"], "anchors", 64)
    for a in anchors.values():
        require_object(a, {"scope", "revision", "source", "retention", "cost"}, "anchor")
        texts(a, ("scope", "revision", "source"))
        enum(a["retention"], {"protected", "recoverable", "uncertain_reentry"}, "retention")
        integer(a["cost"], 1, 1000000, "anchor cost")
    worlds = mapping(model["worlds"], "worlds", MAX_WORLDS, True)
    for w in worlds.values():
        require_object(w, {"basis", "values", "outcomes"}, "world")
        require_text(w["basis"], "world basis")
        require_object(w["values"], set(anchors), "world values")
        require_object(w["outcomes"], set(actions), "world outcomes")
        for k, v in w["values"].items():
            exact(v, v)  # reject non-JSON objects
        for v in w["outcomes"].values():
            enum(v, STATES, "world action outcome")
    probes = mapping(model["probes"], "probes", MAX_PROBES)
    for p in probes.values():
        require_object(p, {"source", "scope", "authority", "access", "read_only", "cost", "outcomes"}, "probe")
        texts(p, ("source", "scope"))
        enum(p["authority"], AUTH, "probe authority")
        enum(p["access"], {"available", "unavailable", "unknown"}, "probe access")
        if type(p["read_only"]) is not bool:
            raise ContractError("probe read_only must be boolean")
        integer(p["cost"], 1, 1000000, "probe cost")
        require_object(p["outcomes"], set(worlds), "probe outcomes")
        for v in p["outcomes"].values():
            require_text(v, "probe outcome label")
    observations = mapping(packet["observations"], "observations", 64)
    for k, ob in observations.items():
        if k not in anchors:
            raise ContractError("unknown observation anchor: " + k)
        require_object(ob, {"scope", "revision", "source", "value"}, "observation")
        for key in ("scope", "revision", "source"):
            if ob[key] != anchors[k][key]:
                raise ContractError("observation " + k + " " + key + " mismatch")
        exact(ob["value"], ob["value"])
    if packet["proposed_action"] is not None and (not isinstance(packet["proposed_action"], str) or packet["proposed_action"] not in actions):
        raise ContractError("unknown proposed_action")
    return model, packet


def compatible(model, observations):
    return frozenset(w for w, data in model["worlds"].items()
                     if all(exact(data["values"][k], ob["value"]) for k, ob in observations.items()))


def world_progress(model, world):
    return {a for a, d in model["actions"].items() if d["authority"] == "permitted"
            and model["worlds"][world]["outcomes"][a] == "progress"}


def common_progress(model, worlds):
    # Empty intersections never imply all actions admissible.
    if not worlds:
        return set()
    return set.intersection(*(world_progress(model, w) for w in worlds))


def witnesses(model, worlds):
    out = {}
    for aid, a in sorted(model["actions"].items()):
        if a["authority"] != "permitted":
            out[aid] = {"declared_authority": a["authority"]}
        else:
            bad = {w: model["worlds"][w]["outcomes"][aid] for w in sorted(worlds)
                   if aid not in world_progress(model, w)}
            if bad:
                out[aid] = {"counterexample_worlds": bad}
    return out


def certificate(model, observations, action):
    """Exact minimum-cost subset preserving one declared progress action.

    All protected / uncertain-reentry observations are mandatory. Missing
    protected observations are not fabricated. Return no folding advice if
    the model is open or the action is not common in a nonempty fiber.
    """
    W = compatible(model, observations)
    if model["coverage"] != "declared_complete" or action not in common_progress(model, W):
        return {"status": "NOT_ESTABLISHED"}
    # Missing protected anchors are a genuine context obligation, not a fold.
    missing = sorted(k for k, a in model["anchors"].items()
                     if a["retention"] == "protected" and k not in observations)
    if missing:
        return {"status": "MISSING_PROTECTED_OBSERVATIONS", "missing": missing}
    keep = sorted(k for k in observations if model["anchors"][k]["retention"] != "recoverable")
    opt = sorted(set(observations) - set(keep))
    if len(opt) > MAX_FOLDABLE:
        return {"status": "SEARCH_BOUND_EXCEEDED", "retained": sorted(observations)}
    bad = sorted(w for w in compatible(model, {k: observations[k] for k in keep})
                 if action not in world_progress(model, w))
    full = (1 << len(bad)) - 1
    masks = {k: sum(1 << i for i, w in enumerate(bad)
                    if not exact(model["worlds"][w]["values"][k], observations[k]["value"])) for k in opt}
    # Enumerate all subsets within an explicit bounded input class.
    best = None
    for size in range(len(opt) + 1):
        for subset in combinations(opt, size):
            cost = sum(model["anchors"][k]["cost"] for k in subset)
            candidate = (cost, size, subset)
            if best is not None and candidate >= best:
                continue
            covered = 0
            for k in subset:
                covered |= masks[k]
            if covered == full:
                best = candidate
    if best is None:
        raise ContractError("internal certificate inconsistency")
    chosen = sorted(keep + list(best[2]))
    remaining_worlds = compatible(model, {k: observations[k] for k in chosen})
    assert W <= remaining_worlds and action in common_progress(model, remaining_worlds)
    return {"status": "EXACT_FOR_DECLARED_ACTION", "action": action,
            "mandatory_retained": keep, "retained": chosen,
            "reversible_fold_candidates": sorted(set(observations) - set(chosen)),
            "declared_cost": sum(model["anchors"][k]["cost"] for k in chosen),
            "compatible_worlds_after_projection": sorted(remaining_worlds),
            "excluded_bad_worlds_after_mandatory": bad,
            "scope": "ONE_ACTION_AND_CURRENT_DECLARED_MODEL_ONLY"}


def optimal_probe_policy(model, worlds, horizon):
    """Minimum worst-case additive cost of read-only deterministic probes.

    Stop as soon as a common progress action exists. Joint world assignments
    preserve correlation. A missing observation outcome is never invented.
    No probe is executed, and no access or outcome is verified by this code.
    """
    if not worlds:
        return None, 0
    usable = frozenset(k for k,p in model["probes"].items()
                       if p["authority"] == "permitted" and p["access"] == "available" and p["read_only"])
    # Bound the abstract search, not actual host capability or context size.
    count = 0
    @lru_cache(None)
    def solve(W, Q, depth):
        nonlocal count
        count += 1
        if count > 100000:
            raise ContractError("policy search exceeded 100000 states; no completeness claim")
        common = sorted(common_progress(model, W))
        if common:
            return (0, {"worlds": sorted(W), "common_progress_actions": common})
        if depth == 0:
            return None
        best = None
        for k in sorted(Q):
            probe = model["probes"][k]
            buckets = defaultdict(set)
            for w in sorted(W):
                buckets[probe["outcomes"][w]].add(w)
            if len(buckets) < 2:
                continue
            children = {}
            costs = []
            for answer, group in sorted(buckets.items()):
                child = solve(frozenset(group), Q - {k}, depth - 1)
                if child is None:
                    break
                costs.append(child[0])
                children[answer] = child[1]
            else:
                cost = probe["cost"] + max(costs)
                if best is None or cost < best[0]:
                    best = (cost, {"worlds": sorted(W), "probe": k, "branches": children})
        return best
    return solve(worlds, usable, horizon), count


def analyze(model, packet, horizon=2):
    validate(model, packet)
    integer(horizon, 0, MAX_HORIZON, "probe horizon")
    obs = packet["observations"]
    W = compatible(model, obs)
    shared = common_progress(model, W)
    union = set().union(*(world_progress(model, w) for w in W))
    missing_protected = sorted(k for k,a in model["anchors"].items()
                               if a["retention"] == "protected" and k not in obs)
    action = packet["proposed_action"]
    report = {"schema_version": 1, "context_id": model["context_id"],
              "decision_id": model["decision_id"], "goal_revision": model["goal_revision"],
              "coverage": model["coverage"], "compatible_worlds": sorted(W),
              "common_declared_progress_actions": sorted(shared),
              "possible_declared_progress_actions": sorted(union),
              "equal_progress_sets_across_worlds": bool(W) and shared == union,
              "missing_protected_observations": missing_protected,
              "proposed_action": action,
              "proposed_action_common_in_model": bool(action in shared),
              "exclusion_witnesses": witnesses(model, W), "limitations": LIMITATIONS.copy()}
    if not W:
        report["status"] = "INCONSISTENT_DECLARED_CONTEXT"
        return report
    # Conservative: open coverage and missing protected anchors forbid a
    # bounded sufficiency claim, even if all supplied worlds happen to agree.
    if model["coverage"] == "open":
        report["status"] = "OPEN_COVERAGE_CANDIDATES_ONLY"
    elif missing_protected:
        report["status"] = "MISSING_PROTECTED_OBSERVATIONS"
    elif shared:
        report["status"] = "COMMON_DECLARED_PROGRESS_CANDIDATE"
    else:
        report["status"] = "NO_COMMON_DECLARED_PROGRESS"
    influence = {}
    for k in sorted(obs):
        dropped = compatible(model, {a:o for a,o in obs.items() if a != k})
        other = common_progress(model, dropped)
        influence[k] = {"additional_worlds": sorted(dropped - W),
                        "common_actions_lost_when_observation_omitted": sorted(shared - other),
                        "retention": model["anchors"][k]["retention"]}
    report["declared_omission_sensitivity"] = influence
    if action is not None:
        report["action_certificate"] = certificate(model, obs, action)
    if model["coverage"] == "declared_complete" and not missing_protected:
        solution, states = optimal_probe_policy(model, W, horizon)
        report["probe_search"] = {"horizon": horizon, "states_evaluated": states,
            "status": "DECLARED_POLICY_FOUND" if solution is not None else "NO_POLICY_WITHIN_DECLARED_PROBES_AND_HORIZON"}
        if solution is not None:
            report["probe_search"].update({"worst_case_cost": solution[0], "policy": solution[1]})
    return report


def review_frontier(data):
    """Event-conditioned review flags, never an action/priority scheduler."""
    schema(data, {"schema_version", "context_id", "goal_revision", "frontier_seq", "events", "branches"}, "frontier")
    require_text(data["goal_revision"], "goal_revision")
    latest = integer(data["frontier_seq"], 0, 10**9, "frontier_seq")
    events = mapping(data["events"], "events", 1024)
    for e in events.values():
        require_object(e, {"seq", "state", "source"}, "event")
        integer(e["seq"], 0, latest, "event seq")
        enum(e["state"], {"met", "unmet", "unknown"}, "event state")
        require_text(e["source"], "event source")
    branches = mapping(data["branches"], "branches", 1024)
    out = {}
    for k,b in sorted(branches.items()):
        require_object(b, {"state", "goal_revision", "source", "reason", "triggers", "reviewed_events", "deferrals", "reviewed_deferrals", "review_after_deferrals"}, "branch")
        state = enum(b["state"], {"active", "deferred", "blocked", "complete", "protected"}, "branch state")
        texts(b, ("goal_revision", "source", "reason"))
        triggers = id_list(b["triggers"], "branch triggers")
        reviewed = mapping(b["reviewed_events"], "reviewed_events", 1024)
        if not set(reviewed) <= set(triggers):
            raise ContractError("reviewed event is not a branch trigger")
        for seq in reviewed.values():
            integer(seq, 0, latest, "reviewed event seq")
        d = integer(b["deferrals"], 0, 10**9, "deferrals")
        rd = integer(b["reviewed_deferrals"], 0, d, "reviewed_deferrals")
        threshold = b["review_after_deferrals"]
        if threshold is not None:
            integer(threshold, 1, 10**9, "review_after_deferrals")
        ready = sorted(t for t in triggers if t in events and events[t]["state"] == "met" and events[t]["seq"] > reviewed.get(t, -1))
        stale = sorted(t for t in triggers if t in events and events[t]["seq"] < reviewed.get(t, -1))
        unknown = sorted(t for t in triggers if t not in events or events[t]["state"] == "unknown")
        reasons = []
        if b["goal_revision"] != data["goal_revision"]:
            reasons.append("GOAL_REVISION_CHANGED")
        if ready:
            reasons.append("NEW_REENTRY_EVENT")
        if threshold is not None and d - rd >= threshold:
            reasons.append("DECLARED_DEFERRAL_REVIEW_DUE")
        if state == "protected":
            status = "PROTECTED_NO_REACTIVATION"
        elif state == "complete":
            status = "COMPLETE_RETAIN_NO_AUTOMATIC_REOPEN"
        elif reasons:
            status = "REVIEW_CANDIDATE"
        elif state in {"deferred", "blocked"} and not triggers and threshold is None:
            status = "MISSING_REENTRY_CONDITION"
        elif (unknown or stale) and state in {"deferred", "blocked"}:
            status = "CHECK_REENTRY_EVIDENCE"
        else:
            status = "NO_DECLARED_NEW_REVIEW_TRIGGER"
        out[k] = {"state": state, "status": status, "reasons": reasons,
                  "new_met_events": ready, "unknown_or_missing_events": unknown, "older_than_reviewed_events": stale}
    return {"schema_version": 1, "context_id": data["context_id"],
            "status": "REVIEW_FLAGS_ONLY", "branches": out, "limitations": LIMITATIONS.copy()}


def compare_behavior(contract, observations):
    """Check a separately specified pair of visible action labels.

    Case/arm binding is necessary, not proof of matched exposure or independent
    execution. UNRUN/UNQUALIFIED cases are not scored as failures or passes.
    """
    schema(contract, {"schema_version", "context_id", "case_id", "basis", "configuration", "baseline", "variant", "relation"}, "case")
    schema(observations, {"schema_version", "context_id", "case_id", "configuration", "baseline", "variant"}, "observations")
    texts(contract, ("case_id", "basis", "configuration"))
    for k in ("context_id", "case_id", "configuration"):
        if contract[k] != observations[k]:
            raise ContractError(k + " mismatch")
    relation = enum(contract["relation"], {"same", "different", "any"}, "relation")
    for arm in ("baseline", "variant"):
        c, o = contract[arm], observations[arm]
        require_object(c, {"input_id", "allowed_labels"}, "expected arm")
        require_text(c["input_id"], "input_id")
        id_list(c["allowed_labels"], "allowed_labels", True)
        require_object(o, {"input_id", "run_id", "status", "label"}, "observed arm")
        if o["input_id"] != c["input_id"]:
            raise ContractError("arm input identity mismatch")
        enum(o["status"], {"observed", "unrun", "unqualified"}, "run status")
        if o["status"] == "observed":
            texts(o, ("run_id", "label"))
        elif o["label"] is not None:
            raise ContractError("unqualified/unrun arm must not supply scored label")
        if o["run_id"] is not None:
            require_text(o["run_id"], "run_id")
    if contract["baseline"]["input_id"] == contract["variant"]["input_id"]:
        raise ContractError("paired perturbation needs distinct input identities")
    left, right = (set(contract[a]["allowed_labels"]) for a in ("baseline", "variant"))
    if relation == "same" and not left & right:
        raise ContractError("same relation has no admissible pair")
    if relation == "different" and len(left | right) == 1:
        raise ContractError("different relation has no admissible pair")
    result = {"schema_version": 1, "context_id": contract["context_id"],
              "case_id": contract["case_id"], "limitations": LIMITATIONS.copy() + [
                  "Checks supplied visible labels against the supplied oracle; not proof of model causality or independence."]}
    if any(observations[a]["status"] != "observed" for a in ("baseline", "variant")):
        return {**result, "status": "NOT_SCORED_MISSING_OR_UNQUALIFIED_RUN"}
    if observations["baseline"]["run_id"] == observations["variant"]["run_id"]:
        return {**result, "status": "NOT_SCORED_DUPLICATE_RUN_ID"}
    l, r = (observations[a]["label"] for a in ("baseline", "variant"))
    checks = {a + "_admissible": observations[a]["label"] in contract[a]["allowed_labels"] for a in ("baseline", "variant")}
    checks["declared_relation"] = relation == "any" or (relation == "same" and l == r) or (relation == "different" and l != r)
    return {**result, "status": "DECLARED_PAIR_MATCH" if all(checks.values()) else "DECLARED_PAIR_MISMATCH", "checks": checks}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="mode", required=True)
    a = sub.add_parser("analyze"); a.add_argument("model"); a.add_argument("packet"); a.add_argument("--horizon", type=int, default=2)
    r = sub.add_parser("review"); r.add_argument("frontier")
    c = sub.add_parser("compare"); c.add_argument("contract"); c.add_argument("observations")
    args = parser.parse_args(argv)
    try:
        if args.mode == "analyze":
            result = analyze(read_json(args.model), read_json(args.packet), args.horizon)
        elif args.mode == "review":
            result = review_frontier(read_json(args.frontier))
        else:
            result = compare_behavior(read_json(args.contract), read_json(args.observations))
        print(json.dumps(result, indent=2, ensure_ascii=False, sort_keys=True))
        # Exit 0 means valid processing, not a successful or authorized action.
        return 0
    except (OSError, ValueError, TypeError, RecursionError, UnicodeError) as exc:
        print(json.dumps({"status": "INPUT_OR_SEARCH_ERROR", "error": str(exc)}), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
