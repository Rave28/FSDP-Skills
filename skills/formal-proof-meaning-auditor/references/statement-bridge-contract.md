# Statement-to-intent bridge contract

Use when exact formalization scope matters. This is an analytic specification, not a machine-verifiable proof by itself.

## Core objects

- `I`: intended proposition over admissible original models `M`.
- `F`: formal proposition over formal models `N`.
- `A`: explicit axioms, hypotheses, assumed definitions, admissible class restrictions and trust assumptions.
- `alpha`: source-to-formal interpretation or mapping and any lifting/concretization needed. Record whether `alpha` is total and which structure it preserves.
- `E`: actual evidence that the prover/kernel checked the submitted artifact, including prover/version/command and the exact statement identifier if available.

Do not silently identify `M` and `N`. To establish that a formal theorem supports the original claim, justify for each intended admissible model why the formal proof applies, and show the original claim follows under its actual assumptions. A kernel check of `F` is not a proof of this interpretation bridge.

## Bridge ledger

| Field | Question |
| --- | --- |
| Original source/version | Where is the author-intended claim actually written? |
| Formal source/version | What exact statement and symbols are checked? |
| Domain/map | Which original states/objects are represented and which excluded? |
| Quantifiers/hypotheses | Are `forall`, `exists`, conditions and exceptional cases preserved? |
| Axioms/imports/holes | Is any material fact assumed, admitted or delegated? |
| Check evidence | Was the actual proof run observed, merely reported, or unavailable? |
| Formal-to-intent | Does `A and F` logically entail `I` for intended original models? |
| Intent-to-formal | Does `I` entail `F` in the mapped class? |
| Adverse example | Is there an admissible model in which the unsupported direction fails? |
| Verdict | What theorem remains established in exactly what scope? |

## Status semantics

- `MATCH_SUPPORTED_IN_SCOPE`: both statements match under a justified interpretation, with check evidence and dependencies labeled separately.
- `FORMAL_WEAKER_THAN_INTENT`: the formal result does not establish a material portion of the intended claim; ideally exhibit a separating model.
- `FORMAL_STRONGER_THAN_INTENT`: the formal result implies the intended claim in the justified model class, but the reverse does not follow.
- `INCOMPARABLE`: neither direction follows under the actual model class, with a discriminator for each where feasible.
- `DEPENDENCY_UNRESOLVED`: a missing model map, uninspected axiom, or unverified implication prevents classification.
- `SOURCE_UNAVAILABLE`: the missing original or formal statement precludes a claim of correspondence.

Do not use a successful finite scan to claim a universal implication unless the finite domain is the entire declared universe. Do not infer global soundness, axiom consistency, journal originality, or scientific importance from any status.
