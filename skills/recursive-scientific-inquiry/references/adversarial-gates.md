# Claim-matched adversarial gates

This is a selective review menu, not a ritual. Choose the weakest consequential implication and make the smallest meaningful attempt to destroy it. Distinguish a claim that is **false**, a claim that is **unproved**, and a claim that is **correct but unoriginal or uninformative**.

## Claims about mathematical theorems

- Write the exact universal/existential quantifiers, domain, excluded cases and hypotheses.
- Independently derive the consequential implication; name any missing lemma instead of papering over it.
- Try rank-one, zero coupling, smallest cardinality, degenerate, boundary and rational special cases when legitimate.
- Distinguish a finite scan, random fuzzer, symbolic algebra, formal proof certificate and human mathematical proof.
- Do not generalize a property of selected examples to every element of a class.
- Preserve an actually proved restricted theorem if a broader statement fails.

## Claims about physical mechanisms

- Build a chain: **assumption/action -> dynamics -> modeled states -> observable -> claimed interpretation**.
- Inspect dimensions, conservation, symmetries, limiting cases, admissible state preparation, causal consistency and boundary conditions as applicable.
- Construct the strongest ordinary mechanism with the same observations; an interesting explanation does not establish identification.
- Ask whether a proposed modification changes the physical problem and hence the claim rather than repairing a proof.
- A toy model demonstrates possibility under conditions, not a universal law of nature.

## Claims about experiments and observation

- Define the actual measured target, timing, units, sampling frame, instrument and nuisance variables.
- Distinguish exact identifiability from robust estimation with bias, noise, correlated errors and finite resolution.
- If two mechanisms have equal observed outcomes, name the missing discriminator and check whether it is physically implementable.
- Verify that a proposed perturbation does not also move nuisance processes or violate a preparation constraint.
- In time-dependent work, do not conflate sample time, event time and publication time.

## Computational or AI-research claims

- Inspect the actual code, model specification, input data, evaluation split and outputs if available.
- Separate a preprint's author-reported speedup from independent reproduction or a general capability claim.
- Compare matchable workloads, error criteria and baseline tuning; separate training, inference FLOPs, wall-clock and monetary cost.
- An implementation derived from the same flawed specification may reproduce its flaw. Check the reference model itself.
- A prompt producing good science is not proof that the prompt caused improved reasoning.
- Never impersonate separate independent agents without actual separate execution and records.

## Cross-disciplinary source transfer

1. State the source theorem/structure with assumptions and domain.
2. Define the target structure and actual mapping.
3. State what is preserved and not preserved.
4. Derive a target consequence; attempt a nonexample.
5. Distinguish an analogy from a formally established transfer.

## Novelty and source provenance

- Prefer primary papers, raw code/data, theorem statements and dated versions when originality matters.
- Compare substantive mechanism and result, not titles or unusual terminology.
- Keep author-reported claims separate from calculations actually reproduced here.
- Missing accessible sources mean `NOVELTY_UNVERIFIED` or `SOURCE_GAP`, not a novelty certificate.

## Review outcome and action

Report one of: `SURVIVES_SPECIFIED_TEST`, `WEAKENED`, `REFUTED`, `INCONCLUSIVE`, with the exact scope and strongest objection. Use `ADVANCE`, `TEST_FIRST`, `REFRAME`, `HOLD`, or `STOP`. Explain the smallest new proof, observation, source check or counterexample that would change the conclusion.
