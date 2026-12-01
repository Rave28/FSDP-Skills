"""SkillCoach-inspired offline evidence scorer. Python 3.10+, standard library.

Runner events must be collected outside the evaluated agent's write authority.
The origin label is a trust assumption, NOT cryptographic authentication.
"""
import argparse
import copy
import hashlib
import json
import math
from pathlib import Path

WEIGHTS = {"selection": .4, "following": .3, "composition": .2, "reflection": .1}


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"),
                                    allow_nan=False).encode()).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def fields(obj, required, optional=()):
    require(isinstance(obj, dict), "Expected an object")
    require(set(required) <= set(obj) <= set(required) | set(optional),
            "Missing or unknown fields: " + str(set(obj) ^ set(required)))


def positive(value):
    return type(value) in (int, float) and math.isfinite(value) and value > 0


def sha(value):
    return isinstance(value, str) and len(value) == 64 and all(c in "0123456789abcdef" for c in value)


def validate_rubric(r):
    fields(r, ("schema_version", "id", "version", "skills", "gold_skills",
               "threshold", "criteria", "dependencies"))
    require(type(r["schema_version"]) is int and r["schema_version"] == 1, "Unsupported schema")
    require(isinstance(r["id"], str) and r["id"], "Missing rubric id")
    require(type(r["version"]) is int and r["version"] > 0, "Invalid version")
    require(positive(r["threshold"]) and r["threshold"] <= 1, "Invalid threshold")
    require(isinstance(r["skills"], dict) and all(isinstance(k, str) and k and sha(v)
            for k, v in r["skills"].items()), "Invalid skill hashes")
    require(isinstance(r["gold_skills"], list) and all(isinstance(x, str) for x in r["gold_skills"])
            and len(set(r["gold_skills"])) == len(r["gold_skills"])
            and set(r["gold_skills"]) <= set(r["skills"]), "Invalid gold skills")
    require(isinstance(r["criteria"], list) and isinstance(r["dependencies"], list), "Expected lists")
    ids = set()
    for c in r["criteria"]:
        fields(c, ("id", "dimension", "weight", "critical", "source", "actions"))
        require(isinstance(c["id"], str) and c["id"] and c["id"] not in ids, "Duplicate/invalid criterion")
        ids.add(c["id"])
        require(c["dimension"] in ("following", "reflection"), "Invalid criterion dimension")
        require(positive(c["weight"]) and type(c["critical"]) is bool, "Invalid criterion weight/critical")
        require(isinstance(c["source"], str) and c["source"].strip(), "Missing source grounding")
        require(isinstance(c["actions"], list) and c["actions"] and
                all(isinstance(a, str) and a for a in c["actions"]) and
                len(c["actions"]) == len(set(c["actions"])), "Invalid action vocabulary")
    for dimension in ("following", "reflection"):
        require(math.isfinite(sum(c["weight"] for c in r["criteria"] if c["dimension"] == dimension)),
                "Criterion weights overflow")
    edges = set()
    for d in r["dependencies"]:
        fields(d, ("before", "after", "artifact"))
        require(d["before"] in ids and d["after"] in ids and d["before"] != d["after"]
                and type(d["artifact"]) is bool, "Invalid dependency")
        edge = (d["before"], d["after"])
        require(edge not in edges, "Duplicate dependency"); edges.add(edge)
    pending = set(ids)
    while pending:
        ready = {v for v in pending if not any(b == v and a in pending for a, b in edges)}
        require(ready, "Dependency cycle")
        pending -= ready
    return r


def validate_trace(t):
    fields(t, ("id", "family", "events"))
    require(all(isinstance(t[k], str) and t[k] for k in ("id", "family")), "Invalid trace identity")
    require(isinstance(t["events"], list), "Events must be a list")
    ids, last = set(), -1
    for e in t["events"]:
        fields(e, ("id", "seq", "origin", "kind", "status"),
               ("action", "skill_id", "sha256", "produces", "consumes", "text"))
        require(isinstance(e["id"], str) and e["id"] and e["id"] not in ids, "Duplicate/invalid event id")
        ids.add(e["id"])
        require(type(e["seq"]) is int and e["seq"] > last, "Events must have strictly increasing sequence")
        last = e["seq"]
        require(e["origin"] in ("runner", "agent"), "Invalid event origin")
        require(e["kind"] in ("skill_read", "tool_result", "check_result", "submission", "claim"), "Invalid event kind")
        require(e["status"] in ("pass", "fail", "unknown"), "Invalid event status")
        for k in ("produces", "consumes"):
            if k in e:
                require(isinstance(e[k], list) and all(sha(v) for v in e[k]), "Invalid artifact hashes")
        if e["kind"] == "skill_read":
            require(isinstance(e.get("skill_id"), str) and sha(e.get("sha256")), "Invalid skill read")
        if e["kind"] in ("tool_result", "check_result"):
            require(isinstance(e.get("action"), str) and e["action"], "Missing action")
    return t


def evaluate(rubric, trajectory, verifier=None):
    r, t = validate_rubric(rubric), validate_trace(trajectory)
    if verifier is None:
        verifier = {"status": "unavailable"}
    fields(verifier, ("status",))
    require(verifier["status"] in ("pass", "fail", "unavailable"), "Invalid verifier result")
    trusted = [e for e in t["events"] if e["origin"] == "runner" and e["status"] == "pass"]
    submissions = [e["seq"] for e in trusted if e["kind"] == "submission"]
    cutoff = min(submissions) if submissions else math.inf
    visible = [e for e in trusted if e["seq"] < cutoff]
    reads = [e for e in visible if e["kind"] == "skill_read"]
    selected = {e["skill_id"] for e in reads}
    valid = {e["skill_id"] for e in reads if r["skills"].get(e["skill_id"]) == e["sha256"]}
    gold = set(r["gold_skills"])
    selection = 2 * len(valid & gold) / (len(selected) + len(gold)) if gold else float(not selected)
    matches, results, problems = {}, {}, []
    for c in r["criteria"]:
        kinds = ("check_result",) if c["dimension"] == "reflection" else ("tool_result", "check_result")
        matches[c["id"]] = [e for e in visible if e["kind"] in kinds and e.get("action") in c["actions"]]
        results[c["id"]] = {"score": int(bool(matches[c["id"]])),
                               "evidence": [e["id"] for e in matches[c["id"]]],
                               "selected_event": matches[c["id"]][-1]["id"] if matches[c["id"]] else None}
        if not matches[c["id"]]:
            problems.append({"criterion": c["id"], "reason": "No matching successful runner evidence before submission"})
    dimensions = {"selection": selection}
    for dimension in ("following", "reflection"):
        group = [c for c in r["criteria"] if c["dimension"] == dimension]
        dimensions[dimension] = (sum(c["weight"] * results[c["id"]]["score"] for c in group)
                                 / sum(c["weight"] for c in group)) if group else None
    dependencies = []
    for d in r["dependencies"]:
        # Use final successful step instances; an old check cannot validate a later revision.
        pairs = [(a, b) for a in matches[d["before"]][-1:] for b in matches[d["after"]][-1:]
                 if a["seq"] < b["seq"] and (not d["artifact"] or
                 set(a.get("produces", [])) & set(b.get("consumes", [])))]
        dependencies.append({"before": d["before"], "after": d["after"],
                             "score": int(bool(pairs)),
                             "evidence": [pairs[0][0]["id"], pairs[0][1]["id"]] if pairs else []})
    dimensions["composition"] = sum(d["score"] for d in dependencies) / len(dependencies) if dependencies else None
    applicable = {d: v for d, v in dimensions.items() if v is not None}
    meta = sum(WEIGHTS[d] * v for d, v in applicable.items()) / sum(WEIGHTS[d] for d in applicable)
    critical_missing = [c["id"] for c in r["criteria"] if c["critical"] and not results[c["id"]]["score"]]
    eligible = (bool(submissions) and selection == 1 and not critical_missing
                and all(d["score"] for d in dependencies) and meta >= r["threshold"])
    return {"trace_id": t["id"], "rubric_hash": digest(r), "trace_hash": digest(t),
            "dimensions": dimensions, "meta_score": meta, "criteria": results,
            "dependencies": dependencies, "critical_missing": critical_missing,
            "diagnostics": problems, "process_eligible": eligible,
            "verifier": verifier["status"],
            "training_eligible": eligible and verifier["status"] == "pass",
            "trust_boundary": "Runner-event authenticity and action semantics are assumed, not proved"}


def apply_patch(rubric, patch):
    """Only extend one evidence-action alias list; never change the contract."""
    validate_rubric(rubric)
    fields(patch, ("base_hash", "criterion_id", "add_action", "source"))
    require(patch["base_hash"] == digest(rubric), "Stale patch base")
    require(isinstance(patch["source"], str) and patch["source"].strip(), "Missing alias provenance")
    require(isinstance(patch["add_action"], str) and patch["add_action"].strip(), "Invalid action alias")
    candidate = copy.deepcopy(rubric)
    criteria = [c for c in candidate["criteria"] if c["id"] == patch["criterion_id"]]
    require(len(criteria) == 1, "Unknown patch criterion")
    require(patch["add_action"] not in criteria[0]["actions"], "Empty/no-op patch")
    criteria[0]["actions"].append(patch["add_action"])
    candidate["version"] += 1
    return validate_rubric(candidate)


def gate_patch(rubric, patch, calibration, validation, min_gain=.02):
    """Offline binary-label check, NOT the paper's LLM soft objective Q.

    Labels must be adjudicated outside the proposer. The API accepts a frozen
    proposal; it does not isolate the proposer or enforce test-set custody.
    """
    require(positive(min_gain) and min_gain <= 1, "Invalid minimum gain")
    candidate = apply_patch(rubric, patch)
    require(isinstance(calibration, list) and calibration and
            isinstance(validation, list) and validation, "Both splits must be nonempty")
    seen_ids, seen_contents = set(), set()
    for case in calibration + validation:
        fields(case, ("trace", "expected_process_eligible", "label_source"))
        require(type(case["expected_process_eligible"]) is bool, "Label must be boolean")
        require(isinstance(case["label_source"], str) and case["label_source"].strip(), "Missing label provenance")
        validate_trace(case["trace"])
        tid = case["trace"]["id"]
        content = digest(case["trace"]["events"])
        require(tid not in seen_ids and content not in seen_contents, "Duplicate/overlapping trajectories")
        seen_ids.add(tid); seen_contents.add(content)
    rows = []
    for c in validation:
        a = evaluate(rubric, c["trace"])["process_eligible"]
        b = evaluate(candidate, c["trace"])["process_eligible"]
        rows.append({"trace_id": c["trace"]["id"], "expected": c["expected_process_eligible"],
                     "baseline": a, "candidate": b})
    n = len(rows)
    old_accuracy = sum(x["baseline"] == x["expected"] for x in rows) / n
    new_accuracy = sum(x["candidate"] == x["expected"] for x in rows) / n
    new_false_accepts = sum(not x["expected"] and x["candidate"] and not x["baseline"] for x in rows)
    regressions = sum(x["baseline"] == x["expected"] and x["candidate"] != x["expected"] for x in rows)
    gain = new_accuracy - old_accuracy
    accepted = new_false_accepts == 0 and regressions == 0 and gain >= min_gain
    return {"accepted": accepted, "baseline_hash": digest(rubric), "patch_hash": digest(patch),
            "candidate_hash": digest(candidate), "calibration_hash": digest(calibration),
            "validation_hash": digest(validation), "validation_count": n,
            "baseline_accuracy": old_accuracy, "candidate_accuracy": new_accuracy,
            "accuracy_gain_pp": gain * 100, "minimum_gain_pp": min_gain * 100,
            "new_false_accepts": new_false_accepts, "regressions": regressions,
            "candidate_false_accepts": sum(not x["expected"] and x["candidate"] for x in rows),
            "rows": rows, "label_sources": sorted({c["label_source"] for c in validation}),
            "deployment_authorized": False,
            "limitation": "Validation selection only; fresh family-held-out confirmation still required"}


def load(path):
    def unique_pairs(pairs):
        result = {}
        for key, value in pairs:
            require(key not in result, "Duplicate JSON key: " + key)
            result[key] = value
        return result
    def invalid_constant(value):
        raise ValueError("Non-finite JSON constant: " + value)
    return json.loads(Path(path).read_text(), object_pairs_hook=unique_pairs,
                      parse_constant=invalid_constant)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    score = sub.add_parser("score")
    score.add_argument("--rubric", required=True)
    score.add_argument("--trace", required=True)
    score.add_argument("--verifier")
    score.add_argument("--out", required=True)
    gate = sub.add_parser("gate")
    for name in ("rubric", "patch", "calibration", "validation", "out"):
        gate.add_argument("--" + name, required=True)
    args = parser.parse_args()
    try:
        r = load(args.rubric)
        if args.command == "score":
            result = evaluate(r, load(args.trace), load(args.verifier) if args.verifier else None)
        else:
            result = gate_patch(r, load(args.patch), load(args.calibration), load(args.validation))
        # Reports are derived artifacts; never overwrite an input.
        inputs = [v for k, v in vars(args).items() if k not in ("out", "command") and v]
        require(Path(args.out).resolve() not in [Path(p).resolve() for p in inputs], "Output aliases an input")
        Path(args.out).write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
        print(json.dumps({"command": args.command, "output": args.out,
                          "accepted": result.get("accepted"), "meta_score": result.get("meta_score")}))
        return 3 if args.command == "gate" and not result["accepted"] else 0
    except (ValueError, TypeError, KeyError, OSError) as exc:
        parser.exit(2, "Invalid input: " + str(exc) + "\n")


if __name__ == "__main__":
    raise SystemExit(main())
