# Research-to-application construction patterns

Optional technical guidance. Select only a pattern that materially advances the requested design. These are intellectual operations, not compulsory review stages or evidence that a prototype exists.

## 1. Transfer the property, not the terminology

Write the source claim as A_s(z) implies P_s(z), where z may be a state, trajectory, input, witness or mechanism. Let the target realization be R, its admitted histories be H_R and the source interpretation be m(h). To transport the guarantee to target property G(h), establish within the stated operating regime:

- h in H_R implies A_s(m(h));
- P_s(m(h)), together with target interface conditions, implies G(h).

The implications can be conditional, approximate or restricted. Distinguish a missing target-to-source premise from a missing source-to-target conclusion. Neither direction follows just from a semantic resemblance. For existence, exhibit an admissible realized witness; a theoretical witness need not be physically realizable.

If the missing premise is a realizable design choice, turn it into a component requirement (e.g., clock synchronization, a reference state, read-only isolation, calibration, conservation, bounded latency, or a permitted observation). If it is fundamentally unavailable, design a different realization or claim. Do not declare it satisfied merely because it was written as a requirement.

## 2. Build a functional architecture, not a catalog of parts

Begin with the smallest architecture that expresses the novel mechanism. Identify interfaces that carry decisive information, state, resource, control or assurance. For each material interface specify inputs and units, transformation, output semantics, information availability, preconditions and failure response. A useful component description says what it enables, not just its technology name.

Keep a distinction among:
- inherited mathematical or scientific property;
- engineered realization of its premises;
- added function that requires its own argument;
- dependency whose feasibility is unresolved.

Examples of material choices: measurement location rather than generic "add sensors"; compare at a consistent snapshot rather than generic "use a database"; guarantee behavior on a permitted uncertainty set rather than generic "add AI". Draw a data/physical/control flow only when it clarifies a relationship. Do not force a software architecture on a physical or institutional application.

## 3. Search architectural alternatives

When a design is blocked, locate the missing functional relation and change a meaningful axis:

- Information: replace a hidden quantity by a sufficient observable, a bound, a witness or a different measurement. Avoid assuming full-state reconstruction is necessary.
- Representation: express the mechanism as an invariant, difference, feasible region, certificate, compressed statistic or event relation.
- Time: shift observation or computation ahead of the decision, distinguish delays, sample at a different phase, or allow a safe deferred response.
- Actuation: change the available actions, construct a nonanticipative policy, separate control and diagnosis, or use a passive intervention.
- System boundary: perform the operation where information or resources are available; centralize or distribute only where this resolves a constraint.
- Objective: discover a less restrictive but genuinely useful property that is attainable with present information and resources. Do not silently substitute this for the original goal.

Retain trade-offs. One architecture may be more informative; another may require fewer uncertain assumptions; a third may be simpler to operate. Neither a commercial ROI metric nor a fixed alternative count governs scientific usefulness.

## 4. Preserve uncertainty and interface meaning

When an imported result provides a set of possible worlds, distinguish exact, inner, outer and unknown coverage. A design that succeeds on a few sampled cases is not a universal guarantee. An outer-set failure is not necessarily an actual-world failure. Preserve shared latent variables, resource identities and joint constraints; independent marginal bounds need not be a jointly exact set. Use the pinned [semantic interoperability](semantic-interoperability.md) reference for a consequential handoff, including paired-policy comparisons and conditional optimum bounds.

For a physical or computational realization, trace errors and delays through the mechanism. Under a justified bound |p_real - p_ideal| <= e, a requirement p_real >= T can follow from p_ideal >= T+e; an equality or threshold without margin may fail. Derive a usable bound, abstaining/limited operating mode or an alternative mechanism where appropriate. If the error model is probabilistic, specify the appropriate distribution or evidence; deterministic set bounds do not imply a probability.

## 5. Re-establish the mechanism under action

Specify what the application changes: structural equations, observation rules, input distributions, resource constraints, decision policy, delay, user incentives or exposure to the mechanism. For a policy p and exogenous world w, represent the realized history h(p,w) using the relevant transition and observation rules. A result on the original history h(p0,w) is not automatically valid on h(p,w). An application can itself generate an input that invalidates the original assumption.

Examples: a pressure adjustment changes water consumption and leak flow; a recommendation changes demand and capacity; an audit changes operator behavior; a new classifier changes which cases receive labels. For consequential intervention-dependent guarantees, construct or bound the post-action model, retain shared uncertainty across comparisons and ensure the actor cannot use future or hidden information. If the resulting world family is not justified, restrict the claim and identify the needed design or evidence.

## 6. Choose an informative realization slice

A proposed prototype should isolate the most consequential unestablished mechanism-to-function link, not merely produce an impressive interface. Identify a concrete input or operating state, a realization, the property it should exhibit, a contrast that can distinguish it from a plausible baseline or failure, and what an adverse observation would mean. For a pure formal mechanism, a derivation or constructive witness may be the appropriate slice; for a sensor or material application, preparation and physical feasibility may matter more than computation.

Keep the design and prospective observations separate from actual results. Do not impose prototype testing as a gate for drafting or theoretical work. Match an eventual measurement or field evaluation to the claim it could support; seek real evidence only when authorized and useful to the requested task. Independent field validation and commercial evaluation can consume the architecture later without being prerequisites for a useful design.

## 7. Compact output options

For a narrow translation, explain the functional correspondence, realization, one material limitation and the resulting useful consequence. For a substantial application, include the architecture and decisive interfaces, operating envelope, conditional guarantees, remaining dependencies, alternative realization if useful, and a prototype proposal. No compulsory universal schema or acceptance checklist. Preserve any unsupported or speculative component as such.
