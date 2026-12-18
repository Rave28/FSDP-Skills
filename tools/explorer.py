"""Render the README directory, Skill guides and portable Explorer index."""
import json
import re
from collections import Counter
from html import escape
from pathlib import Path

import library

SECTIONS = {
    "W01": "Knowledge and continuity",
    "W02": "Knowledge and continuity",
    "W02E": "Agent reasoning and execution",
    "W02F": "Agent reasoning and execution",
    "W03": "Scientific discovery",
    "W04": "Software engineering",
    "W05": "Professional applications",
    "W05A": "Learning and communication",
    "W05C": "Business and strategy",
    "W05D": "Culture and creative practice",
    "W06": "Engineering and systems",
    "W06A": "Mathematics and formal reasoning",
    "W06B": "Mathematics and formal reasoning",
    "W06C": "Statistics and inference",
    "W06E": "Physics and scientific modeling",
    "W06G": "Optimization and decisions",
    "W06J": "Scientific discovery",
    "W06K": "Optimization and decisions",
    "W06L": "Statistics and inference",
}
START = "<!-- BEGIN GENERATED SKILL DIRECTORY -->"
END = "<!-- END GENERATED SKILL DIRECTORY -->"
GUIDE = "<!-- BEGIN GENERATED SKILL GUIDE -->"
GUIDE_END = "<!-- END GENERATED SKILL GUIDE -->"
REPO = "https://github.com/Rave28/FSDP-Skills"
MAIN = f"{REPO}/blob/main"
STOP = set("about across actual also and are based before between case can check could data does each for from have how into its may method must not only outcome other output over should skill some task than that the their them then these they this through under use using when where which while will with work would your".split())


def words(value):
    return set(re.findall(r"[a-z][a-z0-9]{3,}", value.lower())) - STOP


def enrich(entries):
    forms = {entry["name"]: words(entry["name"] + " " + entry["description"]) for entry in entries}
    frequency = Counter(word for form in forms.values() for word in form)
    for entry in entries:
        name = entry["name"]
        batch = entry.pop("batch")
        entry["category"] = SECTIONS.get(batch[:4], SECTIONS.get(batch[:3], entry["group"]))
        candidates = forms[name]
        keywords = [word for word in candidates if 2 <= frequency[word] <= 30]
        entry["tags"] = sorted(keywords, key=lambda word: (word not in words(name), frequency[word], word))[:4]
    for entry in entries:
        name = entry["name"]

        def priority(other):
            shared = forms[name] & forms[other["name"]]
            weight = sum(1 / frequency[word] for word in sorted(shared))
            return (-(entry["category"] == other["category"]) - weight, other["name"])

        entry["related"] = [other["name"] for other in sorted(entries, key=priority)
                            if other["name"] != name][:3]
    return entries


def section(original, start, end, body):
    block = f"{start}\n{body.rstrip()}\n{end}"
    if start not in original:
        return (original.rstrip() + "\n\n" + block + "\n") if original.strip() else block + "\n"
    before, remainder = original.split(start, 1)
    _, after = remainder.split(end, 1)
    return before + block + after


def anchor(title):
    return re.sub(r"[^a-z0-9 -]", "", title.lower()).replace(" ", "-")


def directory(entries):
    groups = sorted({entry["category"] for entry in entries})
    lines = [f"**{len(entries)} Skills across {len(groups)} categories.**", "",
             " · ".join(f"[{group}](#{anchor(group)})" for group in groups)]
    for group in groups:
        members = [entry for entry in entries if entry["category"] == group]
        label = "Skill" if len(members) == 1 else "Skills"
        lines += ["", f"### {group}", "", "<details>", f"<summary>Browse {len(members)} {label}</summary>", ""]
        for entry in members:
            name = entry["name"]
            status = "Reconciled source" if entry["reconciliation"] else "Admitted source"
            if entry["adoption"] != "Selective install":
                status += " · **" + entry["adoption"] + "**"
            desc = re.split(r"(?<=[.!?]) (?=[A-Z])", entry["description"], maxsplit=1)[0]
            lines.append(f"- **[{entry['title']}](skills/{name}/README.md)** — {desc} "
                         f"[SKILL.md](skills/{name}/SKILL.md) · {status}")
        lines += ["", "[Back to categories](#all-skills)", "", "</details>"]
    return "\n".join(lines)


def guide(entry, by_name):
    status = "Reconciled source" if entry["reconciliation"] else "Admitted source"
    lines = [f"**{entry['category']}** · {entry['version']} · {status}", "",
             f"[Read the Skill instructions](SKILL.md) · [Browse all Skills]({MAIN}/README.md#all-skills)", "",
             "## Use and scope", "", entry["description"], "",
             "Use the [Skill instructions](SKILL.md) for the task-specific procedure, applicability,"
             " expected deliverables and limitations.", ""]
    if entry["prompt"]:
        lines += ["## Example prompt", "", "> " + " ".join(entry["prompt"].split()), ""]
    lines += ["## Installation and evidence", ""]
    if entry["adoption"] == "Selective install":
        lines += [f"Follow the [installation guide]({MAIN}/docs/INSTALL.md) for `{entry['name']}`."
                  " Use explicit selection for the first trial.", ""]
    else:
        lines += [f"**{entry['adoption']}.**", ""]
    lines += ["Source status describes repository admission. Consult the Skill and its references"
              " for assumptions, validation and result scope.", ""]
    resources = []
    for path, label in (("examples", "Worked examples"), ("references", "References"), ("scripts", "Scripts"),
                        ("resources", "Supporting resources"), ("LICENSE", "Skill license")):
        if path in entry["directories"]:
            resources.append(f"[{label}]({path})")
    resources.append(f"[Repository licensing]({MAIN}/docs/RELEASE.md#licensing-and-disclosure)")
    lines += [" · ".join(resources), "", "## Related Skills", ""]
    lines += [f"- [{by_name[name]['title']}]({MAIN}/skills/{name}/README.md)" for name in entry["related"]]
    return "\n".join(lines)


def static_directory(entries):
    sections = []
    for group in sorted({entry["category"] for entry in entries}):
        items = []
        for entry in entries:
            if entry["category"] != group:
                continue
            url = f"{REPO}/tree/main/skills/{entry['name']}"
            items.append(f'<li><a href="{url}">{escape(entry["title"])}</a> — {escape(entry["description"])}</li>')
        sections.append(f'<section id="{anchor(group)}"><h2>{escape(group)}</h2><ul>{"".join(items)}</ul></section>')
    return (
        '<!doctype html>\n<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width">'
        '<title>Static Skill directory · FSDP Skills</title><link rel="stylesheet" href="style.css">'
        '<main class="frame"><h1>FSDP Skill directory</h1><p><a href="./">Interactive Explorer</a></p>'
        f'<p>{len(entries)} admitted Skills. Use your browser’s find command to locate a method.</p>'
        + "\n".join(sections) + "</main></html>\n"
    )


def outputs(root, entries):
    readme = root / "README.md"
    yield readme, section(readme.read_text(encoding="utf-8"), START, END, directory(entries))
    by_name = {entry["name"]: entry for entry in entries}
    for entry in entries:
        path = root / "skills" / entry["name"] / "README.md"
        existing = path.read_text(encoding="utf-8") if path.exists() else f"# {entry['title']}\n"
        yield path, section(existing, GUIDE, GUIDE_END, guide(entry, by_name))
    public_keys = ("name", "title", "description", "category", "tags", "adoption",
                   "reconciliation", "version", "related", "implicit")
    # Publication data includes discovery metadata and known navigation endpoints.
    # Source files, raw receipts and agent instructions stay in the repository.
    items = [{key: entry[key] for key in public_keys} for entry in entries]
    for item, entry in zip(items, entries):
        item["resources"] = [path for path in ("examples", "references", "scripts", "resources")
                             if path in entry["directories"]]
    yield root / "site/catalog.json", json.dumps(items, ensure_ascii=False, separators=(",", ":")) + "\n"
    categories = Counter(entry["category"] for entry in entries)
    tags = Counter(tag for entry in entries for tag in entry["tags"])
    index = {"count": len(entries), "categories": dict(sorted(categories.items())), "tags": dict(sorted(tags.items()))}
    yield root / "site/directory.html", static_directory(entries)
    yield root / "site/indexes.json", json.dumps(index, ensure_ascii=False, indent=2) + "\n"


def synchronize(root, entries, write):
    catalog = library.load_catalog(root)
    records = {record["name"]: record for record in catalog["skills"]}
    for path, expected in outputs(root, entries):
        data = expected.encode()
        if write:
            if not path.exists() or path.read_bytes() != data:
                path.write_bytes(data)
        else:
            if not path.exists() or path.read_bytes() != data:
                import difflib
                actual = path.read_text(encoding="utf-8") if path.exists() else ""
                diff = "".join(list(difflib.unified_diff(actual.splitlines(True), expected.splitlines(True), fromfile="actual", tofile="expected"))[:45])
                raise ValueError(f"stale {path.relative_to(root)}; generator diff:\\n{diff}")
        if path.parent.parent == root / "skills":
            old = records[path.parent.name]["files"]
            if write:
                old[path.name] = library.sha(data)
            else:
                library.need(old.get(path.name) == library.sha(data), f"unindexed guide: {path.parent.name}")
    if write:
        (root / "catalog/library.json").write_text(
            json.dumps(catalog, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8"
        )
