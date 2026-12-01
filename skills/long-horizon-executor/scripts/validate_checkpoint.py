#!/usr/bin/env python3
"""Validate a long-horizon execution ledger's *structure*, not its factual claims.

Usage: python scripts/validate_checkpoint.py <checkpoint.json>
Exit code 0 means only that the JSON satisfies the internal consistency rules.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

ALLOWED = {"PENDING", "IN_PROGRESS", "VERIFIED_DONE", "BLOCKED", "PROVISIONAL", "CANCELLED"}
CHECKED = {"LOCAL_CHECKED", "EXTERNAL_OBSERVED"}
EVIDENCE_KINDS = CHECKED | {"SOURCE_REPORTED", "UNVERIFIED"}


def nonblank(s: object) -> bool:
    return isinstance(s, str) and bool(s.strip())


def allowed_string(value: object, choices: set[str]) -> bool:
    return isinstance(value, str) and value in choices


def valid_dependencies(task: dict) -> list[str]:
    deps = task.get("depends_on")
    return [dep for dep in deps if nonblank(dep)] if isinstance(deps, list) else []


def load_checkpoint(path: Path) -> object:
    """Decode the shared raw input contract before validation loses key identity."""
    def unique_object(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError(f"duplicate JSON object key {key!r}")
            result[key] = value
        return result

    def reject_constant(value):
        raise ValueError(f"nonstandard JSON constant {value}")

    try:
        return json.loads(path.read_text(encoding="utf-8"),
                          object_pairs_hook=unique_object,
                          parse_constant=reject_constant)
    except RecursionError as exc:
        raise ValueError("JSON nesting exceeds decoder capacity") from exc


def validate(doc: object) -> list[str]:
    err: list[str] = []
    if not isinstance(doc, dict):
        return ["Top-level JSON must be an object"]
    if type(doc.get("schema_version")) is not int or doc["schema_version"] != 1:
        err.append("schema_version must be 1")
    for field in ("project", "goal", "authority", "next_exact_action"):
        if not nonblank(doc.get(field)):
            err.append(f"{field} must be a nonempty string")
    tasks = doc.get("tasks")
    if not isinstance(tasks, list) or not tasks:
        return err + ["tasks must be a nonempty array"]
    task_by_id: dict[str, dict] = {}
    for i, task in enumerate(tasks):
        where = f"tasks[{i}]"
        if not isinstance(task, dict):
            err.append(f"{where} must be an object")
            continue
        task_id = task.get("id")
        if not nonblank(task_id):
            err.append(f"{where}.id must be a nonempty string")
            continue
        if task_id in task_by_id:
            err.append(f"duplicate task id {task_id}")
        task_by_id[task_id] = task
        if not nonblank(task.get("title")):
            err.append(f"task {task_id}: title must be nonempty")
        if not allowed_string(task.get("status"), ALLOWED):
            err.append(f"task {task_id}: invalid status {task.get('status')!r}")
        deps = task.get("depends_on")
        if not isinstance(deps, list) or any(not nonblank(d) for d in deps):
            err.append(f"task {task_id}: depends_on must be an array of nonempty strings")
        elif len(deps) != len(set(deps)):
            err.append(f"task {task_id}: repeated dependency")
        evidence = task.get("evidence", [])
        if not isinstance(evidence, list):
            err.append(f"task {task_id}: evidence must be an array")
            evidence = []
        for j, e in enumerate(evidence):
            if not isinstance(e, dict):
                err.append(f"task {task_id}: evidence[{j}] must be object")
                continue
            if not allowed_string(e.get("kind"), EVIDENCE_KINDS):
                err.append(f"task {task_id}: evidence[{j}] unknown kind")
            if not nonblank(e.get("ref")) or not nonblank(e.get("result")):
                err.append(f"task {task_id}: evidence[{j}] must locate a source and state the observed result")
        if task.get("status") == "VERIFIED_DONE":
            if not nonblank(task.get("acceptance")):
                err.append(f"task {task_id}: verified task lacks acceptance criterion")
            if not any(isinstance(e, dict) and allowed_string(e.get("kind"), CHECKED) and
                       nonblank(e.get("ref")) and nonblank(e.get("result")) for e in evidence):
                err.append(f"task {task_id}: verified task has no located checked evidence")
        if task.get("status") == "BLOCKED" and not nonblank(task.get("notes")):
            err.append(f"task {task_id}: BLOCKED requires an explicit blocker in notes")

    for task_id, task in task_by_id.items():
        # Malformed elements have already been recorded; inspect valid edges only.
        deps = valid_dependencies(task)
        for dep in deps:
            if dep == task_id:
                err.append(f"task {task_id}: self dependency")
            elif dep not in task_by_id:
                err.append(f"task {task_id}: missing dependency {dep}")
            elif task.get("status") == "VERIFIED_DONE" and task_by_id[dep].get("status") != "VERIFIED_DONE":
                err.append(f"task {task_id}: verified but dependency {dep} not verified")
        # An in-progress dependent task can be speculative, but cannot treat the
        # missing prerequisite as complete: flag it for explicit route review.
        if task.get("status") == "IN_PROGRESS":
            unmet = [d for d in deps if d in task_by_id and task_by_id[d].get("status") != "VERIFIED_DONE"]
            if unmet:
                err.append(f"task {task_id}: IN_PROGRESS has unmet dependencies {unmet}; use PROVISIONAL branch")

    # Explicit DFS stack: preserve edge order and back-edge diagnostics without
    # coupling the validity of a graph to Python's recursion depth.
    visited: set[str] = set()
    active: set[str] = set()
    neighbors = {node: [dep for dep in valid_dependencies(task)
                        if dep in task_by_id and dep != node]
                 for node, task in task_by_id.items()}
    for root in task_by_id:
        if root in visited:
            continue
        active.add(root)
        stack = [(root, iter(neighbors[root]))]
        while stack:
            node, children = stack[-1]
            try:
                dep = next(children)
            except StopIteration:
                stack.pop()
                active.remove(node)
                visited.add(node)
                continue
            if dep in active:
                err.append(f"cycle detected at task {dep}")
            elif dep not in visited:
                active.add(dep)
                stack.append((dep, iter(neighbors[dep])))
    return err


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("checkpoint", type=Path)
    args = p.parse_args()
    try:
        data = load_checkpoint(args.checkpoint)
    except (OSError, ValueError) as exc:
        print(f"FAIL: could not load checkpoint: {exc}")
        return 2
    errors = validate(data)
    if errors:
        print(f"FAIL: {len(errors)} issue(s)")
        for e in errors:
            print(f"  - {e}")
        return 1
    print(f"PASS: structurally consistent checkpoint with {len(data['tasks'])} tasks")
    print("NOTE: this does NOT authenticate evidence, existence of referenced files, or successful execution")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
