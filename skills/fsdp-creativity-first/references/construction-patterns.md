# Constructive discovery: turn evidence into a new capability

Load only a relevant pattern. These are mathematical operations and source-informed design proposals, not a validated prompting bundle. They are available to unrestricted direct reasoning. No prior failure, external reviewer or immediate practical experiment is required.

## A. Replace impossible reconstruction with a useful exact question

**When useful:** the scientific purpose needs a prediction, bound or certificate, while a stronger parameter-reconstruction target is underdetermined.

Ask which consequence matters and whether it is determined or bounded across all compatible models. Preserve the original question and label the change; a weaker target is not a solution to the original stronger task. Try to construct examples attaining both ends of a proposed bound, not merely calculate an interval.

**Derivation:** if 0≤X≤1 and E[X]=m, then m²≤E[X²]≤m. The lower inequality is Var(X)≥0; the upper is X²≤X. The constant X=m attains the lower end, and a Bernoulli variable with P(X=1)=m attains the upper end. Mixing those two distributions preserves the mean and attains every intermediate second moment. Thus the interval is the exact compatible set, although the distribution is not identified. At m=0 or m=1 it collapses.

**Consequence:** a prediction interval can be a complete answer to a useful question even when reconstructing the whole model is impossible. This is elementary moment reasoning, not a new theorem or automatic reason to weaken every task. Side constraints or changed support alter the bounds.

**Project connection:** the four-qubit manuscript reports equal optimized coherent-information guarantees from distinct compatible-state sets. Its introduction and abstract were inspected; its full theorem was not re-proved in this revision. This supports separating the desired guarantee from full state reconstruction, not claiming all smaller data sets suffice.

## B. Design a witness and a limit together

**When useful:** building a sensor, estimator, construction or algorithm with a meaningful optimality or robustness claim.

Seek an admissible design that works and an indistinguishable pair or other bound showing how well any admissible design can work. Tighten the gap between them. Keep allowed inputs, model class and loss identical; do not call an upper bound a construction or a successful construction optimal.

**Derivation:** observe y1=θ+b+e1 and y2=−θ+b+e2, with unknown θ,b∈R and |ei|≤ε. The contrast θ_hat=(y1−y2)/2 cancels b and has error |e1−e2|/2≤ε. At observed data (0,0), both θ=ε,b=0,e1=−ε,e2=ε and θ=−ε,b=0,e1=ε,e2=−ε are admissible. For any scalar estimate z, max(|z−ε|,|z+ε|)≥ε. Therefore the contrast has exact minimax worst-case absolute error ε over this model. A confidence interval interpretation is not supplied: these are deterministic error bounds.

**Consequence:** the same nuisance-canceling construction gives both an implementable estimate and a sharp guarantee. If the target is sign, the interval [θ_hat−ε,θ_hat+ε] certifies a strict sign only when it excludes zero. If offsets differ by Δ=b1−b2, error gains Δ/2; without a bound on Δ the original guarantee fails. An elegant contrast is not automatically robust to a different nuisance structure.

**Project connection:** the inspected orbit-probe development candidate constructs five exact probes and gives a four-probe ambiguity lower bound. Its bounded-noise extension preserves fault-index consistency. These are source-reported constructions here, not newly replayed orbit results. Transfer the attainable-design/matching-bound structure, not the particular five-probe count.

## C. Turn symmetry into an attainable reduced problem

**When useful:** a high-dimensional optimization or construction seems to contain redundant degrees of freedom.

Check the feasible class, objective and transformations together. For a finite group G acting affinely on a nonempty convex set C in a vector space, assume gC=C, F is convex on C and F(gx)=F(x). Then P(x)=|G|⁻¹∑g gx lies in C and is group-fixed, and F(Px)≤|G|⁻¹∑g F(gx)=F(x). Hence inf_C F equals inf over group-fixed feasible points. If a minimum is attained, a group-fixed minimizer exists. This does not say the feasible sets are equal, that all minimizers are fixed, or that the full state is reconstructed.

**Failure boundaries:** minimizing F(x)=−x² on [−1,1] under sign symmetry violates convexity: averaging sends optimal ±1 to inferior 0. Minimizing F(x)=x on the same interval violates objective invariance. Averaging the feasible set {−1,1} violates feasibility because that set is not convex. For maximization, convexity gives the wrong direction; require an appropriate concavity statement instead.

**Consequence:** a rigorously justified reduction can reveal a simpler constructive problem and a proof route simultaneously. If the application needs future actions or lifting, also check those capabilities; preserving an optimum alone does not preserve them. This is elementary symmetrization, not a new general method.

**Project connection:** the inspected Clifford manuscript explicitly distinguishes equal guarantees from equal compatible-state sets. Do not infer its quantum theorem solely from this generic lemma; its objective, group action and constraints need their own verification.

## D. Learn the operation, including successful and adverse cases

When a result suggests a transferable move, retain: the goal it served, input conditions, changed operation, consequential output, and a countercondition. An observed success need not wait for a failure before it becomes an optional cue. A weak owner report is useful feedback but not a causal effect estimate. Preserve failed implementations and good theory separately.

The inspected decay-sensor identification report derives a selective two-run construction. The subsequent noise report retains structural identification but reports poor performance of the determinant formula against a joint fit. The useful transfer is therefore selective perturbation plus a stable implementation under justified assumptions, not mandatory use of the algebraic estimator. These historical numerical comparisons were not rerun here.

The inspected maturation report gives a whole-curve equivalence between heterogeneous rates and a different initial-stage mixture. This motivates checking preparation when proposing mechanism discrimination. Its mathematical admissibility does not establish physical attainability in the original assay. More measurements of an exactly identical aggregate need not resolve the mechanism.

Use these experiences as optional conditional operations. Do not turn their common inverse-problem structure into a requirement for unrelated invention, or call them evidence that this skill causes originality.

## Local check and evidence scope

[check_construction_patterns.py](../scripts/check_construction_patterns.py) checks exact rational endpoints and mixtures for A; cancellation, adversarial worlds and changed-offset failure for B; and finite rational examples plus three assumption failures for C. General claims rest on the explicit derivations above. Finite checks do not replace their quantifiers. These examples are public development checks, not fresh model trials, empirical replication or global novelty assessments.

## Source locators inspected for this revision

These source files were read from the existing classified project collection. Hashes identify the inspected records; they are not independent scientific verification. External references contained in the records were not re-fetched in this local-only pass. Coverage is the available project records and skill contents, not an assertion of access to every conversation.

- `FSDP_CLASSIFIED_COLLECTION_20261115/files/06_quantum_and_gravity/baec22594d01__manuscript.md`; SHA-256 `baec22594d0164b26280c95d3a408392aa2913729cbfe89df19f6bbc615382d7`.

- `FSDP_CLASSIFIED_COLLECTION_20261115/files/03_frb_and_inverse_problems/5f4f484e750c__direct_candidate.md`; SHA-256 `5f4f484e750ca25edecb720b971742c150f5a45e64b3e9a2a0b7d30e856faae7`.

- `FSDP_CLASSIFIED_COLLECTION_20261115/files/02_decay_sensor/7c49e8ce298e__FSDP_Decay_Sensor_Identification_2026-11-11.md`; SHA-256 `7c49e8ce298e4494632fe3751ee2e8332afa4a9e30894f6a4abf0bfa365d68fd`.

- `FSDP_CLASSIFIED_COLLECTION_20261115/files/02_decay_sensor/c0f7b1e9c4b0__FSDP_Decay_Sensor_Noise_Test_2026-11-11.md`; SHA-256 `c0f7b1e9c4b0c433821b7bfd406470f6a38dfe618d839f660b91c5fa2b239f4f`.

- `FSDP_CLASSIFIED_COLLECTION_20261115/files/02_decay_sensor/519842c80564__FSDP_Maturation_Mechanism_Ambiguity_2026-11-11.md`; SHA-256 `519842c80564c89839c648d4bce9eafc43a01d07c650bcb5b6361338d55a2a23`.

- `project_sources/36-EVIDENCE_AND_CHANGES.md`; SHA-256 `d9fbe03619435267e283ea363b0d0fed3b4f254f42f99660974b0654bdca9326`.

- `project_sources/35-RECONCILIATION_REVIEW.md`; SHA-256 `77142442d4ee99d53ec8da111cbe94f7ab132e75f435672440ea4f87905d84bf`.
