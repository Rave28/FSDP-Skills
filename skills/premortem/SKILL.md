---
name: premortem
description: 'Plain language: stress-test a plan or decision by imagining it failed and finding what could kill it beforehand. run a premortem on any plan, launch, product, hire, strategy, roadmap, partnership, architecture change, or high-cost decision. use when the user says premortem this, run a premortem, what could kill this, future-proof this, stress test this plan, what am i missing, find blind spots, what could go wrong, poke holes in this, devil''s advocate this, where will this break, or when a plan needs failure-first analysis before commitment. do not trigger for simple factual questions, open invention or ordinary feedback without a concrete plan or decision, or standalone mathematical reverse scenario construction.'
---

# Premortem — v1.2.1-local cumulative reconciliation (routing boundary preservation)

## Purpose

Run failure-first analysis. Assume the user's plan has failed at a relevant future horizon, then work backward to identify plausible causes, enabling assumptions, early warning signs and concrete revisions that could make the plan more resilient. Treat this as a hypothetical prospective-hindsight scenario, not an observed outcome or a prediction. Where a specific failure exposes a useful changed mechanism, develop that design option rather than merely adding a control.

Use this skill to break optimism, agreement bias, and vague risk assessment. Do not merely list generic risks. Produce grounded failure stories, hidden assumptions, and specific countermeasures.

## Operating Rules

- Retain the prospective-hindsight frame: imagine the plan failed; explain how it could have happened.
- Be direct. Do not sugarcoat serious weaknesses.
- Be specific to the user's plan, audience, constraints, and success criteria.
- Do not pad the report with weak risks. Cover materially distinct plausible failure modes and exclude filler; do not imply exhaustive coverage.
- Ask for missing context only when needed. One question at a time.
- Preserve the user's agency: diagnose, revise, and recommend; do not make the decision for them.
- If the plan involves safety, legal, financial, medical, security, or reputational risk, raise the rigor and mark high-consequence assumptions explicitly.
- Do not use this as a generic SWOT. This is prospective hindsight: the plan already failed.

## Minimum Context Threshold

Before running the premortem, establish three facts:

1. **What is being premortemed**: product, launch, hire, plan, strategy, decision, architecture change, or similar.
2. **Who it is for or who it affects**: customer, user, buyer, team, stakeholder, regulator, partner, audience, or operating environment.
3. **What success means**: target outcome, metric, launch condition, adoption goal, revenue result, quality bar, or decision objective.

If all three are clear from the conversation, proceed immediately. If one is missing, ask the single most important question first. Do not ask a form-like list unless the user explicitly wants a structured intake.

Good context questions:

- "What exactly is the plan or decision you want premortemed?"
- "Who is this for or who will be affected by it?"
- "What would count as success, and by when?"

## Premortem Workflow

For consequential interacting failures, establish a single jointly feasible pathway under shared resources, initial conditions, information and deadlines. Do not combine individually plausible cards as if independent; test whether controls compete for capacity or become available too late. Use [coupled failure and redesign](references/coupled-failure-redesign-w4d.md) for the worked resource/cutoff contrast, and [semantic interoperability](references/semantic-interoperability.md) when consuming another model's feasible witness, uncertainty set or policy. Check its coverage, timing, quantifiers and applicability before using its result. These are optional deepening operations, not a compulsory method stack.

### 1. Set the Failure Frame

Choose a horizon in units appropriate to the plan: an execution cycle, test window, launch milestone, operating season or longer interval. Six months is an option, not a universal default. State it briefly:

> Imagine it is [relevant horizon] and this plan has failed. Looking backward, here are plausible causes we could address before commitment.

Then summarize the plan in one sentence. If the one-sentence summary is impossible, stop and ask for more context.

### 2. Generate Raw Failure Reasons

Produce a raw list of genuine failure reasons. Each reason should be 1-2 sentences and specific to the user's plan.

Avoid categories at this stage. Let the plan reveal its own failure modes. Typical count is 4-9, but use whatever is real.

Quality bar for each failure reason:

- names a concrete breakdown, not a vague concern;
- ties to the plan's actual audience, constraints, or assumptions;
- describes a meaningful threat to success;
- is not merely an inconvenience or remote edge case.

### 3. Investigate Failure Mechanisms

Deep-dive into the consequential failure reasons. When separately executed investigators are actually available, authorized and useful, use them and report the real separation and shared information. Otherwise use distinct perspectives in the same context; never describe role changes, parallel calls alone or repeated judgments as independent evidence.

For each failure reason, output:

1. **Failure story**: 2-3 concise paragraphs explaining how the hypothetical failure could play out.
2. **Underlying assumption**: one sentence naming what the user was taking for granted.
3. **Early warning signs**: 1-3 observable signals the user can watch for.
4. **Preventive control**: one concrete change, test, guardrail, or decision rule.
5. **Severity and likelihood**: low, medium, high or unknown, with a short reason and evidence/assumptions. Do not assign numerical probabilities or a likelihood ranking without a defensible basis. Include the rationale in the story or synthesis for rendered reports.

Keep each deep-dive under 300 words unless the user asks for a board-grade report.

When a failure mechanism reveals a consequential design opportunity and the user wants or would benefit from revisions, trace the enabling assumption or dependency to an intervention. Compare the ordinary preventive control with a changed mechanism (e.g., timing, resource allocation, information source, interface or fallback). Check whether the change actually breaks the causal path, under what assumptions, and which failure survives or is introduced. For apparently redundant controls, test material common dependencies before crediting independence; a second channel sharing the failed reference is not a remedy. State the consequence, feasibility conditions and a discriminating check or evidence still needed. Retain a simple adequate control or recommend stopping if no justified better design exists; do not force innovation on risk-only requests. Use reverse-scenario-discovery, robust-intervention-designer or collective-constraint-feasibility only for a distinct deeper task; project-specific premortems retain their own scope. No external action or permission follows from this analysis.

### 4. Synthesize the Report

Use the following synthesis for consequential decisions and full reports. In ordinary chat compress or omit redundant sections while preserving the material failure, warning/control, uncertainty and decision guidance. Full report files retain the existing fields and sections:

1. **Most likely failure**: the failure mode most likely to occur and why, or state that the available evidence cannot rank likelihood.
2. **Most dangerous failure**: the failure mode with the highest damage if it occurs, or state the unresolved comparison.
3. **Hidden assumption**: the biggest assumption across the whole plan.
4. **Revised plan**: concrete changes that map directly to failure modes.
5. **Pre-launch checklist**: the relevant verifications, tests, or controls to run before commitment; no fixed quota.
6. **Decision recommendation**: proceed, proceed after changes, reduce scope, delay, or stop.

The revised plan must be operational. Prefer "run a 20-user pilot before public launch" over "validate demand." Separate a proposed design, a checked conditional consequence and an observed outcome. In formal reports put the actual horizon in `context.premise`, the design and its conditions in `preventive_control` / `revised_plan`, and the discriminating check and stop conditions in `pre_launch_checklist`. Use explicit `unknown` risk labels when appropriate; do not let a default label imply evidence.

### 5. Optional Report Files

If the user asks for files, a formal report, or a shareable artifact, produce both:

- `premortem-report-[slug]-[timestamp].html`
- `premortem-transcript-[slug]-[timestamp].md`

Use `scripts/render_premortem_report.py` for compatible HTML/Markdown generation. Supply the actual nonempty hypothetical premise and explicit supported ratings (including `unknown`) with their rationale. Reject unsupported labels rather than inventing a classification. Omitted labels are visibly marked legacy defaults, not assessed evidence. For content not faithfully representable in the schema, author both formats directly, preserving the actual uncertainty and coupled mechanisms. Prepare a JSON input using the schema in `references/report-json-schema.md`, then run:

```bash
python scripts/render_premortem_report.py input.json --outdir /mnt/data
```

Return links to both generated files.

## Chat Output Format

For detailed chat responses, use this adaptable structure; concise requests need only the consequential parts:

```markdown
## Premortem frame
Imagine it is [relevant horizon]. [Plan] has failed. Here is a plausible failure mechanism.

## Raw failure reasons
1. ...
2. ...

## Failure deep-dives
### 1. [Failure reason]
**Failure story:** ...
**Underlying assumption:** ...
**Early warning signs:** ...
**Preventive control:** ...
**Severity / likelihood:** ... (with basis or unknown)

## Synthesis
**Most likely failure:** ... (or undetermined)
**Most dangerous failure:** ...
**Hidden assumption:** ...

## Revised plan
1. ... (include changed mechanism, conditions and check where useful)

## Pre-launch checklist
- ...

## Decision recommendation
Proceed / proceed after changes / reduce scope / delay / stop.
```

If report files are generated, keep the chat summary to three sentences: most likely failure, hidden assumption, and most important revision.

## Calibration Notes

- Use imagined prospective hindsight to seek specific failure mechanisms rather than polite generic possibilities. Do not assert that this framing always improves results or that the imagined failure actually occurred.
- A strong premortem may feel uncomfortable. That is the point.
- Do not confuse this with a council, brainstorm, or ordinary strategy review. The psychological mechanism is prospective hindsight.
- The synthesis is the product. Individual failure cards support it; top-level decision guidance must be clear. A constructive alternative is optional and does not replace the risk analysis.

## High-Consequence Addendum

For plans involving regulated markets, critical infrastructure, AI/automation execution, security, finance, healthcare, employment, public reputation, or legal exposure, add:

- **Non-negotiable failure conditions**: what would force immediate stop or scope reduction.
- **Evidence required before proceeding**: tests, signatures, customer validation, staging runs, approvals, or external review.
- **False-readiness risks**: what could make the plan look ready while it is not.
- **Refusal condition**: the condition under which the best recommendation is not to proceed.
