"""Generate or search the public-facing index of admitted Skill sources."""
from __future__ import annotations

import argparse
import ast
import csv
import json
import re
import sys
from collections import defaultdict
from pathlib import Path
from urllib.parse import quote, unquote, urlsplit

import library
import explorer

ROOT = Path(__file__).resolve().parents[1]
INDEX = "catalog/README.md"
GROUPS = {
    "W01": "Cognitive methods",
    "W02": "Cognitive methods",
    "W03": "Scientific discovery and evaluation",
    "W04": "Software engineering",
    "W05": "Professional and creative applications",
    "W06": "Mathematics, science and engineering",
    "W07": "Specialized applications",
}
LINK = re.compile(r'!?\[[^\[\]\n]+\]\(<?([^\s<>]+?)>?(?:\s+["\'][^\n]*?["\'])?\)')
FENCE = re.compile(r"(?ms)^ {0,3}(`{3,}|~{3,})[^\n]*\n.*?^ {0,3}\1[ \t]*$")
PUBLIC_DOCS = (
    "README.md", "CONTRIBUTING.md", "SECURITY.md", "CODE_OF_CONDUCT.md",
    "docs/ARCHITECTURE.md", "docs/INSTALL.md", "docs/WORKFLOW.md",
    "docs/SECURITY.md", "docs/RELEASE.md", "docs/DEMONSTRATIONS.md", INDEX,
)


def rows(root, yaml):
    records = root / "provenance/reconciliation"
    with (records / "WORKFRONT.csv").open(encoding="utf-8", newline="") as stream:
        workfront = {row["name"]: row for row in csv.DictReader(stream)}
    schedule = json.loads((records / "BATCH_SCHEDULE.json").read_text(encoding="utf-8"))
    batches = {batch["id"]: batch["title"] for batch in schedule["batches"]}
    entries = []
    for record in sorted(library.load_catalog(root)["skills"], key=lambda item: item["name"]):
        if record["status"] != "ADMITTED":
            continue
        name = record["name"]
        skill = root / "skills" / name
        source = (skill / "SKILL.md").read_text(encoding="utf-8")
        frontmatter = yaml.safe_load(source.split("---", 2)[1])
        library.need(library.NAME.fullmatch(name) and len(name) <= 64 and frontmatter["name"] == name,
                     f"invalid portable Skill name: {name}")
        description = " ".join(frontmatter["description"].split())
        library.need(description and len(frontmatter["description"]) <= 1024,
                     f"invalid portable Skill description: {name}")
        info = yaml.safe_load((skill / "agents/openai.yaml").read_text(encoding="utf-8"))
        interface = info.get("interface", {})
        for key in ("icon_small", "icon_large"):
            if key in interface:
                icon = library.safe_path(interface[key].removeprefix("./"))
                library.need((skill / icon).is_file(), f"missing {key}: {name}/{icon}")
        row = workfront.get(name, {})
        batch = row.get("batch_id", "") or {
            "technical-diagram-and-arabic-publishing": "W05A",
            "analyse-veille-strategique": "W05C",
            "git-workflow-and-versioning": "W04",
        }.get(name, "")
        files = sorted(record["files"])
        examples = [path for path in files if path.startswith("examples/")]
        examples += [path for path in files if path.endswith(("/examples.md", "/worked-examples.md"))]
        tools = info.get("dependencies", {}).get("tools", [])
        adoption = "Selective install"
        if row.get("status") == "EXCLUDED_OWNER_SCOPE":
            adoption = "Source only (owner scope)"
        if record.get("redistribution_hold"):
            adoption = "Source only (redistribution hold)"
        entries.append({
            "name": name,
            "title": " ".join(str(interface.get("display_name") or name.replace("-", " ").title()).split()),
            "batch": batch,
            "directories": sorted({path.split("/")[0] for path in files}),
            "description": description,
            "version": record.get("version") or "Unspecified",
            "group": GROUPS.get(batch[:3], "Additional library Skills"),
            "topic": batches.get(batch, "Source-admitted Skills outside the baseline schedule"),
            "adoption": adoption,
            "reconciliation": row.get("status") == "RECONCILED_MERGED",
            "examples": examples,
            "prompt": interface.get("default_prompt", ""),
            "scripts": any(path.startswith("scripts/") for path in files),
            "dependencies": [
                path for path in files
                if Path(path).name in {"requirements.txt", "pyproject.toml", "package.json"}
            ],
            "observed_imports": external_imports(skill, files),
            "tools": [tool["value"] for tool in tools],
            "implicit": info.get("policy", {}).get("allow_implicit_invocation", True),
        })
    return explorer.enrich(entries)


def external_imports(skill, files):
    # Record import names for discovery only. An import can be optional or use a
    # different distribution name, so this is not an installation manifest.
    modules = set()
    local = {Path(path).stem for path in files if path.endswith(".py")}
    local.update(part for path in files for part in Path(path).parts[:-1])
    for path in files:
        if not path.startswith("scripts/") or not path.endswith(".py") or Path(path).name.startswith("test_"):
            continue
        for node in ast.walk(ast.parse((skill / path).read_text(encoding="utf-8"))):
            if isinstance(node, ast.Import):
                modules.update(alias.name.split(".")[0] for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
                modules.add(node.module.split(".")[0])
    return sorted(modules - local - sys.stdlib_module_names)


def cell(value):
    return str(value).replace("|", r"\|").replace("\n", " ")


def render(entries):
    lines = [
        "# Skill catalog", "",
        "<!-- Generated by python -B tools/catalog.py generate. -->", "",
        f"**{len(entries)} admitted Skill trees.** Search this page by name, topic or task, or use the",
        "[command-line search](../docs/INSTALL.md#find-a-skill). The descriptions are the activation",
        "guidance from each `SKILL.md`. Click the Skill for its procedure, nontriggers and limits.", "",
        "Versions are source labels. **Reconciled** records a repository merge in the baseline",
        "workfront. **Admitted** records a source tree. A maturity or efficacy rating requires",
        "separate evidence. Individual Skills may contain experimental or legacy references.", "",
        "All entries use the Agent Skills directory format. OpenAI invocation policy is shown when",
        "it requires explicit selection. Use the [platform guide](../docs/INSTALL.md) to check",
        "availability. Script imports are clues about optional runtimes, not dependency pins.",
        "Where a Skill has no example or starter prompt, begin with its activation guidance.", "",
    ]
    groups = defaultdict(lambda: defaultdict(list))
    for entry in entries:
        groups[entry["category"]][entry["topic"]].append(entry)
    lines.extend(f"- [{group}](#{re.sub(r'[^a-z0-9 -]', '', group.lower()).replace(' ', '-')})"
                 for group in sorted(groups))
    for group, topics in sorted(groups.items()):
        lines.extend(("", f"## {group}"))
        for topic, members in sorted(topics.items()):
            lines.extend(("", f"### {topic}", "",
                          "| Skill | When to use it | Status | Resources and dependencies |",
                          "| --- | --- | --- | --- |"))
            for entry in members:
                name = entry["name"]
                base = f"../skills/{name}"
                status = ["Reconciled" if entry["reconciliation"] else "Admitted", entry["version"]]
                if entry["adoption"].startswith("Source only"):
                    status.append(entry["adoption"])
                if not entry["implicit"]:
                    status.append("Explicit selection (OpenAI)")
                resources = []
                if entry["examples"]:
                    example = entry["examples"][0]
                    resources.append(f"[Example]({base}/{quote(example)})")
                    if len(entry["examples"]) > 1 and example.startswith("examples/"):
                        resources.append(f"[More examples]({base}/examples)")
                if entry["prompt"]:
                    resources.append(f"[Starter prompt]({base}/agents/openai.yaml)")
                if entry["scripts"]:
                    resources.append(f"[Scripts]({base}/scripts)")
                resources.extend(f"[{Path(path).name}]({base}/{quote(path)})"
                                 for path in entry["dependencies"])
                resources.extend(f"`{name}`" for name in entry["tools"] + entry["observed_imports"])
                lines.append("| " + " | ".join(map(cell, (
                    f"[{entry['title']}]({base}/README.md) · [SKILL.md]({base}/SKILL.md)", entry["description"], " · ".join(status),
                    ", ".join(resources) or "See Skill instructions",
                ))) + " |")
    return "\n".join(lines) + "\n"


def check_links(root, entries):
    paths = [root / path for path in PUBLIC_DOCS]
    paths.extend(path for entry in entries
                 for path in (root / "skills" / entry["name"]).rglob("*.md"))
    problems = []
    for path in paths:
        source = FENCE.sub("", path.read_text(encoding="utf-8"))
        for target in LINK.findall(source):
            url = urlsplit(target)
            if url.scheme or url.netloc or not url.path or url.path.startswith("/"):
                continue
            # File links use a path or a suffix. This also skips mathematical
            # expressions such as H[i,q](t) in legacy reference prose.
            rel = unquote(url.path)
            if "/" not in rel and not Path(rel).suffix:
                continue
            destination = (path.parent / rel).resolve()
            if not destination.is_relative_to(root) or not destination.exists():
                problems.append(f"{path.relative_to(root)}: {target}")
    library.need(not problems, "broken relative file links:\n" + "\n".join(problems))
    return len(paths)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("generate", help="regenerate catalog/README.md")
    commands.add_parser("check", help="check the generated index, metadata and relative file links")
    search = commands.add_parser("search", help="search names, topics, triggers and resources")
    search.add_argument("query", nargs="+")
    search.add_argument("--json", action="store_true", help="return matching metadata as JSON")
    args = parser.parse_args()
    try:
        import yaml
    except ImportError:
        parser.exit(2, "Install the catalog dependency with: python -m pip install -r tools/requirements.txt\n")
    try:
        entries = rows(ROOT, yaml)
        index = ROOT / INDEX
        if args.command == "generate":
            explorer.synchronize(ROOT, entries, write=True)
            index.write_text(render(entries), encoding="utf-8", newline="\n")
        elif args.command == "check":
            explorer.synchronize(ROOT, entries, write=False)
            library.need(index.read_text(encoding="utf-8") == render(entries),
                         "catalog is stale; run python -B tools/catalog.py generate")
            count = check_links(ROOT, entries)
            print(f"{len(entries)} catalog entries and relative file links in {count} Markdown files checked")
        else:
            terms = [term.casefold() for term in " ".join(args.query).split()]
            hits = [entry for entry in entries
                    if all(term in json.dumps(entry, ensure_ascii=False).casefold() for term in terms)]
            if args.json:
                print(json.dumps(hits, ensure_ascii=False, indent=2))
            else:
                for entry in hits:
                    print(f"{entry['name']} [{entry['topic']}]\n  {entry['description']}")
    except (OSError, ValueError, KeyError, SyntaxError, TypeError, yaml.YAMLError) as error:
        parser.exit(2, f"ERROR: {error}\n")


if __name__ == "__main__":
    main()
