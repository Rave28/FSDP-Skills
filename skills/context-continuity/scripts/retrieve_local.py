#!/usr/bin/env python3
"""Search only an explicitly curated, authorized local source manifest.
No network, crawling, automatic reference following, source modification or execution.
"""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path, PurePosixPath
import stat
import sys
import unicodedata
import zipfile

ACCESS = {"LOCAL_TEXT", "LOCAL_ZIP_MEMBER", "EXCERPT", "METADATA_ONLY", "DENIED", "UNAVAILABLE"}
TEXT_EXT = {".txt", ".md", ".csv", ".tsv", ".json", ".jsonl", ".py", ".yaml", ".yml", ".tex", ".xml", ".html", ".toml", ".log", ".rst"}


def normalize(value):
    text = unicodedata.normalize("NFKD", value.casefold())
    text = "".join(c for c in text if not unicodedata.combining(c))
    return " ".join(text.replace("\u0649", "\u064a").replace("\u0640", "").split())


def nonblank(value):
    return isinstance(value, str) and bool(value.strip())


def validate(manifest):
    if not isinstance(manifest, dict) or type(manifest.get("schema_version")) is not int or manifest["schema_version"] != 1:
        raise ValueError("expected manifest schema_version 1")
    project, records = manifest.get("project_id"), manifest.get("records")
    if not nonblank(project) or not isinstance(records, list):
        raise ValueError("project_id and records are required")
    ids = set()
    for record in records:
        if not isinstance(record, dict) or any(not nonblank(record.get(k)) for k in ("id", "project_id", "title", "surface", "locator", "access")):
            raise ValueError("each record requires nonblank id, project_id, title, surface, locator, access")
        if record["project_id"] != project:
            raise ValueError("mixed project scope")
        if record["id"] in ids:
            raise ValueError("duplicate source ID")
        ids.add(record["id"])
        if record["access"] not in ACCESS:
            raise ValueError("unsupported access declaration")
        if record["access"] in {"LOCAL_TEXT", "LOCAL_ZIP_MEMBER"} and not nonblank(record.get("path")):
            raise ValueError("local source requires a relative path")
        if record["access"] == "LOCAL_ZIP_MEMBER" and not nonblank(record.get("member")):
            raise ValueError("ZIP member name is required")
        if record["access"] == "EXCERPT" and not isinstance(record.get("text"), str):
            raise ValueError("excerpt text required")
        if record.get("expected_sha256") is not None:
            h = record["expected_sha256"]
            if record["access"] not in {"LOCAL_TEXT", "LOCAL_ZIP_MEMBER"} or not isinstance(h, str) or len(h) != 64 or any(c not in "0123456789abcdefABCDEF" for c in h):
                raise ValueError("expected_sha256 must identify exact local bytes")
        if record.get("revision") is not None and not nonblank(record["revision"]):
            raise ValueError("revision must be a nonblank string or null")
        if not isinstance(record.get("related_ids", []), list) or any(not nonblank(x) for x in record.get("related_ids", [])):
            raise ValueError("related_ids must be a list of source IDs")
    if any(x not in ids for r in records for x in r.get("related_ids", [])):
        raise ValueError("unknown related source ID; add an explicit scoped record first")
    return records


class Skip(Exception):
    def __init__(self, status, reason):
        self.status, self.reason = status, reason


class Budget:
    def __init__(self, per_source, total, archive):
        if min(per_source, total, archive) <= 0:
            raise ValueError("positive read limits required")
        self.per_source, self.remaining, self.archive = per_source, total, archive
        self.reserved = 0

    def reserve(self, size):
        if size < 0 or size > self.per_source or size + 1 > self.remaining:
            raise Skip("SKIPPED_LIMIT", "content-read budget")
        # Include one byte for a bounded size-change check; reservation is conservative.
        self.remaining -= size + 1
        self.reserved += size + 1


def local_path(root, value):
    p = Path(value)
    if p.is_absolute() or ".." in p.parts:
        raise Skip("REJECTED_PATH", "path must be relative without parent traversal")
    p = (root / p).resolve(strict=True)
    if not p.is_relative_to(root):
        raise Skip("REJECTED_PATH", "resolved path outside selected root")
    if not p.is_file():
        raise Skip("REJECTED_PATH", "not a regular file")
    return p


def read_exact(stream, size):
    data = stream.read(size + 1)
    if len(data) != size:
        raise Skip("READ_ERROR", "size changed or incomplete read")
    return data


def open_source(r, root, budget):
    access = r["access"]
    if access in {"DENIED", "UNAVAILABLE", "METADATA_ONLY"}:
        return access, None, None, "no content read"
    if access == "EXCERPT":
        budget.reserve(len(r["text"].encode("utf-8")))
        return "EXCERPT_ONLY", r["text"], None, None
    p = local_path(root, r["path"])
    if access == "LOCAL_TEXT":
        if p.suffix.lower() not in TEXT_EXT:
            raise Skip("UNSUPPORTED_FORMAT", "use an authorized format reader")
        size = p.stat().st_size
        budget.reserve(size)
        with p.open("rb") as f:
            data = read_exact(f, size)
    else:
        member = r["member"]
        mp = PurePosixPath(member)
        if p.suffix.lower() != ".zip" or mp.is_absolute() or ".." in mp.parts or "\\" in member or ":" in member or "\x00" in member:
            raise Skip("REJECTED_PATH", "unsafe or unsupported ZIP member path")
        if mp.suffix.lower() not in TEXT_EXT:
            raise Skip("UNSUPPORTED_FORMAT", "only explicitly selected text members; no nested ZIP")
        if p.stat().st_size > budget.archive:
            raise Skip("SKIPPED_LIMIT", "ZIP container size limit")
        with zipfile.ZipFile(p) as archive:
            matches = [i for i in archive.infolist() if i.filename == member]
            if len(matches) != 1:
                raise Skip("AMBIGUOUS_MEMBER" if matches else "UNAVAILABLE", "member must occur exactly once")
            info = matches[0]
            mode = (info.external_attr >> 16) & 0xFFFF
            if info.is_dir() or stat.S_ISLNK(mode) or (info.flag_bits & 1):
                raise Skip("UNSUPPORTED_FORMAT", "directory, symlink or encrypted member")
            budget.reserve(info.file_size)
            with archive.open(info) as f:
                data = read_exact(f, info.file_size)
    digest = hashlib.sha256(data).hexdigest()
    if r.get("expected_sha256") and r["expected_sha256"].lower() != digest:
        return "IDENTITY_MISMATCH", None, digest, "observed bytes differ from expected identity"
    if b"\x00" in data:
        return "UNSUPPORTED_FORMAT", None, digest, "NUL bytes in purported text"
    try:
        text = data.decode("utf-8-sig")
    except UnicodeError:
        return "UNSUPPORTED_FORMAT", None, digest, "not UTF-8 text"
    return "LOCAL_BYTES_OBSERVED", text, digest, None


def search(manifest, root, groups, *, partial=False, offset=0, limit=20,
           max_bytes=2*1024**2, total_bytes=16*1024**2, max_archive=64*1024**2):
    records = validate(manifest)
    if offset < 0 or limit <= 0:
        raise ValueError("invalid result pagination")
    if not groups or any(not g or any(not nonblank(x) or not normalize(x) for x in g) for g in groups):
        raise ValueError("each query group requires nonempty alternatives")
    root = Path(root).resolve(strict=True)
    if not root.is_dir():
        raise ValueError("selected root must be a directory")
    norm = [[normalize(x) for x in g] for g in groups]
    budget = Budget(max_bytes, total_bytes, max_archive)
    observations, hits, duplicate_map = [], [], defaultdict(list)
    for r in records:
        try:
            status, body, digest, reason = open_source(r, root, budget)
        except Skip as e:
            status, body, digest, reason = e.status, None, None, e.reason
        except FileNotFoundError:
            status, body, digest, reason = "UNAVAILABLE", None, None, "selected local source not found"
        except PermissionError:
            status, body, digest, reason = "DENIED", None, None, "local permission denied"
        except (OSError, RuntimeError, ValueError, zipfile.BadZipFile, NotImplementedError, EOFError) as e:
            status, body, digest, reason = "READ_ERROR", None, None, type(e).__name__
        row = {k: r[k] for k in ("id", "project_id", "title", "surface", "locator", "access")}
        row.update(revision=r.get("revision"), observed_access=status, observed_local_sha256=digest, reason=reason,
                   related_ids=r.get("related_ids", []))
        if digest is not None:
            duplicate_map[digest].append(r["id"])
        observations.append(row)
        metadata = normalize(" ".join(str(r[k]) for k in ("id", "title", "locator")))
        content = normalize(body or "")
        meta_groups = [i for i, g in enumerate(norm) if any(x in metadata for x in g)]
        body_groups = [i for i, g in enumerate(norm) if any(x in content for x in g)]
        matched = sorted(set(meta_groups) | set(body_groups))
        if not matched:
            continue
        full = len(matched) == len(groups)
        snippets = []
        if body is not None:
            for line_no, line in enumerate(body.splitlines(), 1):
                nl = normalize(line)
                if any(x in nl for g in norm for x in g):
                    snippets.append({"line_in_supplied_text": line_no, "text": line[:400], "truncated": len(line)>400})
                    if len(snippets) == 5:
                        break
        exact = any(t == r["id"] or t == r["locator"] for g in groups for t in g)
        hits.append(dict(row, match_class="FULL_LEXICAL" if full else "PARTIAL_LEXICAL",
                         exact_id_or_locator=exact, metadata_groups=meta_groups, content_groups=body_groups,
                         matched_groups=matched, snippets=snippets))
    hits.sort(key=lambda x: (-len(x["matched_groups"]), -int(x["exact_id_or_locator"]), -len(x["content_groups"]), x["id"]))
    full_count = sum(x["match_class"]=="FULL_LEXICAL" for x in hits)
    selected = hits if partial else [x for x in hits if x["match_class"]=="FULL_LEXICAL"]
    return {"schema_version": 1, "project_id": manifest["project_id"], "declared_manifest_coverage": manifest.get("coverage"),
            "coverage_scope": "EXPLICIT_MANIFEST_ONLY; wider corpus coverage not established", "manifest_records":len(records),
            "access_counts":dict(Counter(r["observed_access"] for r in observations)), "observations":observations,
            "read_bytes_reserved":budget.reserved, "query_groups":groups, "match_semantics":"OR within groups; AND across groups; lexical leads only",
            "full_hit_count":full_count, "partial_hit_count":len(hits)-full_count,
            "duplicate_local_byte_groups":[{"sha256":h,"source_ids":ids} for h,ids in duplicate_map.items() if len(ids)>1],
            "hits":selected[offset:offset+limit], "next_offset": offset+limit if offset+limit<len(selected) else None}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--manifest", required=True, type=Path)
    p.add_argument("--root", required=True, type=Path)
    p.add_argument("--group", action="append", required=True, help="OR alternatives separated by |; repeat for AND groups")
    p.add_argument("--partial", action="store_true")
    p.add_argument("--offset", type=int, default=0)
    p.add_argument("--limit", type=int, default=20)
    p.add_argument("--max-bytes", type=int, default=2*1024**2)
    p.add_argument("--total-bytes", type=int, default=16*1024**2)
    p.add_argument("--max-archive", type=int, default=64*1024**2)
    a = p.parse_args()
    try:
        manifest = json.loads(a.manifest.read_text(encoding="utf-8-sig"))
        result = search(manifest, a.root, [[s.strip() for s in g.split("|")] for g in a.group],
                        partial=a.partial, offset=a.offset, limit=a.limit, max_bytes=a.max_bytes,
                        total_bytes=a.total_bytes, max_archive=a.max_archive)
    except (OSError, ValueError, TypeError) as e:
        print(f"Input error: {e}", file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
