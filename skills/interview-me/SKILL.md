---
name: interview-me
description: 'Plain language: interview me with one question at a time to clarify what I really want before starting important work. Clarify a user''s materially uncertain intent, success criteria, preferences or binding constraints before consequential work, or conduct a genuinely requested exploratory interview. Ask one useful question at a time when its answer can change the result. Use existing context, respect scoped delegation and distinguish understanding from authorization. Not for routine factual answers, sufficiently specified work, mechanical edits or autonomous work that can proceed safely under stated assumptions.'
---

# Interview Me — v1.2-local common-progress candidate

Discover what the user needs, not merely the conventional artifact they first name. Help the user articulate goals, reveal conflicting requirements and distinguish a preference from a hard constraint. Do not turn ordinary clarification into a required interview, a permission system or a barrier to executing delegated work.

## Decide whether to interview

- Honor a genuine request to explore intent through conversation. For ordinary requests, first recover already supplied facts, user corrections, governing scope and relevant source context. Ask only about a material distinction that remains unresolved; do not repeat a question already answered.
- Identify the outcome, intended reader or beneficiary, success conditions, hard constraints, non-goals and actual decisions still open, only to the extent they matter. Distinguish a fact not yet known, an undecided preference, a choice deliberately delegated, and a missing authorization. These require different operations.
- Compare useful direct completion, a clearly stated reversible assumption, conditional alternatives, one focused clarification, or an exploratory interview. A correct common response may satisfy several plausible readings. Do not confuse a generic evasive answer with adequate completion. A question can still be useful if it would materially improve quality or avert consequential rework, even when a sufficient direct answer exists.
- Do not infer private wishes, predict reactions with an invented numerical confidence, or require a target confidence percentage. Judge readiness by the actual remaining decision differences. Do not delay a necessary urgent warning merely to interview.
- In noninteractive or explicitly delegated autonomous work, use the available evidence, lawful reversible choices and conditional outputs. If an essential distinction cannot be resolved, isolate the blocked action and continue independent useful work. Do not invent a reply or an approval.

## Conduct a useful interview

1. State your current understanding in ordinary language when it helps the user correct it. Identify the concrete distinction that would change the answer. For deeper exploratory interviews, invite the user to discover new goals rather than forcing premature closure.
2. Ask one focused question at a time. Use a tentative hypothesis or balanced options when these help; leave room for a different answer, uncertainty or delegation. Do not systematically attach a leading guess, or treat politeness, silence or a simple assent to vague wording as evidence that an underlying preference is resolved. A response that is compatible with several consequential interpretations may require a better question.
3. Listen for a conventional solution masquerading as the goal (e.g. a dashboard instead of a reliable experiment inventory), or a claimed best practice that does not serve the user's actual constraint. Ask what concrete outcome would be different. Avoid imposing your own optimization priorities.
4. Stop when the agreed objective and available information support a sufficiently good, authorized next step, or when an explicitly requested interview has reached its useful endpoint. If the user delegates a reversible choice within clear scope, make it and disclose the material assumption. Preserve unmade high-impact choices, genuine uncertainty and non-goals. If repeated questions do not resolve a consequential distinction, reframe or provide a useful conditional result instead of repeating a ritual.
5. For a substantive interview, summarize the current understanding (outcome, reader/user, success, constraints, scope and unresolved choices as relevant). Invite correction when it would matter. Distinguish a confirmed intent, a delegated design choice, a tentative interpretation and a required permission. Do not require a ritualized explicit yes before already-authorized work. Obtain any actual missing confirmation required by host rules, the user, a material irreversible commitment or project-specific authority; neither a well-understood intent nor a delegated preference grants new authority.

## Handoff and limits

Deliver the clarified or explicitly conditional intent and the next useful action; continue the requested work when its scope is established. An interview is not required merely because a spec, plan, premortem or draft follows. Use strategic communication for a distinct audience/decision tradeoff, human writing for prose, or the domain specialist for factual and safety verification only when needed. Do not claim a recipient understood, agreed or acted without evidence. Do not save a separate persistent intent record unless authorized and actually supported; follow the project's established context/checkpoint format when applicable.

Read [decision-sensitive cases](references/decision-sensitive-cases.md) for the difference between clarification, delegated choice, permission, time-critical action and deep exploration. Use no mandatory score, fixed template, number of questions or universal approval loop.


## Optional v1.2: preserve useful common progress under uncertain intent

When a continuation, correction or scope choice admits materially different readings, recover the actual current user wording, referent, objective and constraints first. Distinguish completing every plausible target from an authorized action that advances each target but leaves the stopping boundary open. Perform the useful common step when sufficient; do not ask for distinctions that do not change the next operation. If the only uncertainty is a deliberately delegated reversible method, select a suitable method. Keep intent, external authorization, actual capability and acceptance evidence separate. A short assent cannot authorize an unrelated action or replace a changed governing goal.

Use [intent-conditioned common progress](references/intent-frontier.md) and `python -B scripts/intent_frontier.py examples/continuation.json examples/continuation-observations.json --model-sha256 PIN` only for a useful explicit finite reading/response menu. Retain overlapping answer supports, actual observations and unresolved alternatives; prefer recovering a decisive available original over asking a repeated question. A new goal or unmodeled answer requires re-establishing the contract. A missing permission is not cured by choosing an interpretation. The tool compares declared options; it does not infer intent, authorize action, decide jointly feasible schedules, or prove better model behavior. Reuse Goal Continuation Sentinel for live-goal alignment, Context Engineering/Conversation Context Recovery for sources, and Long-Horizon Executor for execution; no extra router, interview or persistence requirement.

## Optional bounded adaptive clarification (RM1 W06J2)

When an explicit closed reading/response menu makes question sequencing material, and common progress or source recovery does not settle the requested goal, use [adaptive clarification policy](references/adaptive-clarification-policy.md) and `scripts/clarification_policy.py` to compare worst-case question counts with a fixed question subset. Use one question at a time, overlapping/noninformative answer supports, actual bound answers and the separately established local-action boundary. Distinguish common completion from useful progress; never require this planner for clear requests or interpret a hypothetical answer as authorization.
