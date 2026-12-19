---
name: skill-library-governor
description: 'Plain language: organize my whole skill library, decide which skill owns what, and merge or retire overlapping duplicate skills. Govern a multi-Skill library only when the user asks to balance and modernize a portfolio, reconcile overlapping capabilities, choose canonical owners, coordinate versions across projects, merge or retire duplicates, or adapt the library after evidence of repeated routing failures. Produce an ownership and change-impact map. Do not trigger for creating/editing one identified Skill, routine use of a specialist, one Skill quality audit, or an ordinary direct answer. Ownership: portfolio ownership, merge and retire decisions; use skill-optimizer for diagnostic evidence first.'
---

# Skill Library Governor v1.4-local (functional, deployment and consumer convergence)

## Selection law and dynamic revision

Treat the user's current requested outcome as controlling. Keep one primary owner for each distinctive input-to-output transformation; use a second Skill only for an independent dependency. Prefer `DIRECT`, `REFERENCE`, or `ENHANCE` over `NEW` when no distinct outcome is demonstrated. An explicitly approved library revision is not approval to modify every connected account or project.

For *new evidence* (source revision, owner correction, changed tool, observed routing error, repeated feedback, negative transfer), apply the impact procedure in [dynamic change and rollback](references/dynamic-change-and-rollback.md). Inspect only impacted capabilities and their declared dependencies. Classify `NO_CHANGE`, `REVIEW_REFERENCE`, `PROPOSE_REVISION`, `RETEST_ROUTE`, `HOLD_UNVERIFIED`; never automatically edit, retire, install or claim dispatcher success. The optional [impact mapper](scripts/impact_map.py) reads a declared JSON capability graph and one event and produces **suggestions only**, not actions. If no execution tool exists, apply the same rules directly.

Read [routing cases](references/trigger-cases.md) only when checking a conflict or debugging a wrong invocation. Prioritize consequential functionality and negative-transfer prevention, not the number of installed Skills.

For observed same-name or version collisions, bind origin and exact record identity to a pinned content snapshot. Keep the reader-only qualified-record comparison operation available through [qualified record reconciliation](references/qualified-record-reconciliation.md). Do not infer absence or uniqueness from a partial catalog; use qualified lookup when valid. The helper compares declared records only, not a host installation.

## Input contract

Accept the user's target collection and scope, accessible skill entrypoints and version/source records, desired cross-project capabilities, observed undertrigger/overtrigger cases, and applicable installation/edit permissions. Historical ZIPs and filenames are candidates, not proof of the version used by the current dispatcher. Record package, mounted entrypoint, read surface and observed invocation identities separately. Use [deployment identity and dependency change](references/deployment-identity-w4f.md) only for a material deployment or consumer-contract question.

## Operation

1. Inventory only **accessible** skills with their exact identity, version if declared, source locator and trigger description. Mark missing active entrypoints `CURRENT_OWNER_UNVERIFIED`.
2. Group Skills by input-to-output operation, not by common buzzwords or similar titles. Identify which current specialist or host feature already owns each operation, including negative trigger cases.
3. For each genuinely distinct proposed capability, compare direct answering, extending a reference in an existing owner, editing an owner's trigger, and creating a separate on-demand Skill. Prefer the smallest nonduplicating action that preserves correct routing.
4. Assign one portfolio decision: `KEEP`, `DIRECT`, `ENHANCE`, `NEW`, `REFERENCE`, `MERGE`, or `RETIRE`. DIRECT means no new owner is necessary for the specified task; it does not waive applicable Skill invocation rules. Record evidence, exact difference, conflicts, potential negative transfer, ownership, and the conditional trigger for revisiting the decision. Missing current source -> provisional, not auto-replace.
5. Keep cross-project skills general and route project authority to overlays. Separate a static review of instructions from observed dispatcher selection or real output improvement. Evaluate only claims for which the relevant trace or outcome exists.
6. Produce a narrow proposed change scope. For any real edit, installation, removal, publishing or account transfer, require the applicable separately authorized workflow and post-change verification. This Skill must not invoke itself recursively to approve its own version.

## Balance capability across task families and operation types

When the owner requests library-wide balance or modernization, evaluate meaningful task families and their end-to-end transformations, not equal category counts or an arbitrary coverage score. Map both domain breadth (science, engineering, business/operations, human institutions, learning, culture/creative, practical administration, data and digital tools) and cross-cutting operations (discovery, construction, execution, evidence/inference, revision, communication/delivery, recovery, adaptation and coordination). For each selected consequential task distinguish native/connector/artifact capabilities, existing specialist guidance, composed paths, an observed gap, a plausible untested gap and missing access. A broad description alone is not coverage; a successful demonstration is only evidence for the demonstrated operation.

Use a concrete task-to-output witness to identify a missing owner or conflicting interface. Where a named owner already exists, refine its trigger, reference, tool interface or handoff rather than create a duplicate. Where a genuinely missing transformation recurs across domains, develop a narrowly scoped NEW candidate; retain its negative triggers. For coordination, inspect actual cross-owner input/output expectations, data semantics, authority and result reuse. For modernization, compare actual versioned sources and current official repositories or tool contracts, selectively transferring useful mechanisms with their limits. Distinguish authored package, native adoption and observed runtime behavior. Preserve existing useful capabilities, local baseline copies and unresolved discrepancies. Use [portfolio coverage and integration cases](references/portfolio-coverage-and-integration.md) when an actual portfolio decision needs that mapping. No numerical balance threshold or automatic completion after a few examples; continue development against consequential uncovered tasks and integration failures. Do not make library governance a compulsory step before using a specialist.

## Output contract

Return a canonical ownership table with `capability`, `current_owner_and_source`, `trigger`, `nontrigger`, `distinct_delta`, `decision`, `overlap_status`, `project_overlay`, `evidence_level`, and `next_action`. Show unresolved collisions prominently and keep unverified names/version headings provisional. For deployment reconciliation add destination scope, source hashes/locators, observed visibility, implementation and activation-policy differences, runtime version status and next permissible action when relevant.

## Direct-answer nontrigger

For “Create one named Skill that extracts invoice line items according to this clear spec,” let `skill-creator` build it directly; no global catalog is needed.

## Failure case

Two older source files share a name but have different bodies, while only an archived version is inspected. A governance draft silently declares one authoritative and retires the other. Mark the host owner unresolved and prohibit a destructive merge until the current loader/entrypoint is established.

## Authority and composition boundary

This Skill recommends library organization; it does not install Skills, modify account settings, remove a Skill, declare a runtime trigger successful, or overrule a specialist's project authority. `skill-optimizer` owns diagnostic quality/trigger-rate analysis, `skillcoach` owns skill-use process evaluation, `skill-creator` owns authorized individual builds, and `fsdp-skill-evaluation` owns causal-method-advantage assessment in its research lane. One primary owner per actual task; no obligatory stacks.

## Evidence-to-edit boundary

Preserve a versioned previous entrypoint and an explicit rollback condition for any authorized revision. A locally passing static validator proves package structure only; require actual routing and task-output observations for a claim that behavior improved. Compare with strong direct use when a research-method advantage is alleged. Do not allow a governor to approve its own installation or future mutation.


## Optional complete-tree convergence review

For a named candidate and a current accessible tree, compare exact complete content snapshots against the actual recorded base, not just version headings. Use [convergence and adoption review](references/convergence-review.md) and `python -B scripts/convergence.py examples/convergence.json` when the three-way relation materially changes the next action. A file-path category is not proof of its semantics: agents/openai.yaml may change invocation policy or tools; non-icon assets may be data or executable input. Preserve current host-specific metadata and review meaningful deltas. A base match supports a local update candidate only, not an active destination, installation permission or safe native replacement. Do not automatically merge divergent entrypoints. Reuse verified inherited tests and exercise affected interfaces from selected packages. No compulsory full-portfolio audit for ordinary work.

## Optional cumulative functional closure

For a requested project-wide integration or an observed dropped later function, use [cumulative functional closure](references/cumulative-functional-closure.md) alongside the existing convergence review. Compare functions and dependency closure, not version counts. Track every admitted proposal disposition, preserve explicit scope and failure boundaries, verify complete candidates, and keep account adoption separately observed. No compulsory audit for ordinary work.

## Optional reader/mount/archive functional convergence

During a requested cumulative recovery, do not assume the reader, mounted tree and latest archive form an ordered version sequence. A reader-only later operation and a mounted-only earlier implementation may both matter. Separate actual observed operation availability from whole-package identity; build the local union of compatible capabilities, not a literal union of files. Read [cross-surface functional convergence](references/cross-surface-functional-convergence.md) for a concrete lost-entrypoint counterexample, preservation/rollback rules and a scoped acceptance decision. Preserve a reader-only capability even when its raw original package is unavailable; identify any reconstruction as such and leave a newer live destination untouched until its complete source and affected behavior are checked. Do not force this review on routine Skill use.

## Consumer-specific review after a cumulative change

Review a shared producer-consumer edge only if the changed contract affects a property, evidence class or exact payload actually consumed downstream. A complete archive, changed icon or newer version does not establish native adoption. When reconciling independent revisions, keep the exact admitted owner, meaningful alternate operations, explicit special holds and current metadata; distinguish an unconsumed reference from an accessible linked operation. Use the recovered deployment-identity guidance and the existing cumulative closure review. A source-bound local projection or execution workfront may support a narrow structural check, not semantic admission or account authority. No mandatory governance invocation for routine direct work; do not approve your own installation.
