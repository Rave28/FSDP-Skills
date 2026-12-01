#!/usr/bin/env python3
"""Deterministic structural/sanity validation for Human Writing Craft.

This does NOT grade writing quality or prove scientific claims.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
entry = ROOT / "SKILL.md"
text = entry.read_text(encoding="utf-8")
errors = []
if not text.startswith("---\n"):
    errors.append("missing YAML frontmatter start")
parts = text.split("---\n", 2)
if len(parts) < 3:
    errors.append("missing frontmatter close")
header = parts[1] if len(parts) > 1 else ""
if not re.search(r"(?m)^name:\s*human-writing-craft\s*$", header):
    errors.append("wrong or missing name")
if not re.search(r"(?m)^description:\s*\S", header):
    errors.append("missing nonempty trigger description")
if len(header) > 1200:
    errors.append("frontmatter too long; risk retrieval quality")
if not (ROOT / "agents" / "openai.yaml").is_file():
    errors.append("missing UI metadata")
refs = set(re.findall(r"references/[\w-]+\.md", text))
for ref in refs:
    if not (ROOT / ref).is_file():
        errors.append(f"dangling reference {ref}")
fixtures_path = ROOT / "evals" / "regression_cases.json"
try:
    fixtures = json.loads(fixtures_path.read_text(encoding="utf-8"))
except Exception as e:
    errors.append(f"fixtures invalid: {e}")
    fixtures = []
seen = set()
for case in fixtures:
    for needed in ("id", "language", "genre", "mode", "input", "anchors", "fail_if"):
        if needed not in case:
            errors.append(f"{case.get('id','?')}: missing {needed}")
    cid = case.get("id")
    if cid in seen:
        errors.append(f"duplicate case {cid}")
    seen.add(cid)
    if case.get("mode") not in ("edit", "deliver", "coach", "audit", "localize"):
        errors.append(f"unsupported mode in {cid}")
if len(fixtures) < 20:
    errors.append("regression coverage under 20 cases")
if not {c.get("language") for c in fixtures} >= {"en", "ar", "fr"}:
    errors.append("missing one of en/ar/fr")
for path in ("references/research-evidence-ledger.md", "references/evaluation-protocol.md"):
    if not (ROOT / path).is_file():
        errors.append(f"missing {path}")
if errors:
    for error in errors:
        print("FAIL:", error)
    sys.exit(1)
print("STATIC_VALIDATED: entrypoint, references, metadata,", len(fixtures), "fixtures;", len(refs), "references linked")
print("Limitation: no generated responses assessed and no causal performance effect established")
