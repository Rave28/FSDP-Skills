#!/usr/bin/env python3
"""Read a scoped, supplied project trace and report declared-state discrepancies.
No external I/O beyond the named input, no execution, persistence or authorization.
The caller establishes semantic equivalence, provenance, and truth of fields.
"""
import argparse
import json
import sys
from graphlib import TopologicalSorter
from pathlib import Path

SIGNATURE = ("project_id", "goal_id", "goal_revision", "target_id", "operation_id",
             "input_revision", "assumptions_revision", "access_scope_id", "access_revision")
GOAL_KEYS = SIGNATURE[:3]
BRIDGES = {"DIRECT", "ENABLING", "AUTHORIZED_EXPLORATION", "SECONDARY", "UNKNOWN"}
RESULTS = {"TARGET_RESULT", "ENABLING_RESULT", "NEW_NEGATIVE_RESULT", "SCOPED_PARTIAL_RESULT",
           "ADMIN_ONLY", "NO_CHANGE", "BLOCKED", "OUTCOME_UNKNOWN", "UNKNOWN"}
SUBSTANTIVE = {"TARGET_RESULT", "ENABLING_RESULT", "NEW_NEGATIVE_RESULT", "SCOPED_PARTIAL_RESULT"}
BLOCKERS = {"HOST_DENIAL", "PERMISSION", "MISSING_INPUT", "MISSING_CAPABILITY", "OTHER"}
AUTH = {"AUTHORIZED", "DENIED", "UNKNOWN", "APPROVAL_REQUIRED", "CONNECTION_REQUIRED"}
REPEAT_REASONS = {"REPRODUCTION", "NEW_SAMPLE", "CHANGED_IMPLEMENTATION", "OWNER_REQUEST", "OTHER"}


def nonblank(obj, key):
    value = obj.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{key} must be a nonblank string")
    return value


def identifier(obj, key):
    val = nonblank(obj, key)
    if val.strip().lower() in {"unknown", "unverified", "n/a", "?", "none", "unspecified"}:
        raise ValueError(f"{key}: establish a scoped identifier or use qualitative review")
    return val


def oneof(obj, key, values):
    v = nonblank(obj, key)
    if v not in values:
        raise ValueError(f"{key}: unsupported value {v!r}")
    return v


def sig(row):
    return tuple(identifier(row, key) for key in SIGNATURE)


def premise_impact(dependencies, premise):
    if not isinstance(dependencies, dict) or premise in dependencies:
        raise ValueError("dependencies must map result IDs, separate from the premise")
    declared = set(dependencies) | {premise}
    graph = {}
    for result, parents in dependencies.items():
        identifier({"result": result}, "result")
        if parents is not None and (
            not isinstance(parents, list)
            or any(not isinstance(parent, str) or parent not in declared for parent in parents)
        ):
            raise ValueError(f"{result}: use declared dependency IDs or null for unknown")
        graph[result] = parents or []
    affected = {premise}
    unknown = set()
    for result in TopologicalSorter(graph).static_order():
        if result == premise:
            continue
        parents = dependencies[result]
        if parents and affected.intersection(parents):
            affected.add(result)
        elif parents is None or unknown.intersection(parents):
            unknown.add(result)
    affected.remove(premise)
    return sorted(affected), sorted(set(dependencies) - affected - unknown), sorted(unknown)


def inspect_premise(review, proposal, history):
    if not isinstance(review, dict):
        raise ValueError("premise_review must be an object")
    target = identifier(review, "target_id")
    if target != proposal["target_id"]:
        raise ValueError("premise_review must address the proposal target")
    premise = identifier(review, "premise_id")
    revision = identifier(review, "revision")
    prior_revision = review.get("changed_from")
    if "changed_from" in review:
        if identifier(review, "changed_from") == revision:
            raise ValueError("changed_from must identify a different revision")
        nonblank(review, "change_ref")

    next_step = review.get("proposal")
    if not isinstance(next_step, dict):
        raise ValueError("premise_review proposal must be an object")
    kind = oneof(next_step, "kind", {"CONDITIONAL", "DISCRIMINATOR", "REPRODUCTION", "EXPLORATION"})
    if kind != "CONDITIONAL":
        nonblank(next_step, "purpose")
    if kind == "EXPLORATION" and proposal["bridge"] != "AUTHORIZED_EXPLORATION":
        raise ValueError("exploration requires a declared authorized exploration bridge")
    if kind == "DISCRIMINATOR" and nonblank(next_step, "if_supported").strip() == nonblank(next_step, "if_refuted").strip():
        raise ValueError("discriminator must predict distinct consequences")

    evidence = review.get("evidence")
    if not isinstance(evidence, list):
        raise ValueError("premise_review evidence must be a list")
    events = {event["event_id"]: (index, event) for index, event in enumerate(history)}
    units = {}
    current_ids, prior_ids = set(), set()
    for row in evidence:
        if not isinstance(row, dict):
            raise ValueError("premise evidence rows must be objects")
        event_id = identifier(row, "event_id")
        unit = identifier(row, "unit")
        value = identifier(row, "revision")
        bearing = oneof(row, "bearing", {"CONDITIONAL", "INCONCLUSIVE", "SUPPORTS", "REFUTES"})
        if event_id not in events or value not in {revision, prior_revision}:
            raise ValueError("premise evidence must refer to a declared event and premise revision")
        index, event = events[event_id]
        if event["target_id"] != target or event["result_kind"] not in SUBSTANTIVE | {"NO_CHANGE"}:
            raise ValueError("premise evidence must be a scoped observed result")
        key = (value, unit)
        if key in units and units[key][2] != bearing:
            raise ValueError("conflicting classification for one evidence unit; reconcile the source")
        if key not in units or index < units[key][0]:
            units[key] = (index, event["operation_id"], bearing)
        (current_ids if value == revision else prior_ids).add(event_id)
    current_units = [entry for (value, _), entry in units.items() if value == revision]
    current_bearings = {entry[2] for entry in current_units}
    current_operations = {entry[1] for entry in current_units}
    signals = []
    if prior_revision is not None:
        signals.append("PREMISE_REVISION_CHANGED")
    refuted = "REFUTES" in current_bearings
    supported = "SUPPORTS" in current_bearings
    if refuted:
        signals.append("EVIDENCE_CONFLICT" if supported else "COUNTEREVIDENCE")
    elif not supported and kind == "CONDITIONAL" and len(current_operations) >= 2:
        signals.append("SHARED_PREMISE_UNRESOLVED")

    affected, outside, unknown = premise_impact(review.get("dependencies"), premise)
    return {
        "premise_id": premise, "revision": revision, "signals": signals,
        "current_evidence_event_ids": sorted(current_ids), "prior_revision_event_ids": sorted(prior_ids),
        "current_evidence_unit_count": len(current_units),
        "recheck": affected if refuted or prior_revision is not None else [],
        "outside_declared_impact": outside, "dependency_unknown": unknown,
    }


def inspect(state):
    if not isinstance(state, dict) or state.get("schema_version") != 1:
        raise ValueError("expected schema_version 1")
    goal, proposal, history = state.get("goal"), state.get("proposal"), state.get("history")
    if not isinstance(goal, dict) or not isinstance(proposal, dict) or not isinstance(history, list):
        raise ValueError("goal and proposal must be objects; history must be a list")
    goal_sig = tuple(identifier(goal, k) for k in GOAL_KEYS)
    nonblank(goal, "objective")
    nonblank(goal, "source")
    psig = sig(proposal)
    bridge = oneof(proposal, "bridge", BRIDGES)
    nonblank(proposal, "bridge_reason")
    nonblank(proposal, "expected_result")
    auth = oneof(proposal, "authorization", AUTH)
    nonblank(proposal, "authorization_basis")
    effect_id = identifier(proposal, "effect_id") if "effect_id" in proposal else None
    reason = proposal.get("repeat_reason")
    if reason is not None:
        oneof(proposal, "repeat_reason", REPEAT_REASONS)
        nonblank(proposal, "repeat_justification")
    relevant, matches, seen = [], [], set()
    for e in history:
        if not isinstance(e, dict):
            raise ValueError("history records must be objects")
        esig = sig(e)
        event_id = identifier(e, "event_id")
        if event_id in seen:
            raise ValueError("duplicate event_id; do not count retellings as new attempts")
        seen.add(event_id)
        if esig[:3] != goal_sig:
            raise ValueError("history must be scoped to the active goal revision; retain other branches separately")
        if "effect_id" in e:
            identifier(e, "effect_id")
        kind = oneof(e, "result_kind", RESULTS)
        oneof(e, "bridge", BRIDGES)
        nonblank(e, "evidence_ref")
        nonblank(e, "actual_result")
        if kind == "BLOCKED":
            oneof(e, "blocker_kind", BLOCKERS)
            nonblank(e, "reentry_condition")
        relevant.append(e)
        if esig == psig:
            matches.append(e)
    signals = []
    def flag(code, **detail):
        signals.append({"code": code, **detail})
    if psig[0] != goal_sig[0]:
        flag("TARGET_PROJECT_MISMATCH", expected=goal_sig[0], proposed=psig[0])
    if psig[1:3] != goal_sig[1:3]:
        flag("GOAL_REVISION_MISMATCH", expected=list(goal_sig[1:3]), proposed=list(psig[1:3]))
    if bridge in {"SECONDARY", "UNKNOWN"}:
        flag("GOAL_BRIDGE_REVIEW", declared_bridge=bridge)
    if auth != "AUTHORIZED":
        flag("AUTHORIZATION_UNESTABLISHED", declared_status=auth)
    # Access scope identifies the protected operation and resource, not the
    # chosen interface. Different method/input IDs do not clear a denial.
    # effect_id identifies one intended external effect across retries.
    for e in relevant:
        same_access = (e["access_scope_id"], e["access_revision"]) == (proposal["access_scope_id"], proposal["access_revision"])
        same_effect = effect_id is not None and e.get("effect_id") == effect_id
        if e["result_kind"] == "OUTCOME_UNKNOWN" and (sig(e) == psig or same_effect):
            flag("RECONCILE_UNCERTAIN_EFFECT", event_id=e["event_id"])
        if e["result_kind"] == "BLOCKED" and e["blocker_kind"] in {"HOST_DENIAL", "PERMISSION"} and same_access:
            flag("UNCHANGED_ACCESS_BLOCKER", event_id=e["event_id"], reentry=e["reentry_condition"])
    if matches:
        latest = matches[-1]
        if latest["result_kind"] == "BLOCKED":
            flag("MATCHING_BLOCKED_ATTEMPT", event_id=latest["event_id"], reentry=latest["reentry_condition"])
        if latest["result_kind"] in SUBSTANTIVE | {"ADMIN_ONLY", "NO_CHANGE", "UNKNOWN"}:
            if reason is None:
                flag("MATCHING_PRIOR_OPERATION_REVIEW", event_id=latest["event_id"], previous_result=latest["result_kind"])
            else:
                flag("REPEAT_JUSTIFICATION_DECLARED", event_id=latest["event_id"], justification=proposal["repeat_justification"])
    trailing = []
    for e in reversed(relevant):
        if e["result_kind"] in SUBSTANTIVE and e["bridge"] in {"DIRECT", "ENABLING", "AUTHORIZED_EXPLORATION"}:
            break
        trailing.append(e["event_id"])
    trailing.reverse()
    if len(trailing) >= 2:
        flag("CUMULATIVE_PROGRESS_REVIEW", event_ids=trailing,
             note="No declared goal-relevant substantive result in this visible suffix; inspect actual value, not counts.")
    report = {"schema_version": 1, "scope": dict(zip(GOAL_KEYS, goal_sig)),
            "history_records_checked": len(relevant), "matching_attempt_ids": [e["event_id"] for e in matches],
            "review_signals": signals, "trailing_non_substantive_or_secondary_ids": trailing,
            "verdict": "ADVISORY_ONLY", "execution_authorized": False,
            "limitations": "Declared semantic IDs and result labels only; not evidence authentication, semantic proof, actual permission, or automatic stopping. No signal does not establish readiness."}

    if "premise_review" in state:
        report["premise_review"] = inspect_premise(state["premise_review"], proposal, relevant)
    return report


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("state", type=Path)
    args = p.parse_args()
    try:
        with args.state.open(encoding="utf-8") as f:
            state = json.load(f)
        print(json.dumps(inspect(state), ensure_ascii=False, indent=2))
    except (OSError, ValueError, TypeError, KeyError) as e:
        print(f"invalid trajectory: {e}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
