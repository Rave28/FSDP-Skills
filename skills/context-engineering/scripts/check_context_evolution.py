#!/usr/bin/env python3
"""Inspect declared changes and dependency impact between explicit anchor contracts.

No automatic merge, semantic validation, authentication, authority or native memory
access. Uses the v1.6 exact-anchor schema; reports candidates for source review.
"""
import argparse
from collections import deque
import json
import sys

from check_anchors import (ANCHOR_FIELDS, ContractError, check_envelope, compare,
                           dependency_order, exact, read_json, require_object,
                           require_text, require_intent, validate_anchors)

LIMITATIONS = [
    "Only declared records and dependency edges are compared. Unknown dependencies may change the result.",
    "A changed or unchanged field is not proof of scientific validity, applicability or authority.",
    "Review candidates require source-grounded adjudication; the tool never revalidates or authorizes them.",
    "No automatic merge, rollback, source retrieval, memory inspection or persistent changes.",
    "Identity, common ancestry, input coverage and reference correctness require separate evidence.",
]


def validate_contract(contract):
    check_envelope(contract, {"schema_version", "context_id", "anchors", "operations"}, "contract")
    validate_anchors(contract["anchors"], "contract anchors")
    dependency_order(contract["anchors"])
    ops = require_object(contract["operations"], label="operations")
    if ops:
        # Reuse the existing exact contract and route validator without asserting
        # that the intentionally empty packet is complete.
        compare(contract, {"schema_version": 1, "context_id": contract["context_id"],
                           "anchors": {}, "intents": {}})
    # DCEM allows an empty set of operations to represent a suspended/completed
    # scope. It must never be reported as a matching executable operation.


def same_context(*contracts):
    for contract in contracts:
        validate_contract(contract)
    if len({c["context_id"] for c in contracts}) != 1:
        raise ContractError("context_id mismatch; align logical scope explicitly before comparison")


def differences(before, after):
    """Whole-record comparison, including dependencies and type-tagged values."""
    result = {}
    for key in sorted(set(before) | set(after)):
        if key not in before:
            result[key] = "ADDED"
        elif key not in after:
            result[key] = "REMOVED"
        elif not exact(before[key], after[key]):
            result[key] = "MODIFIED"
    return result


def reverse_edges(*anchor_maps):
    users = {}
    for anchors in anchor_maps:
        for aid, record in anchors.items():
            users.setdefault(aid, set())
            for dep in record["requires"]:
                users.setdefault(dep, set()).add(aid)
    return users


def affected(users, seeds):
    """Reflexive transitive reachability from changed anchors."""
    seen = set(seeds)
    pending = deque(seen)
    while pending:
        for user in users.get(pending.popleft(), ()):
            if user not in seen:
                seen.add(user)
                pending.append(user)
    return seen


def dependents(users, seeds):
    # Start one edge downstream. Unlike affected()-seeds, this includes a
    # modified record that also depends on another changed record.
    first = {user for seed in seeds for user in users.get(seed, ())}
    return affected(users, first)


def touched_operations(contract, impact):
    return {op for op, routes in contract["operations"].items()
            if any(set(route["roots"]) & impact for route in routes)}


def compare_packet(contract, packet):
    if contract["operations"]:
        return compare(contract, packet)
    check_envelope(packet, {"schema_version", "context_id", "anchors", "intents"}, "packet")
    if contract["context_id"] != packet["context_id"]:
        raise ContractError("context_id mismatch: refusing cross-context comparison")
    expected, supplied = contract["anchors"], packet["anchors"]
    validate_anchors(supplied, "packet anchors")
    for op, intent in require_object(packet["intents"], label="intents").items():
        require_text(op, "packet operation ID")
        require_intent(intent, "packet intent")
    results = {}
    for aid, record in sorted(expected.items()):
        if aid not in supplied:
            results[aid] = {"status": "MISSING"}
        else:
            fields = sorted(f for f in ANCHOR_FIELDS if not exact(record[f], supplied[aid][f]))
            results[aid] = ({"status": "DIFFERENT", "fields": fields} if fields
                            else {"status": "EXACT_MATCH"})
    return {"schema_version": 1, "context_id": contract["context_id"],
            "scope": "DECLARED_EXACT_FIELDS_ONLY", "status": "NO_DECLARED_OPERATIONS",
            "anchors": results, "operations": {},
            "extra_packet_anchor_ids_unchecked": sorted(set(supplied) - set(expected)),
            "extra_packet_operation_ids_unchecked": sorted(packet["intents"]),
            "contract_anchors_not_required_by_any_route": sorted(expected),
            "limitations": LIMITATIONS.copy()}


def inspect_transition(before, after, packet):
    same_context(before, after)
    a, b = before["anchors"], after["anchors"]
    changes = differences(a, b)
    op_changes = differences(before["operations"], after["operations"])
    # Use two separate graphs, not synthetic paths alternating between revisions.
    old_deps = dependents(reverse_edges(a), changes)
    new_deps = dependents(reverse_edges(b), changes)
    downstream = (old_deps | new_deps) & set(b)
    # An edited dependent may need review even when none of its prerequisites
    # changed (for example, a newly claimed lemma or a removed prerequisite).
    edited_dependents = {aid for aid in changes if aid in b and
                         (b[aid]["requires"] or a.get(aid, {}).get("requires", []))}
    review = downstream | edited_dependents
    impact = set(changes) | old_deps | new_deps
    comparison = compare_packet(after, packet)
    operation_review = {}
    for op, outcome in comparison["operations"].items():
        routes = []
        for r in outcome["routes"]:
            candidates = sorted(set(r["required"]) & review)
            routes.append({"index": r["index"], "declared_match": r["declared_match"],
                           "dependent_review_candidates": candidates})
        clear = [r["index"] for r in routes if r["declared_match"] and not r["dependent_review_candidates"]]
        pending = [r["index"] for r in routes if r["declared_match"] and r["dependent_review_candidates"]]
        operation_review[op] = {"routes": routes,
                                "matched_routes_without_declared_dependent_review": clear,
                                "matched_routes_with_dependent_review": pending,
                                "status": ("NO_DECLARED_DEPENDENT_REVIEW_ON_MATCHED_ROUTE" if clear else
                                           "DEPENDENT_REVIEW_CANDIDATE" if pending else "DECLARED_GAP")}
    removed = {op for op, change in op_changes.items() if change == "REMOVED"}
    still_proposed = sorted(removed & set(packet["intents"]))
    if still_proposed:
        status = "REMOVED_INTENT_STILL_PROPOSED"
    elif not after["operations"]:
        status = "NO_DECLARED_OPERATIONS"
    elif comparison["status"] != "ALL_DECLARED_OPERATIONS_MATCH":
        status = "DECLARED_GAPS_PRESENT"
    elif any(x["status"] == "DEPENDENT_REVIEW_CANDIDATE" for x in operation_review.values()):
        status = "DEPENDENT_REVIEW_CANDIDATES_PRESENT"
    else:
        status = "DECLARED_ROUTES_MATCH_NO_REQUIRED_DEPENDENT_REVIEW_ON_SOME_ROUTE_PER_OPERATION"
    return {"schema_version": 1, "mode": "TRANSITION", "context_id": after["context_id"],
            "status": status, "direct_anchor_changes": changes, "direct_operation_changes": op_changes,
            "old_graph_dependent_ids": sorted(old_deps), "new_graph_dependent_ids": sorted(new_deps),
            "current_downstream_review_candidates": sorted(downstream),
            "current_edited_dependent_review_candidates": sorted(edited_dependents),
            "current_dependent_review_candidates": sorted(review),
            "unchanged_current_dependent_review_candidates": sorted(review - set(changes)),
            "changed_current_dependent_review_candidates": sorted(review & set(changes)),
            "removed_anchor_ids_still_in_packet": sorted((set(a) - set(b)) & set(packet["anchors"])),
            "removed_operation_ids_still_proposed": still_proposed,
            "affected_old_operations": sorted(touched_operations(before, impact) | set(op_changes) & set(before["operations"])),
            "affected_current_operations": sorted(touched_operations(after, impact) | set(op_changes) & set(after["operations"])),
            "operation_review": operation_review, "comparison": comparison,
            "limitations": LIMITATIONS.copy()}


def equal_at(a, b, key):
    if key not in a or key not in b:
        return key not in a and key not in b
    return exact(a[key], b[key])


def branch_changes(base, left, right):
    l = differences(base, left)
    r = differences(base, right)
    return {k: ("LEFT_ONLY" if k not in r else "RIGHT_ONLY" if k not in l else
                "CONVERGENT" if equal_at(left, right, k) else "DIVERGENT")
            for k in sorted(set(l) | set(r))}, l, r


def inspect_branches(base, left, right):
    same_context(base, left, right)
    ac, al, ar = (c["anchors"] for c in (base, left, right))
    changes, dl, dr = branch_changes(ac, al, ar)
    ops, ol, or_ = branch_changes(*(c["operations"] for c in (base, left, right)))
    # Conservative union graph catches even edges introduced on one branch that
    # depend on a record changed on the other. Union paths can be spurious;
    # this is a review set, not a proof of a joint model or successful merge.
    graph = reverse_edges(ac, al, ar)
    li, ri = affected(graph, dl), affected(graph, dr)
    lop, rop = set(ol), set(or_)
    for c in (base, left, right):
        lop.update(touched_operations(c, li))
        rop.update(touched_operations(c, ri))
    return {"schema_version": 1, "mode": "BRANCH_REVIEW", "context_id": base["context_id"],
            "status": "RECONCILIATION_REVIEW_ONLY", "anchor_changes": changes,
            "operation_changes": ops,
            "divergent_anchor_ids": sorted(k for k, v in changes.items() if v == "DIVERGENT"),
            "divergent_operation_ids": sorted(k for k, v in ops.items() if v == "DIVERGENT"),
            "left_changed_anchor_ids": sorted(dl), "right_changed_anchor_ids": sorted(dr),
            "shared_affected_anchor_ids": sorted(li & ri),
            "left_changes_in_right_impact": sorted(set(dl) & ri),
            "right_changes_in_left_impact": sorted(set(dr) & li),
            "shared_affected_operation_ids": sorted(lop & rop),
            "merged_contract_created": False, "limitations": LIMITATIONS.copy() + [
                "Union-graph reachability is conservative; independently valid branches need not be jointly feasible.",
                "Even disjoint declared edits require semantic and authority checks where consequential."]}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="mode", required=True)
    transition = sub.add_parser("transition", help="compare old/new independently established contracts and current packet")
    for arg in ("before", "after", "packet"):
        transition.add_argument(arg)
    branches = sub.add_parser("branches", help="compare two declared branches with their separately identified common base")
    for arg in ("base", "left", "right"):
        branches.add_argument(arg)
    args = parser.parse_args(argv)
    try:
        if args.mode == "transition":
            report = inspect_transition(*(read_json(getattr(args, n)) for n in ("before", "after", "packet")))
        else:
            report = inspect_branches(*(read_json(getattr(args, n)) for n in ("base", "left", "right")))
    except (OSError, ValueError, TypeError, RecursionError) as exc:
        print(json.dumps({"schema_version": 1, "status": "INVALID_INPUT", "error": str(exc)}, ensure_ascii=True), file=sys.stderr)
        return 2
    print(json.dumps(report, indent=2, ensure_ascii=True))
    if args.mode == "branches":
        return 0  # A report was generated, never a merge/validity verdict.
    return 0 if report["status"] in {"NO_DECLARED_OPERATIONS", "DECLARED_ROUTES_MATCH_NO_REQUIRED_DEPENDENT_REVIEW_ON_SOME_ROUTE_PER_OPERATION"} else 1


if __name__ == "__main__":
    sys.exit(main())
