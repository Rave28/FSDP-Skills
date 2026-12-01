#!/usr/bin/env python3
"""Read-only, local interpreter metadata lookup; not host tool discovery."""
import argparse
import json
from importlib import metadata
import re
import shutil
import sys

NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.+-]{0,127}\Z", re.ASCII)


def safe_name(value):
    if not isinstance(value, str) or not NAME.fullmatch(value):
        raise ValueError("Use a bare distribution or command name, not a path or arguments")
    return value


def canonical(name):
    return re.sub(r"[-_.]+", "-", name).lower()


def inventory(distributions=(), commands=(), all_distributions=False):
    requested = sorted({canonical(safe_name(n)) for n in distributions})
    commands = sorted({safe_name(n) for n in commands})
    observed = {}
    errors = 0
    if requested or all_distributions:
        try:
            for item in metadata.distributions():
                try:
                    name = safe_name(item.metadata["Name"])
                    key = canonical(name)
                    if all_distributions or key in requested:
                        # Only expose ordinary bounded version strings; metadata is data.
                        version = item.version
                        if not isinstance(version, str) or not NAME.fullmatch(version):
                            raise ValueError("Unsupported version metadata")
                        observed.setdefault(key, set()).add(version)
                except Exception:
                    errors += 1
        except Exception:
            errors += 1
    rows = []
    keys = sorted(set(requested) | set(observed))
    for name in keys:
        versions = sorted(observed.get(name, set()))
        if versions:
            status = "MULTIPLE_METADATA_VERSIONS" if len(versions) > 1 else "METADATA_FOUND"
        else:
            status = "ENUMERATION_INCOMPLETE" if errors else "NOT_FOUND_IN_METADATA"
        rows.append({"distribution": name, "status": status, "versions": versions})
    command_rows = []
    for command in commands:
        try:
            found = shutil.which(command) is not None
            status = "PATH_LOOKUP_FOUND" if found else "NOT_FOUND_ON_PATH"
        except (OSError, ValueError):
            status = "LOOKUP_UNRESOLVED"
        command_rows.append({"command": command, "status": status})
    return {
        "scope": "current Python process and its command search path only",
        "python_version": ".".join(map(str, sys.version_info[:3])),
        "distribution_enumeration": ("NOT_REQUESTED" if not (requested or all_distributions)
                                     else "INCOMPLETE" if errors else "COMPLETED"),
        "metadata_errors": errors,
        "all_distributions_requested": bool(all_distributions),
        "distributions": rows,
        "commands": command_rows,
        "limits": [
            "Metadata is not import success or API compatibility.",
            "PATH lookup is not execution or permission evidence.",
            "This tool does not discover host actions, remote accounts, or credentials.",
        ],
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--distribution", action="append", default=[])
    parser.add_argument("--command", action="append", default=[])
    parser.add_argument("--all-distributions", action="store_true")
    args = parser.parse_args(argv)
    try:
        result = inventory(args.distribution, args.command, args.all_distributions)
    except ValueError as error:
        parser.error(str(error))
    print(json.dumps(result, indent=2, ensure_ascii=True))


if __name__ == "__main__":
    main()
