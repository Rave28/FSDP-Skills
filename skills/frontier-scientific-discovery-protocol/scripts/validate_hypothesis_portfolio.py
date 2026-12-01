#!/usr/bin/env python3
"""Validate structural completeness of a frontier-science candidate portfolio.

Does NOT verify mathematical correctness, novelty, empirical truth, or soundness.
Usage: python validate_hypothesis_portfolio.py candidates.json
"""
import json
import sys
from pathlib import Path

FIELDS = ("id", "title", "mechanism", "bridge", "assumptions", "null_model", "prediction", "falsifier", "first_test", "novelty", "evidence_level", "decision")
LEVELS = {"LEVEL 1", "LEVEL 2", "LEVEL 3", "LEVEL 4"}
DECISIONS = {"PROCEED", "TEST FIRST", "REVISE", "HOLD", "STOP"}


def validate(payload):
    faults = []
    if not isinstance(payload, dict):
        return ["root must be an object"]
    for field in ("problem", "version"):
        if not isinstance(payload.get(field), str) or not payload[field].strip():
            faults.append(f"{field} must be a nonempty string")
    candidates = payload.get("candidates")
    if not isinstance(candidates, list) or not candidates:
        return faults + ["candidates must be a nonempty array"]
    seen = set()
    for i, card in enumerate(candidates):
        path = f"candidates[{i}]"
        if not isinstance(card, dict):
            faults.append(f"{path} must be an object")
            continue
        for field in FIELDS:
            if field not in card:
                faults.append(f"{path}.{field} missing")
            elif field != "assumptions" and (not isinstance(card[field], str) or not card[field].strip()):
                faults.append(f"{path}.{field} nonempty string required")
        if "assumptions" in card and (not isinstance(card["assumptions"], list) or not all(isinstance(s, str) and s.strip() for s in card["assumptions"])):
            faults.append(f"{path}.assumptions must be an array of strings")
        if isinstance(card.get("id"), str):
            if card["id"] in seen:
                faults.append(f"{path}.id duplicate")
            seen.add(card["id"])
        if "evidence_level" in card and card["evidence_level"] not in LEVELS:
            faults.append(f"{path}.evidence_level must be in {sorted(LEVELS)}")
        if "decision" in card and card["decision"] not in DECISIONS:
            faults.append(f"{path}.decision must be in {sorted(DECISIONS)}")
    return faults


def main():
    if len(sys.argv) != 2:
        print("Usage: python validate_hypothesis_portfolio.py candidates.json", file=sys.stderr)
        return 2
    try:
        source = Path(sys.argv[1])
        if source.stat().st_size > 2_000_000:
            raise ValueError("Input too large; 2MB maximum")
        payload = json.loads(source.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError, ValueError) as error:
        print(f"Input error: {error}", file=sys.stderr)
        return 2
    issues = validate(payload)
    if issues:
        for issue in issues:
            print("ERROR:", issue)
        return 1
    print(f"PASS: {len(payload['candidates'])} candidate card(s) structurally complete; NO SCIENTIFIC VALIDATION PERFORMED.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
