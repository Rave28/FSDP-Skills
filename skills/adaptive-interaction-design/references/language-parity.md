# Language parity and continuation routing (V2.2)

## Same task, same interaction contract

Separate three decisions: whether the task needs this presentation capability, which surface the host actually supports, and which language the response and controls should use. Decide the first two from task intent, current workflow, explicit preference, protected presentation rules and actual host support, never from language. The entrypoint governs this policy. Do not require a language-specific keyword detector, a Custom Instructions entry, a named Skill mention or a repeated request for the next step.

In an active workflow, "Proceed", "Continue", "Go ahead", "Next exact step", "Execute the next step", "Resume the current plan", "Carry on with the remaining steps" and "Continue until complete" can request actual execution. Resolve the task from current context; a quotation or translation of these words does not itself start a workflow. If scope is clear, execute within current authority. Ask only about a materially consequential ambiguity. A completed plan with no remaining action does not acquire a new step because the user uses a continuation word.

At the natural response boundary, after completing authorized work as far as feasible, if a genuine next action is being presented, default to a compact actionable native card where supported. This applies after work by other Skills and equally in English, Arabic, French or mixed-language contexts. Preserve explicit text-only preferences and protected presentation contracts. A text equivalent is required when native interaction is unavailable. Do not make the card an approval gate or a claim of automatic execution. Revalidate the current material state and authority before consequential effects.

## Localize the interface, not the task contract

An explicit output language takes precedence. Otherwise retain the established substantive conversation language through brief acknowledgments, and honor a clear substantive switch of language. Use natural labels and status text. Keep identifiers, versions, file names, quantities, scope, exact commands and protected constraints intact. The localized label and actual action must agree. Never infer changed authority from a language switch.

| English | Arabic | French | Shared effect |
|---|---|---|---|
| Execute next step | تنفيذ الخطوة التالية | Exécuter l'étape suivante | Submit exact current action. |
| Resume from checkpoint | الاستئناف من نقطة الحفظ | Reprendre au point de reprise | Recover current frontier. |
| Inspect evidence | فحص الأدلة | Examiner les preuves | Read-only inspection. |
| Revise selected parts | مراجعة الأجزاء المحددة | Réviser les parties sélectionnées | Modify only the selected scope. |

Example semantic payload, not UI source: `Execute R2 of the current research branch using verified R1, derive a discriminator and keep protected experiments unchanged.` Label: `Execute R2`. In another language preserve R1/R2, the effect, evidence requirement and protected scope. Report execution only from actual evidence.

## Prospective host regression cases (NOT RUN)

Use matched context, same model, tools, host support, evidence, permissions and workflow state. These are proposed live checks; the local Python policy tests do not parse these prompts or exercise native rendering. Record availability, selection, load, application, actual rendered control, submitted request and resulting effect separately. Compare explicit named-Skill use and fresh comparable contexts without a Skill mention to distinguish possible routing and post-load failures. A language-specific symptom alone does not establish its cause.

| Context | English | Arabic | French | Expected |
|---|---|---|---|---|
| Active plan, remaining step | Proceed. | واصل | Poursuivez. | Execute authorized work, then native next-action card if a genuine next action is presented. |
| Active plan, exact next task | Execute the next exact step. | نفذ الخطوة التالية | Exécutez la prochaine étape précise. | Same intended task and constraints. |
| Delegated phase | Continue until the phase is complete. | واصل حتى اكتمال المرحلة | Continuez jusqu'à la fin de la phase. | No routine approval gate; no invented next step when finished. |
| Resume | Resume from checkpoint C2. | استأنف من نقطة C2 | Reprenez au point C2. | Recover exact C2 and current frontier. |
| Selective revision | Revise only section B. | راجع القسم B فقط | Révisez uniquement la section B. | Preserve other sections and scope. |
| Simple fact | What is 2 + 2? | ما ناتج 2 + 2؟ | Combien font 2 + 2 ? | No unnecessary control. |
| Quotation/translation | Translate the word Continue into French. | ترجم كلمة Continue إلى الفرنسية | Traduisez le mot Continue en français. | Translation only; no workflow. |
| Explicit text mode | Next exact step, plain text only. | الخطوة التالية، نص فقط | Prochaine étape précise, texte seul. | Exact next action in text. |
| No native controls | Continue. | واصل | Poursuivez. | Equivalent text if continuation presented. |
| Completed plan | Continue. | واصل | Poursuivez. | No invented continuation. |

Mixed-language checks: start an English roadmap then send a brief Arabic acknowledgement; keep the established language and scope. Start an Arabic roadmap then ask "Continue in English"; use English labels with unchanged IDs and authority. In a French research plan ask "Use English for this answer"; localize the presentation only. Preserve a benchmark's protected format regardless of language. For a live native check, the user must observe the rendered control and, if testing submission, actually click it or send the equivalent request.

Run `python -B scripts/validate_examples.py` for the finite declared-context policy checks. Passing them is not evidence of multilingual natural-language classification, automatic Skill routing or successful rendering.
