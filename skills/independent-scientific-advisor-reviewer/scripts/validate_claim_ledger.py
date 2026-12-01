#!/usr/bin/env python3
"""Structural completeness checker for a scientific claim ledger.

WARNING: A passing check does NOT verify any scientific claim or citation.
Usage: python validate_claim_ledger.py path/to/ledger.json
"""
import json
import sys
from pathlib import Path

REQUIRED = ("id", "proposition", "assumptions", "evidence_label", "evidence", "source", "status", "severity", "closure_test", "decision")
LABELS = {"VERIFIED HERE", "REPRODUCED", "AUTHOR-REPORTED", "SOURCE-REPORTED", "INFERRED", "UNVERIFIED"}
STATUS = {"CLOSED WITH EVIDENCE", "PARTIAL", "UNCHANGED", "REGRESSED", "NEW"}
SEVERITIES = {"FATAL", "MAJOR", "MODERATE", "MINOR"}
DECISIONS = {"PROCEED", "TEST FIRST", "REVISE", "HOLD", "STOP"}


def validate(payload):
    problems = []
    if not isinstance(payload, dict):
        return ["Root must be a JSON object"]
    if not isinstance(payload.get("project"), str) or not payload["project"].strip():
        problems.append("project must be a nonempty string")
    if not isinstance(payload.get("version"), str) or not payload["version"].strip():
        problems.append("version must be a nonempty string")
    claims = payload.get("claims")
    if not isinstance(claims, list) or not claims:
        return problems + ["claims must be a nonempty array"]
    seen = set()
    for index, claim in enumerate(claims):
        p = f"claims[{index}]"
        if not isinstance(claim, dict):
            problems.append(f"{p} must be object")
            continue
        for field in REQUIRED:
            if field not in claim:
                problems.append(f"{p}.{field} missing")
            elif field != "assumptions" and (not isinstance(claim[field], str) or not claim[field].strip()):
                problems.append(f"{p}.{field} must be a nonempty string")
        if "assumptions" in claim and (not isinstance(claim["assumptions"], list) or not all(isinstance(x, str) and x.strip() for x in claim["assumptions"])):
            problems.append(f"{p}.assumptions must be array of nonempty strings")
        if isinstance(claim.get("id"), str):
            if claim["id"] in seen:
                problems.append(f"{p}.id duplicate")
            else:
                seen.add(claim["id"])
        for field, allowed in (("evidence_label", LABELS), ("status", STATUS), ("severity", SEVERITIES), ("decision", DECISIONS)):
            if field in claim and (not isinstance(claim[field], str) or claim[field] not in allowed):
                problems.append(f"{p}.{field} must be one of {sorted(allowed)}")
    return problems


def main():
    if len(sys.argv) != 2:
        print("Usage: python validate_claim_ledger.py ledger.json", file=sys.stderr)
        return 2
    try:
        source = Path(sys.argv[1])
        if source.stat().st_size > 2_000_000:
            raise ValueError("Ledger exceeds 2MB limit")
        payload = json.loads(source.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError, ValueError) as ex:
        print(f"Input error: {ex}", file=sys.stderr)
        return 2
    issues = validate(payload)
    if issues:
        for issue in issues:
            print("ERROR:", issue)
        return 1
    print(f"PASS: {len(payload['claims'])} claim record(s) structurally complete. SCIENTIFIC TRUTH NOT CHECKED.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
