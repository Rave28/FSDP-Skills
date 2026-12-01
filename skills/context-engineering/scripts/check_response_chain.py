#!/usr/bin/env python3
"""Replay explicitly supplied context deltas, then check a separate exact contract.

Local records only; no transcript inspection, source authentication, memory API,
permissions, or semantic validation. Uses the v1.6 exact-anchor checker.
"""
import argparse
from copy import deepcopy
import json
import sys

from check_anchors import (
    ContractError, check_envelope, compare, exact, read_json, require_intent,
    require_object, require_text, validate_anchors,
)


class ChainGap(ValueError):
    """Well-formed records that cannot be safely replayed on the supplied base."""

    def __init__(self, reason, **details):
        super().__init__(reason)
        self.reason = reason
        self.details = details


def validate_packet(packet):
    check_envelope(packet, {"schema_version", "context_id", "anchors", "intents"}, "checkpoint packet")
    validate_anchors(packet["anchors"], "checkpoint anchors")
    require_object(packet["intents"], label="checkpoint intents")
    for key, value in packet["intents"].items():
        require_text(key, "intent ID")
        require_intent(value, "checkpoint intent")


def validate_changes(changes, kind):
    require_object(changes, label=kind + " changes")
    for key, patch in changes.items():
        require_text(key, kind + " change ID")
        require_object(patch, {"before", "after"}, kind + " change")
        for side in ("before", "after"):
            value = patch[side]
            if value is not None:
                if kind == "anchors":
                    validate_anchors({key: value}, "anchor change")
                else:
                    require_intent(value, "intent change")
        if exact(patch["before"], patch["after"]):
            raise ContractError("no-op change in " + kind)


def validate_chain(chain):
    require_object(chain, {"schema_version", "checkpoint", "deltas"}, "chain")
    if type(chain["schema_version"]) is not int or chain["schema_version"] != 1:
        raise ContractError("chain schema_version must be integer 1")
    checkpoint = require_object(chain["checkpoint"], {"id", "packet"}, "checkpoint")
    require_text(checkpoint["id"], "checkpoint ID")
    validate_packet(checkpoint["packet"])
    if not isinstance(chain["deltas"], list):
        raise ContractError("deltas must be an array")
    for delta in chain["deltas"]:
        require_object(delta, {"id", "parent", "context_id", "anchors", "intents"}, "delta")
        for key in ("id", "parent", "context_id"):
            require_text(delta[key], "delta " + key)
        validate_changes(delta["anchors"], "anchors")
        validate_changes(delta["intents"], "intents")
        if not delta["anchors"] and not delta["intents"]:
            raise ContractError("delta must contain at least one material change")


def replay(chain, expected_base=None, expected_head=None):
    """Return materialized packet and scoped endpoint observations; do not mutate input."""
    validate_chain(chain)
    for name, value in (("expected_base", expected_base), ("expected_head", expected_head)):
        if value is not None:
            require_text(value, name)
    checkpoint = chain["checkpoint"]
    base = checkpoint["id"]
    packet = deepcopy(checkpoint["packet"])
    if expected_base is not None and base != expected_base:
        raise ChainGap("BASE_MISMATCH", supplied_base=base, expected_base=expected_base)
    seen = {base}
    parent = base
    for delta in chain["deltas"]:
        did = delta["id"]
        if did in seen:
            raise ChainGap("DUPLICATE_RECORD_ID", record=did)
        if delta["context_id"] != packet["context_id"]:
            raise ChainGap("CONTEXT_ID_MISMATCH", record=did)
        if delta["parent"] != parent:
            raise ChainGap("PARENT_MISMATCH", record=did, expected_parent=parent,
                           declared_parent=delta["parent"])
        # Validate every prior value before applying any part of this delta.
        for kind in ("anchors", "intents"):
            for key, patch in delta[kind].items():
                if not exact(packet[kind].get(key), patch["before"]):
                    raise ChainGap("PRIOR_RECORD_MISMATCH", record=did, kind=kind, key=key)
        for kind in ("anchors", "intents"):
            for key, patch in delta[kind].items():
                if patch["after"] is None:
                    del packet[kind][key]
                else:
                    packet[kind][key] = deepcopy(patch["after"])
        seen.add(did)
        parent = did
    if expected_head is not None and parent != expected_head:
        raise ChainGap("HEAD_MISMATCH", supplied_head=parent, expected_head=expected_head)
    meta = {
        "base": base, "head": parent, "records_replayed": len(chain["deltas"]),
        "endpoint_checks": {
            "base": "MATCH" if expected_base is not None else "NOT_PROVIDED",
            "head": "MATCH" if expected_head is not None else "NOT_PROVIDED",
        },
    }
    return packet, meta


LIMITATIONS = [
    "Replay covers only supplied records; unknown or fabricated omitted events are not detected.",
    "Expected endpoint IDs must be grounded separately; ID matches are not authentication.",
    "The comparison checks declared exact fields, dependencies and intents, not truth, semantics or permission.",
    "No claim about native context capacity, actual later model exposure, memory retention or source access.",
]


def inspect_chain(contract, chain, expected_base=None, expected_head=None):
    try:
        packet, meta = replay(chain, expected_base, expected_head)
    except ChainGap as exc:
        return {"schema_version": 1, "chain_status": "REPLAY_GAP", "reason": exc.reason,
                "details": exc.details, "comparison": None, "limitations": LIMITATIONS.copy()}
    comparison = compare(contract, packet)
    return {"schema_version": 1, "chain_status": "SUPPLIED_CHAIN_REPLAYED", **meta,
            "comparison": comparison, "limitations": LIMITATIONS.copy()}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("contract", help="independently established exact anchor contract")
    parser.add_argument("chain", help="explicit checkpoint and ordered delta records")
    parser.add_argument("--expected-base", help="separately known logical checkpoint ID")
    parser.add_argument("--expected-head", help="separately known logical final record ID")
    args = parser.parse_args(argv)
    try:
        report = inspect_chain(read_json(args.contract), read_json(args.chain),
                               args.expected_base, args.expected_head)
    except (OSError, ValueError, TypeError, RecursionError) as exc:
        print(json.dumps({"schema_version": 1, "status": "INVALID_INPUT", "error": str(exc)},
                         ensure_ascii=True), file=sys.stderr)
        return 2
    print(json.dumps(report, indent=2, ensure_ascii=True))
    if report["chain_status"] != "SUPPLIED_CHAIN_REPLAYED":
        return 1
    return 0 if report["comparison"]["status"] == "ALL_DECLARED_OPERATIONS_MATCH" else 1


if __name__ == "__main__":
    sys.exit(main())
