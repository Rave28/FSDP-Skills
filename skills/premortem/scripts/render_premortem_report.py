#!/usr/bin/env python3
"""Render a premortem JSON document into self-contained HTML and Markdown files."""

from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import re
from pathlib import Path
from typing import Any


def slugify(value: str) -> str:
    value = value.lower().strip()
    value = re.sub(r"[^a-z0-9]+", "-", value)
    value = value.strip("-")
    return value or "premortem"


def as_list(value: Any) -> list[str]:
    if value is None:
        return []
    if isinstance(value, list):
        return [str(item) for item in value]
    return [str(value)]


def require_mapping(data: Any, name: str) -> dict[str, Any]:
    if not isinstance(data, dict):
        raise ValueError(f"{name} must be an object")
    return data


def validate(data: dict[str, Any]) -> None:
    for key in ["title", "context", "synthesis", "revised_plan", "pre_launch_checklist", "failures"]:
        if key not in data:
            raise ValueError(f"missing required key: {key}")
    require_mapping(data["context"], "context")
    require_mapping(data["synthesis"], "synthesis")
    if not isinstance(data["failures"], list) or not data["failures"]:
        raise ValueError("failures must be a non-empty list")
    for index, failure in enumerate(data["failures"], start=1):
        require_mapping(failure, f"failures[{index}]")
        if not failure.get("title"):
            raise ValueError(f"failures[{index}] missing title")
        for key in ("severity", "likelihood"):
            rating(failure, key)

    premise = data["context"].get("premise")
    if "premise" in data["context"] and (not isinstance(premise, str) or not premise.strip()):
        raise ValueError("context.premise must be a nonempty string when supplied")


def severity_class(value: str) -> str:
    if not isinstance(value, str):
        raise ValueError("risk rating must be a string")
    value = value.lower().strip()
    if value not in {"high", "medium", "low", "unknown"}:
        raise ValueError("risk rating must be low, medium, high or unknown")
    return value


def rating(failure: dict[str, Any], key: str) -> tuple[str, str]:
    # Preserve historical omitted-rating rendering, but disclose its provenance.
    if key not in failure:
        return "medium", "medium (legacy default; not assessed)"
    value = severity_class(failure[key])
    return value, value


def render_html(data: dict[str, Any]) -> str:
    validate(data)
    title = html.escape(str(data.get("title", "Premortem Report")))
    timestamp = html.escape(str(data.get("timestamp") or dt.datetime.now(dt.UTC).isoformat(timespec="seconds").replace("+00:00", "Z")))
    context = require_mapping(data.get("context", {}), "context")
    synthesis = require_mapping(data.get("synthesis", {}), "synthesis")

    def e(value: Any) -> str:
        return html.escape(str(value or ""))

    def pills(label: str, value: Any) -> str:
        return f'<div class="pill"><span>{html.escape(label)}</span><strong>{e(value)}</strong></div>'

    premise = str(context.get("premise") or "it is 6 months from now and the plan failed").rstrip(".")
    revised = "".join(f"<li>{e(item)}</li>" for item in as_list(data.get("revised_plan")))
    checklist = "".join(f"<li>{e(item)}</li>" for item in as_list(data.get("pre_launch_checklist")))

    cards = []
    for idx, failure in enumerate(data.get("failures", []), start=1):
        sev, sev_display = rating(failure, "severity")
        _, like_display = rating(failure, "likelihood")
        signs = "".join(f"<li>{e(item)}</li>" for item in as_list(failure.get("early_warning_signs")))
        cards.append(
            f"""
            <section class="card {sev}">
              <div class="card-top">
                <h3>{idx}. {e(failure.get('title'))}</h3>
                <div class="badges"><span>severity: {e(sev_display)}</span><span>likelihood: {e(like_display)}</span></div>
              </div>
              <p class="story">{e(failure.get('story'))}</p>
              <div class="grid2">
                <div><h4>Underlying assumption</h4><p>{e(failure.get('underlying_assumption'))}</p></div>
                <div><h4>Preventive control</h4><p>{e(failure.get('preventive_control'))}</p></div>
              </div>
              <h4>Early warning signs</h4>
              <ul>{signs}</ul>
            </section>
            """
        )

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<style>
:root {{ --bg:#0a0e1a; --panel:#111827; --panel2:#162033; --text:#e5e7eb; --muted:#9ca3af; --line:#273247; --accent:#8b5cf6; --red:#ef4444; --amber:#f59e0b; --green:#22c55e; }}
* {{ box-sizing:border-box; }}
body {{ margin:0; background:radial-gradient(circle at top left,#172554 0,#0a0e1a 38%,#050712 100%); color:var(--text); font-family:Inter,ui-sans-serif,system-ui,-apple-system,Segoe UI,Arial,sans-serif; line-height:1.55; }}
main {{ max-width:1120px; margin:0 auto; padding:42px 22px 56px; }}
header {{ margin-bottom:24px; }}
h1 {{ font-size:clamp(2rem,4vw,3.5rem); line-height:1; margin:0 0 12px; letter-spacing:-.04em; }}
.subtitle {{ color:var(--muted); font-size:1rem; }}
.summary {{ display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:14px; margin:24px 0; }}
.pill {{ background:rgba(17,24,39,.78); border:1px solid var(--line); border-radius:18px; padding:16px; }}
.pill span {{ display:block; color:var(--muted); font-size:.78rem; text-transform:uppercase; letter-spacing:.08em; margin-bottom:7px; }}
.pill strong {{ display:block; font-size:1rem; }}
.panel {{ background:rgba(17,24,39,.84); border:1px solid var(--line); border-radius:24px; padding:22px; margin:18px 0; box-shadow:0 16px 45px rgba(0,0,0,.24); }}
h2 {{ margin:0 0 14px; letter-spacing:-.02em; }}
h3 {{ margin:0; font-size:1.08rem; }}
h4 {{ margin:14px 0 6px; color:#c4b5fd; }}
ul,ol {{ padding-left:22px; }}
.card {{ background:linear-gradient(180deg,rgba(22,32,51,.95),rgba(12,18,31,.95)); border:1px solid var(--line); border-left:5px solid var(--accent); border-radius:22px; padding:20px; margin:16px 0; }}
.card.high {{ border-left-color:var(--red); }} .card.medium {{ border-left-color:var(--amber); }} .card.low {{ border-left-color:var(--green); }}
.card-top {{ display:flex; justify-content:space-between; gap:12px; align-items:flex-start; }}
.badges {{ display:flex; flex-wrap:wrap; gap:7px; justify-content:flex-end; }}
.badges span {{ border:1px solid var(--line); color:var(--muted); border-radius:999px; padding:4px 9px; font-size:.78rem; }}
.story {{ white-space:pre-line; color:#d1d5db; }}
.grid2 {{ display:grid; grid-template-columns:1fr 1fr; gap:14px; }}
footer {{ color:var(--muted); font-size:.86rem; margin-top:30px; }}
@media (max-width:760px) {{ .summary,.grid2 {{ grid-template-columns:1fr; }} .card-top {{ flex-direction:column; }} }}
</style>
</head>
<body>
<main>
<header>
<h1>{title}</h1>
<div class="subtitle">Premortem frame: {e(premise)}. Generated {timestamp}.</div>
</header>
<section class="summary">
{pills('What', context.get('what'))}
{pills('Who / affected stakeholders', context.get('who'))}
{pills('Success criteria', context.get('success'))}
</section>
<section class="panel">
<h2>Synthesis</h2>
{pills('Most likely failure', synthesis.get('most_likely_failure'))}
{pills('Most dangerous failure', synthesis.get('most_dangerous_failure'))}
{pills('Hidden assumption', synthesis.get('hidden_assumption'))}
{pills('Decision recommendation', synthesis.get('decision_recommendation'))}
{pills('Single most important revision', synthesis.get('single_most_important_revision'))}
</section>
<section class="panel"><h2>Revised plan</h2><ol>{revised}</ol></section>
<section class="panel"><h2>Pre-launch checklist</h2><ul>{checklist}</ul></section>
<section class="panel"><h2>Failure investigations</h2>{''.join(cards)}</section>
<footer>Premortem report. Use as decision support, not as a substitute for domain-specific professional review where required.</footer>
</main>
</body>
</html>"""


def render_markdown(data: dict[str, Any]) -> str:
    validate(data)
    title = str(data.get("title", "Premortem Report"))
    timestamp = str(data.get("timestamp") or dt.datetime.now(dt.UTC).isoformat(timespec="seconds").replace("+00:00", "Z"))
    context = require_mapping(data.get("context", {}), "context")
    synthesis = require_mapping(data.get("synthesis", {}), "synthesis")
    lines: list[str] = [f"# {title}", "", f"Generated: {timestamp}", "", "## Context"]
    lines += [f"- What: {context.get('what', '')}", f"- Who: {context.get('who', '')}", f"- Success: {context.get('success', '')}", f"- Premise: {context.get('premise', 'It is 6 months from now and the plan failed.')}", ""]
    lines += ["## Synthesis", f"- Most likely failure: {synthesis.get('most_likely_failure', '')}", f"- Most dangerous failure: {synthesis.get('most_dangerous_failure', '')}", f"- Hidden assumption: {synthesis.get('hidden_assumption', '')}", f"- Decision recommendation: {synthesis.get('decision_recommendation', '')}", f"- Single most important revision: {synthesis.get('single_most_important_revision', '')}", ""]
    lines += ["## Revised plan"] + [f"{idx}. {item}" for idx, item in enumerate(as_list(data.get("revised_plan")), start=1)] + [""]
    lines += ["## Pre-launch checklist"] + [f"- {item}" for item in as_list(data.get("pre_launch_checklist"))] + [""]
    lines += ["## Failure investigations"]
    for idx, failure in enumerate(data.get("failures", []), start=1):
        lines += ["", f"### {idx}. {failure.get('title', '')}", "", f"**Severity:** {rating(failure, 'severity')[1]}  ", f"**Likelihood:** {rating(failure, 'likelihood')[1]}", "", "**Failure story**", "", str(failure.get("story", "")), "", f"**Underlying assumption:** {failure.get('underlying_assumption', '')}", "", "**Early warning signs**"]
        lines += [f"- {item}" for item in as_list(failure.get("early_warning_signs"))]
        lines += ["", f"**Preventive control:** {failure.get('preventive_control', '')}"]
    lines.append("")
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="Render premortem report files from JSON")
    parser.add_argument("input", type=Path, help="path to premortem JSON input")
    parser.add_argument("--outdir", type=Path, default=Path.cwd(), help="output directory")
    args = parser.parse_args()

    data = json.loads(args.input.read_text(encoding="utf-8"))
    validate(data)
    args.outdir.mkdir(parents=True, exist_ok=True)

    stamp = dt.datetime.now(dt.UTC).strftime("%Y%m%d-%H%M%S")
    slug = slugify(str(data.get("title", "premortem")))[:48]
    html_path = args.outdir / f"premortem-report-{slug}-{stamp}.html"
    md_path = args.outdir / f"premortem-transcript-{slug}-{stamp}.md"

    html_path.write_text(render_html(data), encoding="utf-8")
    md_path.write_text(render_markdown(data), encoding="utf-8")
    print(json.dumps({"html": str(html_path), "markdown": str(md_path)}, indent=2))


if __name__ == "__main__":
    main()
