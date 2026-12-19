---
name: evidence-claim-lineage
description: 'Plain language: check whether a citation or source really supports a claim, and trace where the claim came from. Trace a consequential claim across multiple conflicting, derived, repeated, or versioned sources. Use for disputes over what evidence actually supports, dependencies between propositions, independent corroboration, or status differences between original findings and later summaries. Produce a bounded claim-to-source ledger, not a validity certificate. Skip single-source factual questions that a direct citation answers and ordinary source discovery.'
---

# Evidence Claim Lineage v1.2

## Scope gate

A disputed assertion with multiple evidentiary origins merits claim lineage. A single source and a direct citation usually do not. For a broad unknown corpus, use `source-coverage-cartographer` for coverage **only if** the user requires comprehensive discovery. Then assess the particular claim without assuming all discovered hits were opened.

When a newer record changes status, distinguish later owner's operational decision from independent reproduction of the underlying scientific finding. Mark unavailable source bytes honestly. Read [routing cases](references/trigger-cases.md) only when trigger ambiguity matters.

## Input contract

Accept the exact target claim(s), time or version relevant to each claim, accessible sources and their locators, and any stated standard of proof. If the user has not specified a claim, identify the smallest consequential set from the requested conflict. Do not treat inaccessible attachments, linked apps, or supposed account histories as already inspected.

## Operation

1. Normalize each consequential proposition without removing its assumptions, quantifiers, units, population, time frame, or claimed status. Preserve distinct claims when a summary has quietly changed their meaning.
2. For each proposition, record its original source/version/locator, whether the source was actually opened, and whether it is raw observation, external source report, derivation, executable check, or a later summary. Preserve dependencies from premises to result.
3. Compare contrary or corroborating records for independence and applicable scope. Multiple copies of one report are one evidence lineage, not independent confirmation. A successful file hash or program unit test does not prove the scientific conclusion.

Distinguish common origin from shared inferential assumptions. Separate two independent measurements from two analyses that use the same calibration, simulator, test oracle, label set, or untested premise. Record the common dependency and the scope of any remaining independence. If agreement is being used as confirmation and a shared premise is consequential, construct a valid discriminator that varies that premise (optionally use `shared-assumption-challenger` for that separate operation). Do not treat shared assumptions alone as proof that the conclusion is false.
4. Identify source/version conflicts and run a narrowly relevant lawful check only when it can resolve the disputed proposition. Request or label missing primary material; never replace it with an invented quotation.
5. Give the strongest supportable conclusion: `SUPPORTED_IN_SCOPE`, `CONTRADICTED`, `CONDITIONAL`, or `UNRESOLVED`, with the precise reason and what evidence would change it. Use these as evidence classifications, not legal or scientific certification.

## Output contract

Return a compact claim ledger with columns or fields: `claim_id`, `exact_claim`, `premises`, `source_locator_and_version`, `evidence_class`, `source_opened?`, `dependencies_or_conflicts`, `verdict`, `missing_original`, and `next_discriminator` when one matters. Summarize which original assertion is still defensible and which stronger wording must be withdrawn.

## Direct-answer nontrigger

For “What date appears in this one paragraph?” cite or quote the supplied paragraph directly. Do not build a lineage graph merely to place a citation.

## Failure case

Two handoffs both report “checker passed, so GPT creativity improved,” but cite the same unit tests. Reject independent corroboration and the creativity inference; retain only the reported checker scope. If the actual test log is unavailable, label its outcome source-reported.

## Authority and composition boundary

This skill tracks claim support; it does not approve publication, certify scientific truth, open protected test answers, redefine project evidence authority, or transfer files between accounts. `source-coverage-cartographer` may first inventory a broad corpus; `fsdp-source-provenance` or another domain verifier owns specialist novelty or proof checks; `cross-account-evidence-transfer` owns portability. Do not run another Skill just to produce a longer report.

## Optional: trace overlapping evidence and selective re-review

When evidence arrives through several copies, mixed ancestry, shared calibration/oracle, or different claim versions, use [scope-bound dependency lineage](references/dependency-lineage.md). With an explicitly normalized target and declared source DAG, `python -B scripts/lineage.py examples/lineage-case.json` propagates original occurrences, shared assumptions and missing ancestry. Keep overlapping multi-parent lineages distinct; do not collapse them by connected component. Distinguish agreement in a declared slice from independently authenticated evidence or claim truth. Use origin/assumption consumer maps and candidate-bound digests to reassess only affected lineages when a premise or source changes, without erasing unaffected evidence. Missing dependencies remain open. Do not require the helper for ordinary citation or invent identities, completeness, or applicability to make it pass.

## Composes with

Hand supported/unsupported claim verdicts to `causal-effect-identification` for causal status, then `statistical-design-and-randomization` for a definitive study and `forecasting-and-coherent-scenarios` for coherent resource forecasts.
