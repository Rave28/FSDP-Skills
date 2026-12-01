#!/usr/bin/env python3
"""Compare a structured context packet with a separately grounded contract.

Local JSON only. Checks declared exact record equality, intent alternatives and
transitive dependency coverage; never authenticates sources, reasons about the
truth of the records, or authorizes actions. No network or external writes.
"""
import argparse
from decimal import Decimal
import json
from pathlib import Path
import sys

SCHEMA = 1
MAX_FILE_BYTES = 8 * 1024 * 1024
ANCHOR_FIELDS = {"source", "revision", "value", "scope", "evidence", "requires"}


class ContractError(ValueError):
    pass


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ContractError("duplicate JSON object key: " + key)
        result[key] = value
    return result


def reject_constant(value):
    raise ContractError("non-finite JSON constant: " + value)


def read_json(path):
    with Path(path).open("rb") as file:
        data = file.read(MAX_FILE_BYTES + 1)
    if len(data) > MAX_FILE_BYTES:
        raise ContractError("input exceeds local 8 MiB parser limit")
    return json.loads(data.decode("utf-8"), object_pairs_hook=unique_object,
                      parse_constant=reject_constant, parse_float=Decimal)


def canonical(value):
    # Explicit type tags avoid Python's equality of True, 1 and 1.0.
    # The file parser reads decimals exactly rather than rounding to binary float.
    if value is None:
        return ("null",)
    if type(value) is bool:
        return ("bool", value)
    if type(value) is int:
        return ("int", value)
    if isinstance(value, (Decimal, float)):
        number = value if isinstance(value, Decimal) else Decimal(repr(value))
        if not number.is_finite():
            raise ContractError("value is not finite JSON")
        return ("decimal", number.as_tuple())
    if isinstance(value, str):
        return ("str", value)
    if isinstance(value, list):
        return ("array", tuple(canonical(item) for item in value))
    if isinstance(value, dict) and all(isinstance(key, str) for key in value):
        return ("object", tuple((key, canonical(value[key])) for key in sorted(value)))
    raise ContractError("value is not finite JSON")


def exact(a, b):
    return canonical(a) == canonical(b)


def require_object(value, fields=None, label="object"):
    if not isinstance(value, dict):
        raise ContractError(label + " must be an object")
    if fields is not None and set(value) != fields:
        raise ContractError(label + " has missing or unexpected fields")
    return value


def require_text(value, label):
    if not isinstance(value, str) or not value.strip():
        raise ContractError(label + " must be non-empty text")
    return value


def id_list(value, label, nonempty=False):
    if not isinstance(value, list) or (nonempty and not value):
        raise ContractError(label + " must be " + ("a non-empty" if nonempty else "an") + " array")
    for item in value:
        require_text(item, label + " item")
    if len(set(value)) != len(value):
        raise ContractError(label + " has duplicate IDs")
    return value


def check_envelope(data, fields, label):
    require_object(data, fields, label)
    if type(data["schema_version"]) is not int or data["schema_version"] != SCHEMA:
        raise ContractError(label + " schema_version must be integer 1")
    require_text(data["context_id"], label + " context_id")
    canonical(data)  # Reject non-finite or otherwise invalid values anywhere.


def validate_anchors(anchors, label):
    require_object(anchors, label=label)
    for aid, record in anchors.items():
        require_text(aid, label + " ID")
        require_object(record, ANCHOR_FIELDS, label + ":" + aid)
        for field in ("source", "revision", "scope", "evidence"):
            require_text(record[field], aid + " " + field)
        id_list(record["requires"], aid + " requires")
        canonical(record["value"])


def dependency_order(anchors):
    """Return a topological ordering; reject missing edges or dependency cycles."""
    from collections import deque
    users = {aid: [] for aid in anchors}
    degree = {}
    for aid, record in anchors.items():
        deps = record["requires"]
        degree[aid] = len(deps)
        for dep in deps:
            if dep not in anchors:
                raise ContractError("unknown dependency in contract: " + aid + " -> " + dep)
            users[dep].append(aid)
    queue = deque(sorted(a for a, n in degree.items() if n == 0))
    order = []
    while queue:
        aid = queue.popleft()
        order.append(aid)
        for user in sorted(users[aid]):
            degree[user] -= 1
            if degree[user] == 0:
                queue.append(user)
    if len(order) != len(anchors):
        raise ContractError("contract contains cyclic dependencies; use a separately justified grouped representation")
    return order


def dependency_closure(anchors, roots):
    seen = set()
    pending = list(roots)
    while pending:
        aid = pending.pop()
        if aid not in seen:
            seen.add(aid)
            pending.extend(anchors[aid]["requires"])
    return sorted(seen)


def require_intent(intent, label):
    require_object(intent, label=label)
    if not intent:
        raise ContractError(label + " must not be empty")
    canonical(intent)


def compare(contract, packet):
    """Return scoped per-operation findings. The contract is not self-authenticating."""
    check_envelope(contract, {"schema_version", "context_id", "anchors", "operations"}, "contract")
    check_envelope(packet, {"schema_version", "context_id", "anchors", "intents"}, "packet")
    if contract["context_id"] != packet["context_id"]:
        raise ContractError("context_id mismatch: refusing cross-context comparison")
    expected = contract["anchors"]
    supplied = packet["anchors"]
    operations = require_object(contract["operations"], label="operations")
    intents = require_object(packet["intents"], label="intents")
    validate_anchors(expected, "contract anchors")
    validate_anchors(supplied, "packet anchors")
    dependency_order(expected)
    if not operations:
        raise ContractError("contract must declare at least one operation")
    for op, alternatives in operations.items():
        require_text(op, "operation ID")
        if not isinstance(alternatives, list) or not alternatives:
            raise ContractError(op + " must have at least one alternative route")
        for route in alternatives:
            require_object(route, {"intent", "roots"}, "route")
            require_intent(route["intent"], "route intent")
            id_list(route["roots"], "route roots", nonempty=True)
            if any(root not in expected for root in route["roots"]):
                raise ContractError(op + " has an unknown route root")
    for op, intent in intents.items():
        require_text(op, "packet operation ID")
        require_intent(intent, "packet intent")
    anchor_results = {}
    for aid, record in sorted(expected.items()):
        if aid not in supplied:
            anchor_results[aid] = {"status": "MISSING"}
            continue
        differences = sorted(field for field in ANCHOR_FIELDS
                             if not exact(record[field], supplied[aid][field]))
        anchor_results[aid] = ({"status": "DIFFERENT", "fields": differences}
                               if differences else {"status": "EXACT_MATCH"})
    operation_results = {}
    covered = set()
    for op, alternatives in sorted(operations.items()):
        routes = []
        for index, route in enumerate(alternatives):
            required = dependency_closure(expected, route["roots"])
            covered.update(required)
            gaps = [aid for aid in required if anchor_results[aid]["status"] != "EXACT_MATCH"]
            match = op in intents and exact(route["intent"], intents[op])
            routes.append({"index": index, "intent_match": match, "required": required,
                           "anchor_gaps": gaps, "declared_match": match and not gaps})
        matched = [r["index"] for r in routes if r["declared_match"]]
        if matched:
            status = "DECLARED_MATCH"
        elif op not in intents:
            status = "INTENT_MISSING"
        elif not any(r["intent_match"] for r in routes):
            status = "INTENT_MISMATCH"
        else:
            status = "DECLARED_GAP"
        operation_results[op] = {"status": status, "matched_routes": matched, "routes": routes}
    all_match = all(r["status"] == "DECLARED_MATCH" for r in operation_results.values())
    return {
        "schema_version": SCHEMA,
        "context_id": contract["context_id"],
        "scope": "DECLARED_EXACT_FIELDS_AND_DAG_ROUTES_ONLY",
        "status": "ALL_DECLARED_OPERATIONS_MATCH" if all_match else "DECLARED_GAPS_PRESENT",
        "anchors": anchor_results,
        "operations": operation_results,
        "extra_packet_anchor_ids_unchecked": sorted(set(supplied) - set(expected)),
        "extra_packet_operation_ids_unchecked": sorted(set(intents) - set(operations)),
        "contract_anchors_not_required_by_any_route": sorted(set(expected) - covered),
        "limitations": ["No source authentication, semantic entailment or current authority validation.",
                        "No proof that the contract is complete, correct or independently captured.",
                        "No claim about actual model exposure, learning, native memory or future access.",
                        "A declared match is not permission to execute; unexamined extra content may matter."]
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("contract", help="explicit source-grounded contract JSON")
    parser.add_argument("packet", help="candidate packet JSON")
    args = parser.parse_args(argv)
    try:
        result = compare(read_json(args.contract), read_json(args.packet))
    except (OSError, ValueError, TypeError, RecursionError, ArithmeticError) as exc:
        print(json.dumps({"status": "INVALID_INPUT", "error": str(exc)}), file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2, ensure_ascii=True, allow_nan=False))
    return 0 if result["status"] == "ALL_DECLARED_OPERATIONS_MATCH" else 1


if __name__ == "__main__":
    raise SystemExit(main())
