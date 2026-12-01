#!/usr/bin/env python3
"""Warn about changed numerical/identifier anchors in a supplied rewrite.

Not a semantic equivalence, grammar, or authorship detector.
Usage: python scripts/anchor_check.py original.txt revised.txt
"""
import re
import sys
from pathlib import Path

if len(sys.argv) != 3:
    print("Usage: anchor_check.py ORIGINAL_FILE REVISED_FILE")
    sys.exit(2)
orig = Path(sys.argv[1]).read_text(encoding="utf-8")
new = Path(sys.argv[2]).read_text(encoding="utf-8")
# Numeric quantities (including some attached units) and common technical IDs.
patterns = [
    r"(?<![\w])\d+(?:[.,]\d+)?(?:\s?%|\+)?(?:\s?(?:bar|kg|ms|s|seconds|ثانية|دقيقة))?(?![\w])",
    r"\b[A-Z]{1,8}[-_]?\d+[A-Z0-9-]*\b",
]
anchors = set()
for p in patterns:
    anchors.update(m.group(0) for m in re.finditer(p, orig))
missing = sorted(a for a in anchors if a not in new)
print("Source anchors:", ", ".join(sorted(anchors)) if anchors else "none found")
if missing:
    print("REVIEW REQUIRED; absent literal anchors:", ", ".join(missing))
    sys.exit(1)
print("No missing numeric/ID literals detected; semantic fidelity still requires human review")
