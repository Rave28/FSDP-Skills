#!/usr/bin/env python3
"""Offline helper: measure explicit transcript text, seal/verify selected local files.
No platform telemetry, network calls, or transcript discovery. Python 3.10+.
"""
import argparse
import hashlib
import json
import math
import os
from pathlib import Path, PureWindowsPath
import re
import sys

FORMAT = "conversation-continuity-manifest-v1"


def positive_ratio(value):
    ratio = float(value)
    if not math.isfinite(ratio) or ratio <= 0:
        raise ValueError("chars-per-token must be finite and positive")
    return ratio


def measure(path, coverage, ratio=None):
    path = Path(path)
    if not path.is_file():
        raise ValueError(f"not a regular file: {path}")
    raw = path.read_bytes()
    text = raw.decode("utf-8", errors="strict")
    out = {
        "file": str(path), "coverage_declared_not_verified": coverage,
        "utf8_bytes": len(raw), "unicode_code_points": len(text),
        "whitespace_separated_words": len(text.split()),
        "sha256": hashlib.sha256(raw).hexdigest(),
        "remaining_chat_capacity": "UNKNOWN",
    }
    if ratio is not None:
        ratio = positive_ratio(ratio)
        estimate = len(text) / ratio
        if not math.isfinite(estimate):
            raise ValueError("estimate overflow; choose a reasonable positive ratio")
        out["heuristic_token_estimate"] = {
            "estimate": round(estimate), "assumed_chars_per_token": ratio,
            "warning": "Arithmetic heuristic only; not tokenization, a bound, active context size, or remaining capacity.",
        }
    return out


def safe_root(root):
    root = Path(root)
    # Reject symlinks in the root or its ancestors rather than silently redirect.
    absolute = Path(os.path.abspath(root))
    if any(p.is_symlink() for p in (absolute, *absolute.parents)):
        raise ValueError("symbolic link in root path")
    if not absolute.is_dir():
        raise ValueError(f"not a directory: {absolute}")
    return absolute


def local_path(root, name):
    # Portable canonical relative paths, one spelling per member.
    if not isinstance(name, str) or not name or "\\" in name or "\x00" in name:
        raise ValueError(f"invalid relative path: {name!r}")
    parts = name.split("/")
    if any(p in ("", ".", "..") for p in parts) or PureWindowsPath(name).drive:
        raise ValueError(f"noncanonical or nonrelative path: {name!r}")
    path = root
    for part in parts:
        path = path / part
        if path.is_symlink():
            raise ValueError(f"symbolic link not permitted: {name}")
    if not path.is_relative_to(root):
        raise ValueError(f"path escapes root: {name}")
    return path


def fingerprint(path):
    if not path.is_file():
        raise ValueError(f"missing or nonregular file: {path}")
    h = hashlib.sha256()
    total = 0
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
            total += len(block)
    return {"bytes": total, "sha256": h.hexdigest()}


def seal(root, names, manifest="MANIFEST.json"):
    root = safe_root(root)
    dest = local_path(root, manifest)
    if not names or len(set(names)) != len(names) or manifest in names:
        raise ValueError("list nonempty distinct files; exclude the manifest itself")
    if dest.exists():
        raise FileExistsError(f"manifest already exists: {dest}")
    entries = [{"path": name, **fingerprint(local_path(root, name))} for name in sorted(names)]
    record = {"format": FORMAT, "scope": "selected files only; not authenticity or completeness", "files": entries}
    with dest.open("x", encoding="utf-8", newline="\n") as f:
        json.dump(record, f, indent=2, ensure_ascii=False)
        f.write("\n")
    return {"manifest": str(dest), "files_sealed": len(entries), "manifest_sha256": fingerprint(dest)["sha256"]}


def unique_object(pairs):
    obj = {}
    for k, v in pairs:
        if k in obj:
            raise ValueError(f"duplicate JSON key: {k}")
        obj[k] = v
    return obj


def verify(root, manifest="MANIFEST.json"):
    root = safe_root(root)
    dest = local_path(root, manifest)
    if not dest.is_file():
        raise ValueError(f"missing or nonregular manifest: {dest}")
    record = json.loads(dest.read_text(encoding="utf-8"), object_pairs_hook=unique_object)
    if not isinstance(record, dict) or record.get("format") != FORMAT:
        raise ValueError("unsupported manifest format")
    entries = record.get("files")
    if not isinstance(entries, list) or not entries:
        raise ValueError("manifest requires a nonempty files array")
    seen = set()
    for entry in entries:
        if not isinstance(entry, dict) or set(entry) != {"path", "bytes", "sha256"}:
            raise ValueError("invalid manifest entry fields")
        name = entry["path"]
        if not isinstance(name, str) or name in seen or name == manifest:
            raise ValueError("invalid, duplicate or self-referential manifest member")
        seen.add(name)
        if type(entry["bytes"]) is not int or entry["bytes"] < 0:
            raise ValueError("invalid byte count")
        if not isinstance(entry["sha256"], str) or not re.fullmatch(r"[0-9a-f]{64}", entry["sha256"]):
            raise ValueError("invalid SHA-256")
    results = []
    for entry in entries:
        name = entry["path"]
        try:
            actual = fingerprint(local_path(root, name))
            matched = actual == {k: entry[k] for k in ("bytes", "sha256")}
            results.append({"path": name, "status": "MATCH" if matched else "MISMATCH", "observed": actual})
        except (OSError, ValueError) as exc:
            results.append({"path": name, "status": "UNREADABLE_OR_INVALID", "error": str(exc)})
    ok = all(r["status"] == "MATCH" for r in results)
    return {
        "status": "BYTE_MATCH" if ok else "FAIL",
        "manifest": str(dest), "manifest_sha256": fingerprint(dest)["sha256"],
        "files_checked": len(results), "files_matched": sum(r["status"] == "MATCH" for r in results),
        "results": results,
        "scope": "listed local bytes only; not completeness, authenticity, semantic correctness, or cross-session access",
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("measure")
    p.add_argument("file")
    p.add_argument("--coverage", required=True, choices=["excerpt", "partial", "exported-transcript", "unknown"])
    p.add_argument("--chars-per-token", type=float)
    p = sub.add_parser("seal")
    p.add_argument("root")
    p.add_argument("files", nargs="+")
    p.add_argument("--manifest", default="MANIFEST.json")
    p = sub.add_parser("verify")
    p.add_argument("root")
    p.add_argument("--manifest", default="MANIFEST.json")
    args = parser.parse_args(argv)
    try:
        if args.command == "measure":
            result = measure(args.file, args.coverage, args.chars_per_token)
        elif args.command == "seal":
            result = seal(args.root, args.files, args.manifest)
        else:
            result = verify(args.root, args.manifest)
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return 1 if result.get("status") == "FAIL" else 0
    except (OSError, ValueError, OverflowError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
