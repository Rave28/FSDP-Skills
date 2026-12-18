# Gap lenses and design witnesses

## Diagnose the right kind of missing condition

| Symptom | Examine | Useful design move |
|---|---|---|
| High proxy score, failed objective | outcome relation, proxy counterexample | new outcome-linked measurement or revised target |
| Two rival states produce same data | shared nuisance and admissible intervention | new observable, excitation, or target invariant |
| Function works in isolation, fails jointly | shared capacity, simultaneous constraints, timing | feasible joint assignment or redesigned interface |
| Evidence arrives after decision | observation time, feasible response window | lawful precursor, refresh, reschedule or narrower action |
| Users cannot benefit despite function | actual tasks, access, incentives, failure states | simplify delivery, change interface or coordination |
| A theorem's premise is unmet | boundary, counterexample, assumption role | scoped theorem, new primitive or alternative representation |
| Existing mechanism not shown | actual accessible code/results and requirement | inspect or design a test before proposing duplicated features |
| Conflicting functions | which constraints are hard and which are preferences | decouple operations across time/state, change resource, or prove no common policy |

## Capability witness

Write the current relation and the desired relation on the same admissible instance. Show the concrete missing condition and target operation that changes it. State what other properties must hold simultaneously. Check the simplest existing alternative. Construct a counterexample to the candidate when an assumption fails. If exact construction is unavailable, retain a conditional research question and the missing premise. Functional modeling can help, but a full function taxonomy is not required.

## Worked development example: ambiguous measurement

A device measures m=x+y, but its claimed function is to determine x. States (x,y)=(2,3) and (4,1) produce m=5. This is a demonstrated obstruction within the declared unrestricted model, not evidence about an actual device with extra sensors. A second measurement n=x-y yields x=(m+n)/2. An alternative n=2(x+y) adds no independent information. If the device already has an independent measurement or a known y, no new sensor is required. If n is noisy, exact identification does not guarantee useful precision. This is a concrete added capability conditional on the measurement law; it does not establish field accuracy.

## Preserve alternatives and stop conditions

When a proposed feature only restates a missing proof, recover the proof. When a function is intentionally excluded, evaluate whether the user actually needs it before widening. When a workaround meets all hard constraints, compare it against an added mechanism. When no jointly feasible solution exists within the declared resources, state what constraint must change. When evidence is missing, do not claim a product is defective or advise exploitation.

## Design basis (optional)

Hirtz et al. (2002), functional basis, https://www.nist.gov/publications/functional-basis-engineering-design-reconciling-and-evolving-previous-efforts ; Design Council, Framework for Innovation, https://www.designcouncil.org.uk/resources/framework-for-innovation ; Jansson and Smith (1991), design fixation, https://doi.org/10.1016/0142-694X(91)90003-F . Functional abstraction and diverging/converging options are design aids, not a rigid pipeline or evidence of this skill's effect.

## Recovered missing-evidence contrast

An educational scheduling tool claims it can assign every class but publishes only independent per-teacher checks. The absence of a joint feasibility demonstration is a **missing-evidence gap**, not proof of infeasibility. Construct a shared-room counterexample to the proposed checking logic if its premises are accessible. A candidate improvement is a joint assignment witness or resource-capacity diagnostic. Verify that the proposed mechanism handles simultaneous demand; do not label the existing product broken without actual evidence of its behavior.


## Assurance-gap inversion

| Gap hypothesis | Diagnostic question | Candidate only if needed |
|---|---|---|
| Authority/evidence timing | Can a required premise change between review and effect? | Renew the necessary premise, narrow the action, or preserve a legitimately still-valid grant |
| Refusal/recovery | What useful outcome is possible when a required condition is absent? | Defined refusal, conditional continuation, recovery or appeal with evidence |
| Evidence without consequence | Does the record support prevention, later explanation, or both? | A decision-relevant observation at the last feasible intervention point; post-event response if prevention is not required or feasible |
| Claim without demonstration | Is capability absent, or merely not evidenced in inspected scope? | Discriminating verification or narrower claim, not a duplicate feature |
| Adoption/legibility | Can the reviewer distinguish valid scope, refusal and residual uncertainty? | Evidence-linked explanation without a second authority |

Record the source-bound trigger, missing condition, proposed relation, consequence, evidence required, strongest direct alternative, preserved constraints and failure/stop condition. Separate scoped current candidate, later investigation and rejection. Do not mistake a promising concept for permission or demand. Use target constraints, not external architecture, proof or authority.

**Synthetic contrast.** A service checks consent when scheduling a data export; its stated rule requires consent at export. Consent is present at t0, withdrawn at t1, export due at t2. A post-export report would reveal but not prevent the disclosure. A pre-effect scoped check with valid denial would prevent the modeled unauthorized export, if the check and effect are actually bound. If the service already enforces current consent, the candidate is evidence/legibility, not another control. A legitimately irrevocable bounded grant would change the premise; a valid-consent case must retain the authorized export. This is a conditional witness, not deployment evidence.

Security and Hardening owns actual enforcement verification; Cross-Artifact Consistency Auditor owns related authority/evidence records; Evidence to Action Translation owns disposition of an established finding. No compulsory stack.
