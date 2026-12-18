# FSDP Skills

[![FSDP Skills — scientific discovery and practical reasoning](site/assets/banner.svg)](#all-skills)

**Agent Skills for scientific discovery, rigorous reasoning and practical engineering.**

A reusable library of methods that help AI agents develop hypotheses, construct solutions, design experiments, make decisions under uncertainty and verify their results.

[Explore all Skills](#all-skills) · [Interactive Explorer](#run-skill-explorer) · [Scientific demonstrations](#see-what-the-skills-can-do) · [Install a Skill](#quick-start)

---

## Find the right Skill

Start with a question you actually need to answer. The links open the individual Skill guides, including when to use the method, its assumptions and available resources.

| Your objective | Recommended starting point | What to request |
| --- | --- | --- |
| Make a decision with incomplete evidence | [Target-First Inference](skills/target-first-inference/README.md) | A sharp bound and compatible states that attain it |
| Design an informative experiment | [Observability Design](skills/fsdp-observability-design/README.md) | Measurements that distinguish competing explanations |
| Discover a new scientific approach | [Creativity First](skills/fsdp-creativity-first/README.md) | A new representation, construction or counterexample |
| Establish a mathematical result | [Algebraic Proof Certificates](skills/algebraic-proof-certificates/README.md) | An exact certificate with a checkable identity |
| Improve a real system | [Energy & Exergy System Design](skills/energy-and-exergy-system-design/README.md) | A feasible design and its physical limits |
| Make an interface easier to use | [Human Factors & Usability Engineering](skills/human-factors-and-usability-engineering/README.md) | A failure scenario, recovery path and discriminating test |

[Browse every category](#all-skills) or [search the full-text catalog](catalog/README.md).

## See what the Skills can do

### Featured example · Can you decide without reconstructing the system?

Suppose two unknown quantities x₁ and x₂ each lie between 0 and 4, an unknown nuisance z lies between 0 and 1, and the observed sum x₁ + x₂ + z lies between 7.8 and 8.2.

The decision depends on the sign of x₁ + x₂ − 6.5.

| Approach | What the evidence establishes |
| --- | --- |
| Use the individual ranges alone | Decision contrast could be anywhere from −6.5 to 1.5. The sign is unresolved. |
| Use the shared measurement jointly | Sharp decision contrast lies between **0.3 and 1.5**. Its sign is positive for every compatible state. |

Both bounds have explicit witness states. A positive decision is therefore certified under the stated assumptions, even while the individual quantities remain unknown.

[Read the method and reproduce the calculation](docs/DEMONSTRATIONS.md#1-decision-under-partial-observation) · [Open Target-First Inference](skills/target-first-inference/README.md)

### More worked demonstrations

| Field | Demonstration | Result |
| --- | --- | --- |
| Mathematics | [Exact polynomial proof](docs/DEMONSTRATIONS.md#2-exact-polynomial-proof) | Two squares certify a global minimum of zero. |
| Statistics | [Uncertain population transitions](docs/DEMONSTRATIONS.md#3-uncertain-population-transitions) | Sharp bounds of 20% to 100% movement. |
| Optimization | [Certified resource allocation](docs/DEMONSTRATIONS.md#4-certified-resource-allocation) | Exact optimum of 10, attained by a feasible allocation. |
| Engineering | [Heat recovery limit](docs/DEMONSTRATIONS.md#5-heat-recovery-limit) | A feasible plan and temperature cut establish 70 out of 100 energy units. |
| Experiment design | [Design a better measurement](docs/DEMONSTRATIONS.md#6-design-a-better-measurement) | Signal reversal cancels a stable bias and yields a sharp error bound. |

The examples contain declared assumptions, mathematical reasoning and applicability limits. Five have executable fixtures. The measurement-design example is an analytical illustration.

## Run Skill Explorer

The Explorer is a local, interactive catalog. Use it to search, compare related methods and prepare selective installation commands.

![Skill Explorer desktop screenshot showing two methods for deciding with incomplete data: Observability Design and Target First Inference](docs/assets/skill-explorer-preview.jpg)

*The guided task view from the verified Explorer build. Selecting a method opens its scope, resources and starter prompt.*

**1. Clone and launch.** Use a GitHub account with access to this repository. With Python 3 installed, run the following in a terminal.

```sh
git clone https://github.com/Rave28/FSDP-Skills.git
cd FSDP-Skills
python -m http.server 3000 --bind 127.0.0.1 --directory site
```

**2. Explore.** Open [http://127.0.0.1:3000](http://127.0.0.1:3000/) on the same computer.

- Choose a task or search with keywords such as `heat recovery`.
- Open a Skill to review its scope, resources and starter prompt.
- Add the Skills you need to **Selection**, choose your platform and review the generated commands.
- Stop the local server with Ctrl+C when finished.

The Explorer does not install or execute Skills automatically. Keep the server local while the repository is private.

[Full walkthrough, keyboard navigation and troubleshooting](docs/INSTALL.md#skill-explorer)

## Quick start

A Skill consists of a folder with `SKILL.md` and any supporting files. Select only the methods relevant to your task.

| Where you work | How to use a Skill |
| --- | --- |
| [Codex](docs/INSTALL.md#codex) | Copy the Skill folder into the project's `.agents/skills/`. |
| [Claude Code](docs/INSTALL.md#claude) | Copy the Skill folder into the project's `.claude/skills/`. |
| [ChatGPT](docs/INSTALL.md#chatgpt) or [Claude with custom Skills](docs/INSTALL.md#claude) | Build and upload a [selective ZIP](docs/INSTALL.md#build-a-zip-for-one-skill) if the host and your workspace support it. |

### Try a Skill in Codex

With your receiving project beside the FSDP-Skills checkout, run these commands **from the receiving project**. They preserve an existing local copy.

```sh
mkdir -p .agents/skills
test ! -e .agents/skills/target-first-inference &&
  cp -R ../FSDP-Skills/skills/target-first-inference .agents/skills/
```

Select the Skill explicitly and try this prompt with your own inputs:

```text
$target-first-inference
Given my observations and constraints, what can I determine
about the decision contrast? Give its sharp bounds, compatible
witness states and any missing evidence needed to settle the decision.
```

[Installation and dependency guide](docs/INSTALL.md) · [Combining Skills](docs/INSTALL.md#customize-and-compose)

## All Skills

Expand a category below to see its linked Skill guides and short capability descriptions. The accompanying `SKILL.md` contains the complete activation guidance.

Source status records provenance; it does not rate model performance. Observe all **source only** restrictions before installation or redistribution.

<!-- BEGIN GENERATED SKILL DIRECTORY -->
**201 Skills across 14 categories.**

[Additional library Skills](#additional-library-skills) · [Agent reasoning and execution](#agent-reasoning-and-execution) · [Business and strategy](#business-and-strategy) · [Culture and creative practice](#culture-and-creative-practice) · [Engineering and systems](#engineering-and-systems) · [Knowledge and continuity](#knowledge-and-continuity) · [Learning and communication](#learning-and-communication) · [Mathematics and formal reasoning](#mathematics-and-formal-reasoning) · [Optimization and decisions](#optimization-and-decisions) · [Physics and scientific modeling](#physics-and-scientific-modeling) · [Professional applications](#professional-applications) · [Scientific discovery](#scientific-discovery) · [Software engineering](#software-engineering) · [Statistics and inference](#statistics-and-inference)

### Additional library Skills

<details>
<summary>Browse 3 Skills</summary>

- **[Adaptive File Recovery](skills/adaptive-file-recovery/README.md)** — Recover missing authorized files by adaptive source discovery, exact identity checks, verified bytes and format-aware acceptance. [SKILL.md](skills/adaptive-file-recovery/SKILL.md) · Admitted source
- **[Adaptive Interaction Design](skills/adaptive-interaction-design/README.md)** — Design adaptive conversation interaction for plans, progress, next steps, waits, branching, recovery, decisions, scientific/creative exploration, evidence, revisions, scoped approvals and artifacts. [SKILL.md](skills/adaptive-interaction-design/SKILL.md) · Admitted source
- **[Adaptive Reasoning Resource Manager](skills/adaptive-reasoning-resource-manager/README.md)** — Adapt reasoning workflow, retrieval, context fidelity, available tools, checkpoints and verification while completing substantial tasks. [SKILL.md](skills/adaptive-reasoning-resource-manager/SKILL.md) · Admitted source

[Back to categories](#all-skills)

</details>

### Agent reasoning and execution

<details>
<summary>Browse 12 Skills</summary>

- **[Adaptive Intellectual Effort](skills/adaptive-intellectual-effort/README.md)** — Select and adapt the next intellectual operation when a consequential task has competing reasoning bottlenecks, repeated unproductive attempts, or uncertain returns from more search, derivation, verification, invention or execution. [SKILL.md](skills/adaptive-intellectual-effort/SKILL.md) · Reconciled source
- **[Adaptive Semantic Compiler](skills/adaptive-semantic-compiler/README.md)** — Construct a receiver- and query-specific encoding, representation, generic interpretation protocol, decoder or permitted grounding mechanism for semantic communication between heterogeneous systems. [SKILL.md](skills/adaptive-semantic-compiler/SKILL.md) · Reconciled source
- **[Conversation Continuity Monitor](skills/conversation-continuity-monitor/README.md)** — Monitor observable conversation continuity risk, report actual Skill loading and use, preserve critical context, and trigger checkpoints before long-running work becomes difficult to resume. [SKILL.md](skills/conversation-continuity-monitor/SKILL.md) · Reconciled source
- **[Cross-Project Failure Miner](skills/cross-project-failure-miner/README.md)** — Analyze two or more distinct workflow failures, corrections, or stalled episodes across projects, teams, sessions, or versions, or conduct an explicitly requested historical failure-pattern survey. [SKILL.md](skills/cross-project-failure-miner/SKILL.md) · Reconciled source
- **[Epistemic Debt Tracker](skills/epistemic-debt-tracker/README.md)** — Track consequential unresolved knowledge across an ongoing multi-stage project when missing evidence, uncertain premises, or source gaps affect several downstream decisions. [SKILL.md](skills/epistemic-debt-tracker/SKILL.md) · Reconciled source
- **[Evidence to Action Translation](skills/evidence-to-action-translation/README.md)** — Convert a source-grounded finding, scientific result, competitor or market signal, benchmark, incident lesson, or research insight into a bounded decision or action proposal when the user explicitly asks what to do with it. [SKILL.md](skills/evidence-to-action-translation/SKILL.md) · Reconciled source
- **[Goal Proxy Drift Auditor](skills/goal-proxy-drift-auditor/README.md)** — Audit substantive goal-to-proxy drift when a multi-step project, experiment, automated workflow or report repeatedly claims success using milestones, checklists, passing tests, rankings or surrogate metrics that may not establish the owner's underlying outcome. [SKILL.md](skills/goal-proxy-drift-auditor/SKILL.md) · Reconciled source
- **[Obligation Graph Router](skills/obligation-graph-router/README.md)** — Represent a substantive decision, proof, implementation or research target whose success depends on nested AND/OR obligations and alternative legitimate routes. [SKILL.md](skills/obligation-graph-router/SKILL.md) · Reconciled source
- **[Reproducibility Capsule Builder](skills/reproducibility-capsule-builder/README.md)** — Build a bounded, source-grounded reproduction or rerun capsule for a specific software result, mathematical computation, scientific analysis, simulation, benchmark, or experiment being handed to another researcher, environment, account, or future session. [SKILL.md](skills/reproducibility-capsule-builder/SKILL.md) · Reconciled source
- **[Semantic Transformation Integrity](skills/semantic-transformation-integrity/README.md)** — Preserve consequential meaning when a user converts one source into a different representation, such as a scientific statement into executable specification, a model into structured data, a technical report into a contract, or a regulated document into another language or format. [SKILL.md](skills/semantic-transformation-integrity/SKILL.md) · Reconciled source
- **[skill optimizer](skills/skill-optimizer/README.md)** — Audit and diagnose Agent Skills: missing or excessive activation, conflicting versions, unavailable tools, overlapping capabilities, static quality and observed workflow failures. [SKILL.md](skills/skill-optimizer/SKILL.md) · Reconciled source
- **[Using Agent Skills](skills/using-agent-skills/README.md)** — Select and apply available Agent Skills by the concrete requested transformation, including explicit named Skill requests and ambiguous cross-domain routing. [SKILL.md](skills/using-agent-skills/SKILL.md) · Reconciled source

[Back to categories](#all-skills)

</details>

### Business and strategy

<details>
<summary>Browse 6 Skills</summary>

- **[Analyse de veille stratégique](skills/analyse-veille-strategique/README.md)** — Professional strategic intelligence (analyse de veille strategique, intelligence economique, اليقظة الاستراتيجية والذكاء الاقتصادي) for any authorized project, organization, market, product or public service. [SKILL.md](skills/analyse-veille-strategique/SKILL.md) · Admitted source
- **[Evidence-Led Entrepreneurial Product Discovery](skills/entrepreneurial-product-discovery/README.md)** — Construct and discriminate business offerings from a concrete customer problem when demand, willingness to commit, alternatives, deliverability and evidence quality change investment decisions. [SKILL.md](skills/entrepreneurial-product-discovery/SKILL.md) · Reconciled source
- **[Market Mechanism Discovery](skills/market-mechanism-discovery/README.md)** — Construct market or exchange mechanisms that change how participants allocate scarce resources, reveal information, coordinate commitments, pay, settle or share risk. [SKILL.md](skills/market-mechanism-discovery/SKILL.md) · Reconciled source
- **[Multi-Objective Decision Lens](skills/multi-objective-decision-lens/README.md)** — Analyze several feasible options when they advance different consequential objectives, trade off noncommensurable outcomes, or offer complementary secondary capabilities that one score or winner would hide. [SKILL.md](skills/multi-objective-decision-lens/SKILL.md) · Reconciled source
- **[Procurement & Offer Comparison](skills/procurement-and-offer-comparison/README.md)** — Construct a usable acquisition decision when real or supplied product, supplier, service or quotation offers differ in bundle contents, compatibility, all-in costs, quantity, availability, delivery windows, warranty, validity, cancellation or shared charges. [SKILL.md](skills/procurement-and-offer-comparison/SKILL.md) · Reconciled source
- **[Strategic Communication Judgment](skills/strategic-communication-judgment/README.md)** — Decide whether, when, where and how to communicate a consequential message in research, work, business, professional relationships, public or institutional contexts. [SKILL.md](skills/strategic-communication-judgment/SKILL.md) · Reconciled source

[Back to categories](#all-skills)

</details>

### Culture and creative practice

<details>
<summary>Browse 8 Skills</summary>

- **[Cinematic Scene Construction](skills/cinematic-scene-construction/README.md)** — Construct expressive audiovisual scenes, documentary sequences and editable shot/storyboard designs when framing, point of view, temporal ordering, sound, montage, rhythm, continuity or evidence provenance changes interpretation. [SKILL.md](skills/cinematic-scene-construction/SKILL.md) · Reconciled source
- **[Historical & Contextual Interpretation](skills/historical-contextual-interpretation/README.md)** — Reconstruct historically situated meanings, arguments, cultural categories, texts and practices when historical context, genre, audience, semantic drift, translation, reception or competing readings changes the interpretation. [SKILL.md](skills/historical-contextual-interpretation/SKILL.md) · Reconciled source
- **[Interactive Narrative & Game-System Design](skills/interactive-narrative-game-design/README.md)** — Construct playable narrative experiences when player choices, persistent world state, rules, discovery, resource commitments or consequences change what can happen later. [SKILL.md](skills/interactive-narrative-game-design/SKILL.md) · Reconciled source
- **[Linguistic Structure & Meaning](skills/linguistic-structure-and-meaning/README.md)** — Construct and discriminate linguistic structures and semantic readings when syntax, attachment, morphology, reference, scope, negation, modality or discourse context changes meaning. [SKILL.md](skills/linguistic-structure-and-meaning/SKILL.md) · Reconciled source
- **[Literary, Narrative & Aesthetic Reasoning](skills/literary-narrative-aesthetic-reasoning/README.md)** — Develop literary interpretations, narrative architectures, poetic and dramatic effects, and aesthetically meaningful creative alternatives. [SKILL.md](skills/literary-narrative-aesthetic-reasoning/SKILL.md) · Reconciled source
- **[Musical Structure & Composition](skills/musical-structure-and-composition/README.md)** — Compose and develop original musical material when motif, rhythm, harmony, texture, form, register, voice interaction or instrumentation determines the intended expressive effect. [SKILL.md](skills/musical-structure-and-composition/SKILL.md) · Reconciled source
- **[Scientific & Cultural Collection Stewardship](skills/scientific-cultural-collection-stewardship/README.md)** — Construct interpretive exhibits and stewardship architectures for scientific, historical, material, digital and cultural collections when object identity, provenance, uncertain attribution, derivation, community access, preservation or multilingual meaning changes what can be shown and understood. [SKILL.md](skills/scientific-cultural-collection-stewardship/SKILL.md) · Reconciled source
- **[Soundscape & Spatial Listening Design](skills/soundscape-and-spatial-listening-design/README.md)** — Construct original sound environments when auditory placement, foreground/background relations, timing, rhythm, silence, listener position or intelligibility affect an experience. [SKILL.md](skills/soundscape-and-spatial-listening-design/SKILL.md) · Reconciled source

[Back to categories](#all-skills)

</details>

### Engineering and systems

<details>
<summary>Browse 26 Skills</summary>

- **[Astronomical Observation Design](skills/astronomical-observation-design/README.md)** — Construct astronomical observing and inference strategies when exposure integration, temporal phase coverage, geometry, instrument zero points, visibility or competing physical signal hypotheses change what observations can distinguish. [SKILL.md](skills/astronomical-observation-design/SKILL.md) · Reconciled source
- **[Benign Formulation Design](skills/benign-formulation-design/README.md)** — Construct benign material and mixture formulations when composition, ingredient interactions, process conditions, competing functional properties or uncertain blending response change the attainable design. [SKILL.md](skills/benign-formulation-design/SKILL.md) · Reconciled source
- **[Biological Population Mechanisms](skills/biological-population-mechanisms/README.md)** — Construct and discriminate nonclinical life-cycle, demographic, benign ecological and abstract regulatory mechanisms when stage composition, census timing, resource competition, feedback or population heterogeneity changes a scientific result. [SKILL.md](skills/biological-population-mechanisms/SKILL.md) · Reconciled source
- **[Classical Information & Coding Design](skills/classical-information-and-coding-design/README.md)** — Construct classical information channels, error-correcting and erasure codes, zero-error codebooks, and information-theoretic bounds when noise, rate, redundancy, distinguishability or communication constraints matter. [SKILL.md](skills/classical-information-and-coding-design/SKILL.md) · Reconciled source
- **[Computational Geometry Synthesis](skills/computational-geometry-synthesis/README.md)** — Construct exact geometric intersections and motion certificates when coordinates, convex shape, orientation, contact, or continuous translation change a result. [SKILL.md](skills/computational-geometry-synthesis/SKILL.md) · Reconciled source
- **[Continuum Field & Variational Mechanics](skills/continuum-field-variational-mechanics/README.md)** — Construct continuum field equations, weak formulations, energy and flux certificates, interface laws, and boundary-dependent wave or modal responses. [SKILL.md](skills/continuum-field-variational-mechanics/SKILL.md) · Reconciled source
- **[Distributed Inference & Consensus](skills/distributed-inference-and-consensus/README.md)** — Construct exact distributed decisions and information-exchange designs when locally observed records, directed communication, timing or coordination requirements change what agents can collectively infer or agree upon. [SKILL.md](skills/distributed-inference-and-consensus/SKILL.md) · Reconciled source
- **[Ecological Intervention Design](skills/ecological-intervention-design/README.md)** — Construct benign habitat restoration, land/water stewardship and ecological intervention architectures when seasonal recovery, connectivity, competing functions or shared resources affect feasibility. [SKILL.md](skills/ecological-intervention-design/SKILL.md) · Reconciled source
- **[Electrical Network & Circuit Design](skills/electrical-network-circuit-design/README.md)** — Construct electrical circuit and network mechanisms when interconnection, impedance, source/load interaction, power, frequency or equivalent ports changes a result. [SKILL.md](skills/electrical-network-circuit-design/SKILL.md) · Reconciled source
- **[Energy & Exergy System Design](skills/energy-and-exergy-system-design/README.md)** — Construct energy-conversion and heat-integration architectures when thermal grade, entropy production, heat/work coupling, reservoir temperatures or recovery constraints change an attainable result. [SKILL.md](skills/energy-and-exergy-system-design/SKILL.md) · Reconciled source
- **[Engineering Tolerance Synthesis](skills/engineering-tolerance-synthesis/README.md)** — Construct manufacturing and assembly tolerance budgets when shared datum errors, stack-up signs, assembly adjustment, joint functional clearances or selectable process tolerances change feasibility. [SKILL.md](skills/engineering-tolerance-synthesis/SKILL.md) · Reconciled source
- **[Functional Spatial Layout Synthesis](skills/functional-spatial-layout-synthesis/README.md)** — Construct finite spatial arrangements and inclusive wayfinding when footprint, access ports, obstacles, shared clearances, route orientation or available sensory cues change feasible movement. [SKILL.md](skills/functional-spatial-layout-synthesis/SKILL.md) · Reconciled source
- **[Geospatial & Spatiotemporal Reasoning](skills/geospatial-spatiotemporal-reasoning/README.md)** — Construct spatially and temporally coherent inference from georeferenced points, rasters, polygons, trajectories, and directed transport networks. [SKILL.md](skills/geospatial-spatiotemporal-reasoning/SKILL.md) · Reconciled source
- **[Information Privacy & Disclosure](skills/information-privacy-and-disclosure/README.md)** — Construct privacy-preserving information mechanisms when useful disclosure, protected distinctions, neighboring worlds, correlated releases or adaptive transcript composition change a guarantee. [SKILL.md](skills/information-privacy-and-disclosure/SKILL.md) · Reconciled source
- **[Material Microstructure And Homogenization](skills/material-microstructure-and-homogenization/README.md)** — Derive effective constitutive properties from an admitted material microstructure or periodic cell when internal fields, interface compatibility, connectivity, anisotropy, or scale separation changes the answer. [SKILL.md](skills/material-microstructure-and-homogenization/SKILL.md) · Reconciled source
- **[Metrology & Measurement Design](skills/metrology-and-measurement-design/README.md)** — Construct measurement and calibration methods that recover a physical quantity with justified precision, even when sensors have unknown gain, offset, drift, correlated errors or limited resolution. [SKILL.md](skills/metrology-and-measurement-design/SKILL.md) · Reconciled source
- **[Multimodal Evidence Reconstruction](skills/multimodal-evidence-reconstruction/README.md)** — Reconstruct hidden events, temporal and spatial relations, and scientific quantities from complementary video, image, audio, scanned documents, telemetry or sensor observations that are incomplete, asynchronous or ambiguously associated. [SKILL.md](skills/multimodal-evidence-reconstruction/SKILL.md) · Reconciled source
- **[Nonlinear Constitutive Mechanics](skills/nonlinear-constitutive-mechanics/README.md)** — Construct nonlinear constitutive response and equilibrium when strain redistribution, tangent stiffness, phase mixtures or nonconvex stored energy change the result. [SKILL.md](skills/nonlinear-constitutive-mechanics/SKILL.md) · Reconciled source
- **[Optical System Synthesis](skills/optical-system-synthesis/README.md)** — Construct first-order optical systems and qualify their actual ray-transfer function when imaging, pupil/aperture, magnification, ray-angle constraints, field mapping or component order changes the result. [SKILL.md](skills/optical-system-synthesis/SKILL.md) · Reconciled source
- **[Physical Inverse Design](skills/physical-inverse-design/README.md)** — Construct a physical architecture, geometry, topology, material distribution or component allocation from a desired physical response and engineering constraints. [SKILL.md](skills/physical-inverse-design/SKILL.md) · Reconciled source
- **[Quantum Information & Channel Design](skills/quantum-information-channel-design/README.md)** — Construct and qualify quantum states, channels, measurements, entanglement witnesses, discrimination protocols, and error-correction or information-transfer operations under quantum-mechanical admissibility. [SKILL.md](skills/quantum-information-channel-design/SKILL.md) · Reconciled source
- **[Reaction Network Reasoning](skills/reaction-network-reasoning/README.md)** — Derive conservation relations, compatible reaction fluxes and discriminating measurements from stoichiometric, kinetic or tracer constraints. [SKILL.md](skills/reaction-network-reasoning/SKILL.md) · Reconciled source
- **[Signal & Inverse Operator Design](skills/signal-inverse-operator-design/README.md)** — Construct discrete signal-processing and inverse measurement operators when sampling, convolution, aliasing, frequency response, nuisance rejection or correlated noise changes target recoverability. [SKILL.md](skills/signal-inverse-operator-design/SKILL.md) · Reconciled source
- **[Simulation to Field Admission](skills/simulation-to-field-admission/README.md)** — Translate a mathematical, numerical, synthetic-data, or laboratory simulation result into a bounded real-measurement and field-evidence contract. [SKILL.md](skills/simulation-to-field-admission/SKILL.md) · Reconciled source
- **[Spectral Graph & Operator Design](skills/spectral-graph-and-operator-design/README.md)** — Construct spectral graph and operator designs when collective modes, diffusion, algebraic connectivity, edge placement or spectral thresholds change a scientific or engineering result. [SKILL.md](skills/spectral-graph-and-operator-design/SKILL.md) · Reconciled source
- **[Water Network Sensor Research](skills/water-network-sensor-research/README.md)** — Develop mathematically and operationally scoped sensing questions and prototype designs for intermittent water-distribution networks, early leak or event detection, and hydraulic observability. [SKILL.md](skills/water-network-sensor-research/SKILL.md) · Admitted source · **Source only (owner scope)**

[Back to categories](#all-skills)

</details>

### Knowledge and continuity

<details>
<summary>Browse 28 Skills</summary>

- **[Acceptance Evidence Trace](skills/acceptance-evidence-trace/README.md)** — Audit whether a substantial completed or in-progress multi-step deliverable, migration, research milestone, integration, or deployment preparation satisfies explicitly declared acceptance criteria. [SKILL.md](skills/acceptance-evidence-trace/SKILL.md) · Reconciled source
- **[Adaptive Frontier Orchestrator](skills/adaptive-frontier-orchestrator/README.md)** — Coordinate complementary scientific and engineering capabilities when a substantive research task has distinct dependencies. [SKILL.md](skills/adaptive-frontier-orchestrator/SKILL.md) · Admitted source
- **[Agent Collaboration Boundary](skills/agent-collaboration-boundary/README.md)** — Design a bounded exchange protocol when a user coordinates two or more actual agent sessions, ChatGPT accounts, Codex runs, or connected services that send tasks, instructions, results or acknowledgments to each other. [SKILL.md](skills/agent-collaboration-boundary/SKILL.md) · Reconciled source
- **[Artifact Delivery Integrity](skills/artifact-delivery-integrity/README.md)** — Verify an actual multi-file, multi-format, versioned or packaged deliverable, or investigate a disputed final file/link, after artifact creation. [SKILL.md](skills/artifact-delivery-integrity/SKILL.md) · Reconciled source
- **[Assumption Change Impact](skills/assumption-change-impact/README.md)** — Analyze a material change to a premise, mathematical assumption, model definition, data schema, measurement convention, or technical constraint after dependent conclusions or artifacts have already been produced. [SKILL.md](skills/assumption-change-impact/SKILL.md) · Reconciled source
- **[Authorization Scope Ledger](skills/authorization-scope-ledger/README.md)** — Reconcile the scope of multiple human approvals, amendments, revocations, subdelegations, and exclusions across a consequential multi-step workflow, especially when a later 'proceed' might be confused with broad permission. [SKILL.md](skills/authorization-scope-ledger/SKILL.md) · Reconciled source
- **[Context Continuity](skills/context-continuity/README.md)** — Recover prior results, decisions and files across authorized conversations, projects, Library, connected sources and selected local exports. [SKILL.md](skills/context-continuity/SKILL.md) · Reconciled source
- **[Context Engineering](skills/context-engineering/README.md)** — Select, preserve and correctly utilize task-relevant context in sustained scientific, software, writing or other work. [SKILL.md](skills/context-engineering/SKILL.md) · Reconciled source
- **[Conversation Context Recovery](skills/conversation-context-recovery/README.md)** — Recover substantive work from exports, handoffs and accessible project conversations. [SKILL.md](skills/conversation-context-recovery/SKILL.md) · Reconciled source
- **[Cross-Account Evidence Transfer](skills/cross-account-evidence-transfer/README.md)** — Prepare, receive, or reconcile a source-grounded Portable Knowledge Handoff (PKH) within a ChatGPT account or across accounts, chats, disconnected projects, or environments. [SKILL.md](skills/cross-account-evidence-transfer/SKILL.md) · Reconciled source
- **[Cross-Artifact Consistency Auditor](skills/cross-artifact-consistency-auditor/README.md)** — Audit semantic consistency among two or more related documents, spreadsheets, figures, release notes, source specifications, evidence records, or versioned deliverables that describe the same system, study, decision, or result. [SKILL.md](skills/cross-artifact-consistency-auditor/SKILL.md) · Reconciled source
- **[Environment Capability Engineer](skills/environment-capability-engineer/README.md)** — Discover the actual capabilities, interfaces, prerequisites and limits of the current agent environment, and construct a lawful functional substitute when a needed operation is unavailable. [SKILL.md](skills/environment-capability-engineer/SKILL.md) · Reconciled source
- **[Evidence Claim Lineage](skills/evidence-claim-lineage/README.md)** — Trace a consequential claim across multiple conflicting, derived, repeated, or versioned sources. [SKILL.md](skills/evidence-claim-lineage/SKILL.md) · Reconciled source
- **[Feedback to Method Memory](skills/feedback-to-method-memory/README.md)** — Convert an attributable user correction or useful observed outcome into a reusable, optional task-operation cue with its trigger, evidence, consequence, failure boundary and responsible Skill or project. [SKILL.md](skills/feedback-to-method-memory/SKILL.md) · Reconciled source
- **[Goal Continuation Sentinel](skills/goal-continuation-sentinel/README.md)** — Check consequential next-step recommendations in sustained projects or research before proposing or changing direction, especially when an enabling example or local success risks replacing the parent deliverable, at side-mission entry/exit, nested detours, milestones, repeated deferrals, or when assistant-generated choices may displace the owner goal. [SKILL.md](skills/goal-continuation-sentinel/SKILL.md) · Reconciled source
- **[Long-Horizon Executor](skills/long-horizon-executor/README.md)** — Execute and resume substantial multi-step work across any project or conversation with dependency-aware tasks, evidence-backed completion, blocker routing, bounded autonomy, and truthful handoffs. [SKILL.md](skills/long-horizon-executor/SKILL.md) · Reconciled source
- **[Operational State Reconciler](skills/operational-state-reconciler/README.md)** — Reconcile two or more conflicting dated task, milestone, project, experiment, or authorization status records from handoffs, roadmaps, receipts, sources, or owner decisions. [SKILL.md](skills/operational-state-reconciler/SKILL.md) · Reconciled source
- **[Preserve First Repair](skills/preserve-first-repair/README.md)** — Repair or plan a repair to an existing partly verified proof, model, dataset, workflow, document, schedule or codebase when a concrete defect must be corrected without losing warranted properties, interfaces or hard constraints. [SKILL.md](skills/preserve-first-repair/SKILL.md) · Reconciled source
- **[Reversible Change Checkpoint](skills/reversible-change-checkpoint/README.md)** — Prepare a bounded change-and-rollback capsule before authorized related mutations across files, Skills, configs, documents, accounts or other dependent surfaces where one change may invalidate another. [SKILL.md](skills/reversible-change-checkpoint/SKILL.md) · Reconciled source
- **[Shared Assumption Challenger](skills/shared-assumption-challenger/README.md)** — Identify consequential shared assumptions behind apparently independent agreeing sources, reviewers, implementations, simulations or measurements, and design an admissible challenger that changes the disputed premise. [SKILL.md](skills/shared-assumption-challenger/SKILL.md) · Reconciled source
- **[Skill Library Governor](skills/skill-library-governor/README.md)** — Govern a multi-Skill library only when the user asks to balance and modernize a portfolio, reconcile overlapping capabilities, choose canonical owners, coordinate versions across projects, merge or retire duplicates, or adapt the library after evidence of repeated routing failures. [SKILL.md](skills/skill-library-governor/SKILL.md) · Reconciled source
- **[SkillCoach](skills/skillcoach/README.md)** — Evaluate and improve an agent's use of concrete SKILL.md workflows using evidence-grounded rubrics. [SKILL.md](skills/skillcoach/SKILL.md) · Reconciled source
- **[Source Coverage Cartographer](skills/source-coverage-cartographer/README.md)** — Audit coverage of a declared project, account, repository, literature set, Library collection or multi-archive history when the user explicitly requests broad or exhaustive discovery. [SKILL.md](skills/source-coverage-cartographer/SKILL.md) · Reconciled source
- **[Source Mining and Transfer](skills/source-mining-and-transfer/README.md)** — Mine authorized papers, repositories, standards, datasets, patents, reports, incidents and prior work for transferable mechanisms, proof functions, methods, negative results and opportunities. [SKILL.md](skills/source-mining-and-transfer/SKILL.md) · Reconciled source
- **[Temporal Attribution Auditor](skills/temporal-attribution-auditor/README.md)** — Examine consequential event-order claims when a purported intervention, publication, approval, observation or measurement is said to have enabled or caused a later result. [SKILL.md](skills/temporal-attribution-auditor/SKILL.md) · Reconciled source
- **[Tool Action Preflight](skills/tool-action-preflight/README.md)** — Resolve a consequential uncertainty about whether an external tool action can actually be performed in the current host, account, connection, permission and authorization scope. [SKILL.md](skills/tool-action-preflight/SKILL.md) · Reconciled source
- **[Tool Contract Drift Diff](skills/tool-contract-drift-diff/README.md)** — Compare an older and a current tool, connector, MCP, API, Codex, browser, or agent capability contract when a previously expected workflow is failing or must migrate across versions or hosts. [SKILL.md](skills/tool-contract-drift-diff/SKILL.md) · Reconciled source
- **[Untrusted Source Boundary](skills/untrusted-source-boundary/README.md)** — Analyze the boundary between untrusted retrieved content and instructions when a user wants to incorporate a web page, repository README, retrieved file, log, connector result, or tool-supplied prompt into an agent's operational workflow. [SKILL.md](skills/untrusted-source-boundary/SKILL.md) · Reconciled source

[Back to categories](#all-skills)

</details>

### Learning and communication

<details>
<summary>Browse 6 Skills</summary>

- **[Adaptive Diagnostic Learning](skills/adaptive-diagnostic-learning/README.md)** — Develop understanding through adaptive questions, rival error explanations, targeted instruction and fresh transfer. [SKILL.md](skills/adaptive-diagnostic-learning/SKILL.md) · Reconciled source
- **[Curriculum and Training Design](skills/curriculum-and-training-design/README.md)** — Construct usable courses, workshops and training packets when several learning objectives, session limits, available resources, differentiated entry routes, localized materials and independent assessment need to fit one delivery plan. [SKILL.md](skills/curriculum-and-training-design/SKILL.md) · Reconciled source
- **[Human Writing Craft](skills/human-writing-craft/README.md)** — Use when drafting, rewriting, editing, reviewing, or coaching natural, precise, audience-aware prose in Arabic, English, French, and other supported languages. [SKILL.md](skills/human-writing-craft/SKILL.md) · Reconciled source
- **[Multilingual Localization & Terminology](skills/multilingual-localization-terminology/README.md)** — Construct localized multilingual products, interfaces, technical explanations and creative materials when recurring concept identity, operational states, locale-specific language, layout or terminology consistency materially changes meaning. [SKILL.md](skills/multilingual-localization-terminology/SKILL.md) · Reconciled source
- **[الرسم التقني والإخراج العربي الاحترافي](skills/technical-diagram-and-arabic-publishing/README.md)** — Produce and repair educational and technical illustrations, scientific cutaways, reusable clip art, and source-bound image integration. [SKILL.md](skills/technical-diagram-and-arabic-publishing/SKILL.md) · Admitted source
- **[Visual Explanation & Information Design](skills/visual-explanation-and-info-design/README.md)** — Construct a visual representation that makes a scientific, statistical, causal, temporal, spatial or conceptual distinction recoverable by a particular audience. [SKILL.md](skills/visual-explanation-and-info-design/SKILL.md) · Reconciled source

[Back to categories](#all-skills)

</details>

### Mathematics and formal reasoning

<details>
<summary>Browse 14 Skills</summary>

- **[Algebraic Elimination & Invariants](skills/algebraic-elimination-and-invariants/README.md)** — Construct exact polynomial relations when hidden variables, coupled equations, invariants or nonlinear observation histories conceal structure; also construct certified outer parameter and target regions for shared nonlinear polynomial calibration constraints with hard error bands. [SKILL.md](skills/algebraic-elimination-and-invariants/SKILL.md) · Reconciled source
- **[Algebraic Proof Certificates](skills/algebraic-proof-certificates/README.md)** — Construct and verify exact rational polynomial identities, weighted sum-of-squares and sign-constrained algebraic proof certificates when a mathematical inequality or invariant needs an inspectable executable argument. [SKILL.md](skills/algebraic-proof-certificates/SKILL.md) · Reconciled source
- **[Algebraic Structure And Exactness](skills/algebraic-structure-and-exactness/README.md)** — Construct algebraic decompositions, equivariant lifts, splitting or nonsplitting witnesses, universal-property factorizations, and exactness or homology changes when a group action, ring/module structure, field characteristic, quotient, functor, or coefficient change matters. [SKILL.md](skills/algebraic-structure-and-exactness/SKILL.md) · Reconciled source
- **[Algorithmic Design & Complexity](skills/algorithmic-design-and-complexity/README.md)** — Construct algorithms and their resource/correctness arguments when the computational model, decomposition, parameter dependence, reductions, adversary lower bounds or approximation guarantees change the answer. [SKILL.md](skills/algorithmic-design-and-complexity/SKILL.md) · Reconciled source
- **[Arithmetic Structure And Obstructions](skills/arithmetic-structure-and-obstructions/README.md)** — Construct exact arithmetic obstructions, counting identities with explicit error bounds, and number-theoretic witnesses when integrality, congruences, divisibility, prime powers, algebraic integer norms, or ideal versus element factorization changes the conclusion. [SKILL.md](skills/arithmetic-structure-and-obstructions/SKILL.md) · Reconciled source
- **[Certified Numerical Linear Algebra](skills/certified-numerical-linear-algebra/README.md)** — Construct rigorous matrix-computation certificates when residuals, ill-conditioning, scaling, preconditioning, uncertain coefficients or a target-specific error changes a scientific or engineering conclusion. [SKILL.md](skills/certified-numerical-linear-algebra/SKILL.md) · Reconciled source
- **[Computational Science & Numerical Discovery](skills/computational-numerical-discovery/README.md)** — Discover mathematical and scientific structure through numerical exploration, parameter continuation, refinement contrasts, invariant and law conjecture, dimensionally constrained symbolic discovery, and validated bounds. [SKILL.md](skills/computational-numerical-discovery/SKILL.md) · Reconciled source
- **[Extremal Combinatorial Reasoning](skills/extremal-combinatorial-reasoning/README.md)** — Construct sharp extremal bounds, realizability obstructions and extremal or near-extremal structures for finite set systems, graphs and forbidden configurations when shadows, compression, double counting, incidence or local-to-global combinatorial constraints change what is attainable. [SKILL.md](skills/extremal-combinatorial-reasoning/SKILL.md) · Reconciled source
- **[Formal Program Transformation](skills/formal-program-transformation/README.md)** — Construct and verify semantically equivalent executable transformations when arithmetic width, definedness, evaluation order or bounded grammar changes correctness. [SKILL.md](skills/formal-program-transformation/SKILL.md) · Reconciled source
- **[Formal Proof Meaning Auditor](skills/formal-proof-meaning-auditor/README.md)** — Audit whether a formally checked or claimed mathematical proof establishes the researcher's intended theorem rather than only a changed, weaker, vacuous, or differently axiomatized statement. [SKILL.md](skills/formal-proof-meaning-auditor/SKILL.md) · Reconciled source
- **[Functional Analytic Operator Reasoning](skills/functional-analytic-operator-reasoning/README.md)** — Derive functional-analytic conclusions when topology, norm, completeness, weak versus strong convergence, compactness, spectrum, operator ranges, duality, or infinite-dimensional limits determine a result. [SKILL.md](skills/functional-analytic-operator-reasoning/SKILL.md) · Reconciled source
- **[Geometric & Topological Structure](skills/geometric-topological-structure/README.md)** — Construct geometry- or topology-sensitive invariants, explicit cycles, homology witnesses, and certified transformations when connectivity, holes, orientation, metric distortion, quotient structure or invariance under a map changes a mathematical or scientific result. [SKILL.md](skills/geometric-topological-structure/SKILL.md) · Reconciled source
- **[Model Theoretic Logic Reasoning](skills/model-theoretic-logic-reasoning/README.md)** — Construct model-theoretic witnesses, expressibility limits, interpretations and logical countermodels when signature, quantifier rank, domain size, satisfaction, compactness or elementary equivalence changes a mathematical conclusion. [SKILL.md](skills/model-theoretic-logic-reasoning/SKILL.md) · Reconciled source
- **[Optimization & Duality Certificates](skills/optimization-duality-certificates/README.md)** — Construct optimization models and globally valid optimality, infeasibility or suboptimality certificates using primal-dual relations, separating inequalities, relaxation, decomposition and exact witnesses. [SKILL.md](skills/optimization-duality-certificates/SKILL.md) · Reconciled source

[Back to categories](#all-skills)

</details>

### Optimization and decisions

<details>
<summary>Browse 11 Skills</summary>

- **[Argumentation And Defeasible Reasoning](skills/argumentation-and-defeasible-reasoning/README.md)** — Construct and discriminate interacting argument structures when counterarguments, rebuttal, undercutting evidence, incompatible conclusions, reinstatement or multiple defensible positions change the answer. [SKILL.md](skills/argumentation-and-defeasible-reasoning/SKILL.md) · Reconciled source
- **[Collective Constraint Feasibility](skills/collective-constraint-feasibility/README.md)** — Analyze a scheduling, allocation, assignment or resource-sharing problem when individually or pairwise feasible requirements may be jointly infeasible. [SKILL.md](skills/collective-constraint-feasibility/SKILL.md) · Reconciled source
- **[Cooperative Coalition & Bargaining Design](skills/cooperative-coalition-and-bargaining-design/README.md)** — Construct cooperative allocations, coalition-stability certificates and feasible agreement repairs when participants can jointly leave an agreement or create shared transferable value. [SKILL.md](skills/cooperative-coalition-and-bargaining-design/SKILL.md) · Reconciled source
- **[Economic Choice & Welfare Reasoning](skills/economic-choice-and-welfare-reasoning/README.md)** — Construct and challenge economic preference, budget, demand and welfare arguments from explicit choices and feasible alternatives. [SKILL.md](skills/economic-choice-and-welfare-reasoning/SKILL.md) · Reconciled source
- **[Financial Statement Reasoning](skills/financial-statement-reasoning/README.md)** — Construct financially coherent accrual, cash-flow and balance-sheet reasoning from transactions, stock-flow identities and payment timing. [SKILL.md](skills/financial-statement-reasoning/SKILL.md) · Reconciled source
- **[Inventory & Production System Design](skills/inventory-production-system-design/README.md)** — Construct inventory, replenishment and small production policies when stock availability, lead times, uncertain and coupled demand or supply, shared capacity, order timing and terminal stock change a decision. [SKILL.md](skills/inventory-production-system-design/SKILL.md) · Reconciled source
- **[Network Resilience & Design](skills/network-resilience-and-design/README.md)** — Construct and certify capacitated network designs when connectivity, capacity bottlenecks, failure scenarios and shared pre-failure augmentations change service. [SKILL.md](skills/network-resilience-and-design/SKILL.md) · Reconciled source
- **[Optimal Transport & Matching](skills/optimal-transport-and-matching/README.md)** — Construct finite mass couplings, transport plans, assignment matches and sharp dependence bounds when marginal distributions, forbidden pairs or pair-dependent cost change a result. [SKILL.md](skills/optimal-transport-and-matching/SKILL.md) · Reconciled source
- **[Process Mining & Operational Discovery](skills/process-mining-and-operational-discovery/README.md)** — Reconstruct and improve actual operational processes from timestamped multi-object event records when activity ordering, lifecycle, resource contention, synchronization, logging delays or object projection can change the diagnosis. [SKILL.md](skills/process-mining-and-operational-discovery/SKILL.md) · Reconciled source
- **[Queueing & Service System Design](skills/queueing-service-system-design/README.md)** — Construct prospective service-system and queueing models when stochastic arrivals, service-time variation, congestion, waiting, admission, throughput, routing or server capacity change a decision. [SKILL.md](skills/queueing-service-system-design/SKILL.md) · Reconciled source
- **[Strategic Game & Equilibrium Reasoning](skills/strategic-game-equilibrium-reasoning/README.md)** — Construct strategic equilibria, deviation witnesses, information-dependent strategies and conditional interventions in interacting-agent models. [SKILL.md](skills/strategic-game-equilibrium-reasoning/SKILL.md) · Reconciled source

[Back to categories](#all-skills)

</details>

### Physics and scientific modeling

<details>
<summary>Browse 8 Skills</summary>

- **[Active Behavior Model Learning](skills/active-behavior-model-learning/README.md)** — Discover executable predictive state models of an unknown system from its input/output histories and actively chosen experiments. [SKILL.md](skills/active-behavior-model-learning/SKILL.md) · Reconciled source
- **[Asymptotic & Perturbation Analysis](skills/asymptotic-perturbation-analysis/README.md)** — Construct asymptotic and perturbation arguments when small or large parameters, competing scales, degenerate balances, nonuniform limits, boundary or initial layers, or order-of-limits changes determine a scientific result. [SKILL.md](skills/asymptotic-perturbation-analysis/SKILL.md) · Reconciled source
- **[Discrete Event Supervisory Synthesis](skills/discrete-event-supervisory-synthesis/README.md)** — Construct supervisory policies for finite discrete-event plants when uncontrollable events, illegal states, blocking, completion, partial state observation, or coordinated machine/workflow behavior changes admissible execution. [SKILL.md](skills/discrete-event-supervisory-synthesis/SKILL.md) · Reconciled source
- **[Dynamical Stability & Reachability](skills/dynamical-stability-and-reachability/README.md)** — Construct stability, invariance, switching and reachable-set certificates for dynamical systems. [SKILL.md](skills/dynamical-stability-and-reachability/SKILL.md) · Reconciled source
- **[Feedback Control Synthesis](skills/feedback-control-synthesis/README.md)** — Construct realizable feedback controllers, observers, reference tracking and actuator-feasibility certificates when sensing, actuation, unstable modes or disturbance rejection change an engineering result. [SKILL.md](skills/feedback-control-synthesis/SKILL.md) · Reconciled source
- **[Model Composition & Co-Simulation](skills/model-composition-and-co-simulation/README.md)** — Construct coupled scientific models or co-simulations when subsystems exchange quantities, information, events or feedback. [SKILL.md](skills/model-composition-and-co-simulation/SKILL.md) · Reconciled source
- **[Multiscale Model Reduction](skills/multiscale-model-reduction/README.md)** — Construct and assess reduced dynamical models when hidden states, scale separation, memory, conservation, stability or regime-dependent closure changes scientific predictions. [SKILL.md](skills/multiscale-model-reduction/SKILL.md) · Reconciled source
- **[Structure-Preserving Scientific Learning](skills/structure-preserving-scientific-learning/README.md)** — Construct data-fitted scientific operators, surrogates and mechanism models when conservation, positivity, equivariance, admissibility or dynamical structure must hold beyond training samples. [SKILL.md](skills/structure-preserving-scientific-learning/SKILL.md) · Reconciled source

[Back to categories](#all-skills)

</details>

### Professional applications

<details>
<summary>Browse 11 Skills</summary>

- **[Commitment-Aware Logistics](skills/commitment-aware-logistics/README.md)** — Construct or repair a practical itinerary, appointment sequence, multi-stop errand, pickup, travel or operational day when confirmed commitments, current location/time, travel bounds, availability windows, dependencies, completed tasks, uncertain bookings or changing conditions affect whether the plan can actually be followed, including document-acquisition and validity windows at a filing appointment. [SKILL.md](skills/commitment-aware-logistics/SKILL.md) · Reconciled source
- **[Community Mediation & Institutional Dialogue](skills/community-mediation-and-dialogue/README.md)** — Construct voluntary dialogue and mediation procedures when conflicting interests, misunderstanding, representation gaps or competing institutional duties block a shared practical decision. [SKILL.md](skills/community-mediation-and-dialogue/SKILL.md) · Reconciled source
- **[csv data summarizer](skills/csv-data-summarizer/README.md)** — Profile, summarize, or visualize CSV data for a requested analysis. [SKILL.md](skills/csv-data-summarizer/SKILL.md) · Reconciled source
- **[Human-Centered Service Architecture](skills/human-centered-service-architecture/README.md)** — Construct end-to-end human-centered products and services when the useful outcome depends on multiple participant roles, channels, frontstage/backstage handoffs, resource commitments and recoverable failure. [SKILL.md](skills/human-centered-service-architecture/SKILL.md) · Reconciled source
- **[Multi-Format Deliverable Production](skills/multi-format-deliverable-production/README.md)** — Construct coordinated multi-format deliverables from a shared evidence and content base when editable documents, spreadsheets, slides, exports, visual assets, localized variants or media must remain semantically coherent through production and revision. [SKILL.md](skills/multi-format-deliverable-production/SKILL.md) · Reconciled source
- **[Normative & Institutional Reasoning](skills/normative-institutional-reasoning/README.md)** — Construct and analyze normative arguments and institutional rules when obligations, permissions, prohibitions, rights, exceptions, procedural authority, competing principles or uncertain applicability change a decision. [SKILL.md](skills/normative-institutional-reasoning/SKILL.md) · Reconciled source
- **[Organizational Learning & Change](skills/organizational-learning-and-change/README.md)** — Construct organizational learning and institutional implementation mechanisms when a formally reasonable rule, service promise or reported improvement fails to become reliable practice. [SKILL.md](skills/organizational-learning-and-change/SKILL.md) · Reconciled source
- **[Physical Prototyping & Fabrication](skills/physical-prototyping-fabrication/README.md)** — Construct benign physical mockups, repairable assembly and circular product architectures when manufacturing sequence, tools, access, reversibility, service events or material recovery change realization. [SKILL.md](skills/physical-prototyping-fabrication/SKILL.md) · Reconciled source
- **[Procedural Case Navigation](skills/procedural-case-navigation/README.md)** — Construct a usable case-specific path through an existing administrative or institutional procedure when eligibility, official requirements, alternative evidence, deadlines, jurisdiction, missing records, pending decisions or multiple channels affect lawful completion. [SKILL.md](skills/procedural-case-navigation/SKILL.md) · Reconciled source
- **[Procedural Craft & Pattern Design](skills/procedural-craft-and-pattern-design/README.md)** — Construct original modular craft patterns and generative forms when motif grammar, symmetry, adjacency, seams, material inventory or assembly constraints change the design. [SKILL.md](skills/procedural-craft-and-pattern-design/SKILL.md) · Reconciled source
- **[Research-to-Application Compiler](skills/research-to-application-compiler/README.md)** — Construct a functional application architecture from a scientific finding, mathematical result, algorithm, physical mechanism or research prototype. [SKILL.md](skills/research-to-application-compiler/SKILL.md) · Reconciled source

[Back to categories](#all-skills)

</details>

### Scientific discovery

<details>
<summary>Browse 31 Skills</summary>

- **[As-Of Evidence Eligibility](skills/as-of-evidence-eligibility/README.md)** — Assess whether a particular source claim, dataset value, document revision or observed fact was actually available and semantically usable at a specified historical decision time, outside any one domain's proprietary vintage rules. [SKILL.md](skills/as-of-evidence-eligibility/SKILL.md) · Reconciled source
- **[BeCreative](skills/be-creative/README.md)** — Generate and develop creative concepts, scientific hypotheses, technical mechanisms, writing ideas and useful alternatives. [SKILL.md](skills/be-creative/SKILL.md) · Reconciled source
- **[Benchmark Integrity Diagnosis](skills/benchmark-integrity-diagnosis/README.md)** — Diagnose existing measured comparisons, performance tests, simulations or model evaluations when a claimed gain, regression, scaling limit, bottleneck or real-world advantage may be misleading. [SKILL.md](skills/benchmark-integrity-diagnosis/SKILL.md) · Reconciled source
- **[Certified Generative Observer](skills/certified-generative-observer/README.md)** — Develop a reusable scientific concept, abstraction, observer, invariant, or intermediate lemma when several related research questions share a structural or proof bottleneck and the user wants distinct downstream consequences with an explicit soundness bridge back to the original problem. [SKILL.md](skills/certified-generative-observer/SKILL.md) · Reconciled source
- **[Constraint-Guided Constructive Synthesis](skills/constraint-guided-constructive-synthesis/README.md)** — Construct mathematical objects, formulas, algorithms, rules or mechanisms whose desired properties are known but whose realization is not. [SKILL.md](skills/constraint-guided-constructive-synthesis/SKILL.md) · Reconciled source
- **[Project Discovery](skills/discover-project-ideas/README.md)** — Discover and develop ideas for a project from supplied materials, accessible prior work, or cross-domain analogies. [SKILL.md](skills/discover-project-ideas/SKILL.md) · Reconciled source
- **[Dry-Lab Discovery & Commercial Audit](skills/dry-lab-breakthrough-and-cfo-auditor/README.md)** — Develop and assess scientific or technical inventions with local derivations, simulations and executable checks; add venture and financial analysis only for commercial or investment questions. [SKILL.md](skills/dry-lab-breakthrough-and-cfo-auditor/SKILL.md) · Reconciled source
- **[Experiment Comparison Contract](skills/experiment-comparison-contract/README.md)** — Specify a defensible prospective comparison of methods, agents, prompts, tools, products or workflows when a user wants to determine whether an intervention made a difference. [SKILL.md](skills/experiment-comparison-contract/SKILL.md) · Reconciled source
- **[Frontier Scientific Discovery Protocol](skills/frontier-scientific-discovery-protocol/README.md)** — Develop frontier scientific and mathematical questions, unconventional hypotheses, proofs, constructive mechanisms, new representations, hidden invariants and interdisciplinary transfers, particularly in mathematics, quantum physics, gravitation, cosmology and astrophysics. [SKILL.md](skills/frontier-scientific-discovery-protocol/SKILL.md) · Reconciled source
- **[FSDP Causal Discovery](skills/fsdp-causal-discovery/README.md)** — Design and assess FSDP causal method comparisons when the question is whether a user-controllable change improves creative or cognitive outcomes over strong direct use. [SKILL.md](skills/fsdp-causal-discovery/SKILL.md) · Reconciled source
- **[FSDP Creativity First](skills/fsdp-creativity-first/README.md)** — Develop scientific questions, mechanisms, representations, constructions and useful consequences in FSDP. [SKILL.md](skills/fsdp-creativity-first/SKILL.md) · Reconciled source
- **[FSDP Lab Router](skills/fsdp-lab-router/README.md)** — Resume FSDP work, reconcile competing handoffs or source versions, select the next consequential research or named development lane, restore a Skill Library development mission after a demonstration detour, or recover an assessed finding when a real capability or input changes. [SKILL.md](skills/fsdp-lab-router/SKILL.md) · Reconciled source
- **[FSDP Observability Design](skills/fsdp-observability-design/README.md)** — Design discriminating observations, measurements or interventions for a specified target when current evidence leaves a consequential ambiguity. [SKILL.md](skills/fsdp-observability-design/SKILL.md) · Reconciled source
- **[FSDP Skill Evaluation](skills/fsdp-skill-evaluation/README.md)** — Evaluate changes to FSDP creativity skills, prompts, routing and measurement-design operations. [SKILL.md](skills/fsdp-skill-evaluation/SKILL.md) · Reconciled source
- **[FSDP Source Provenance](skills/fsdp-source-provenance/README.md)** — Use for FSDP lane N paper lookup, citations, source identity, revision dates, bibliographic mismatches, closest-prior mechanism comparison, raw-source hashes, leakage prevention, or provenance audits supporting a named D decision. [SKILL.md](skills/fsdp-source-provenance/SKILL.md) · Reconciled source
- **[Gap to Innovation](skills/gap-to-innovation/README.md)** — Diagnose a concrete existing system, theory, product, service or workflow and turn an evidenced or plausible limitation, blocked function or conflict into a materially different capability. [SKILL.md](skills/gap-to-innovation/SKILL.md) · Reconciled source
- **[Idea Refine](skills/idea-refine/README.md)** — Refine a supplied idea, hypothesis, mathematical construction, engineering mechanism, process or product concept by improving its actual function, assumptions, representation or structure. [SKILL.md](skills/idea-refine/SKILL.md) · Reconciled source
- **[Independent Scientific Advisor & Reviewer](skills/independent-scientific-advisor-reviewer/README.md)** — Evaluate an existing scientific claim, mathematical proof, model, manuscript, computational or experimental result, or research direction whose value depends on evidence. [SKILL.md](skills/independent-scientific-advisor-reviewer/SKILL.md) · Reconciled source
- **[Interview Me](skills/interview-me/README.md)** — Clarify a user's materially uncertain intent, success criteria, preferences or binding constraints before consequential work, or conduct a genuinely requested exploratory interview. [SKILL.md](skills/interview-me/SKILL.md) · Reconciled source
- **[Mechanism Bridge Validator](skills/mechanism-bridge-validator/README.md)** — Construct and qualify a functional mechanism transfer between distinct systems or disciplines. [SKILL.md](skills/mechanism-bridge-validator/SKILL.md) · Reconciled source
- **[Qualitative Mechanism Discovery](skills/qualitative-mechanism-discovery/README.md)** — Construct revisable explanatory mechanisms from consented interviews, observations, documents, case histories, or qualitative research findings. [SKILL.md](skills/qualitative-mechanism-discovery/SKILL.md) · Reconciled source
- **[Recursive Scientific Inquiry](skills/recursive-scientific-inquiry/README.md)** — Guide sustained, multi-turn scientific or mathematical inquiry by preserving verified findings, rejected branches, changed assumptions, and the next consequential research question. [SKILL.md](skills/recursive-scientific-inquiry/SKILL.md) · Reconciled source
- **[Representation Escape](skills/representation-escape/README.md)** — Develop a genuinely new admissible representation, primitive, observable or operation when an existing scientific, mathematical or engineering language cannot express a consequential goal. [SKILL.md](skills/representation-escape/SKILL.md) · Reconciled source
- **[Research Frontier Selector](skills/research-frontier-selector/README.md)** — Select a scientifically consequential next question among several viable research branches when a user asks where to focus after a result, obstruction or open investigation. [SKILL.md](skills/research-frontier-selector/SKILL.md) · Reconciled source
- **[Scenario & Oracle Engineering](skills/scenario-oracle-engineering/README.md)** — Construct scientifically discriminating test scenarios and scoped correctness oracles when full expected answers are unavailable, costly, or insufficient. [SKILL.md](skills/scenario-oracle-engineering/SKILL.md) · Reconciled source
- **[Scientific Dataset & Ground Truth Engineering](skills/scientific-dataset-engineering/README.md)** — Design and construct scientific datasets, observation schemas, sampling and collection plans, synthetic data generators, reference-label protocols and evidence partitions from a research or engineering objective. [SKILL.md](skills/scientific-dataset-engineering/SKILL.md) · Reconciled source
- **[Scientific Experiment Architect](skills/scientific-experiment-architect/README.md)** — Invent and design scientific experiments that reveal a mechanism, distinguish hypotheses, estimate a law, or expose a hidden relation. [SKILL.md](skills/scientific-experiment-architect/SKILL.md) · Reconciled source
- **[Scientific Reference Guard (Experimental)](skills/scientific-reference-guard/README.md)** — Experimental opt-in tool for verifying whether a candidate cited work is linked to the raw bibliography of a specific historical manuscript version. [SKILL.md](skills/scientific-reference-guard/SKILL.md) · Admitted source · **Source only (owner scope)**
- **[Skill Supply-Chain Intake](skills/skill-supply-chain-intake/README.md)** — Perform a bounded security and provenance intake of a third-party Agent Skill, repository, ZIP package, update, or cross-client Skill import when the user plans to adopt, install, or materially trust it. [SKILL.md](skills/skill-supply-chain-intake/SKILL.md) · Reconciled source
- **[Target First Inference](skills/target-first-inference/README.md)** — Use when a task asks whether an action ranking, fault, scientific quantity, or other target can be determined from incomplete observations or shared hidden variables, or asks for a measurement that would distinguish compatible alternatives. [SKILL.md](skills/target-first-inference/SKILL.md) · Reconciled source
- **[Three Layer Semantic Learnability](skills/three-layer-semantic-learnability/README.md)** — Separate law or structural identifiability, query-answer identifiability and observed receiver learnability in heterogeneous semantic transfer. [SKILL.md](skills/three-layer-semantic-learnability/SKILL.md) · Admitted source · **Source only (owner scope)**

[Back to categories](#all-skills)

</details>

### Software engineering

<details>
<summary>Browse 24 Skills</summary>

- **[API And Interface Design](skills/api-and-interface-design/README.md)** — Guides stable API and interface design. [SKILL.md](skills/api-and-interface-design/SKILL.md) · Reconciled source
- **[Browser Testing With Devtools](skills/browser-testing-with-devtools/README.md)** — Test browser-facing behavior using an actually available, authorized browser inspection or automation interface. [SKILL.md](skills/browser-testing-with-devtools/SKILL.md) · Reconciled source
- **[CI CD And Automation](skills/ci-cd-and-automation/README.md)** — Automates CI/CD pipeline setup. [SKILL.md](skills/ci-cd-and-automation/SKILL.md) · Reconciled source
- **[Code Review And Quality](skills/code-review-and-quality/README.md)** — Conducts multi-axis code review. [SKILL.md](skills/code-review-and-quality/SKILL.md) · Reconciled source
- **[Code Simplification](skills/code-simplification/README.md)** — Simplifies code for clarity. [SKILL.md](skills/code-simplification/SKILL.md) · Reconciled source
- **[Data Quality and Integration](skills/data-quality-and-integration/README.md)** — Construct decision-ready integration of existing operational, business, administrative or research tables when row grain, keys, join cardinality, duplicates, missing values, identity ambiguity, units, revision time or conflicting source fields can change the result. [SKILL.md](skills/data-quality-and-integration/SKILL.md) · Reconciled source
- **[Debugging And Error Recovery](skills/debugging-and-error-recovery/README.md)** — Guides systematic root-cause debugging. [SKILL.md](skills/debugging-and-error-recovery/SKILL.md) · Reconciled source
- **[Deprecation And Migration](skills/deprecation-and-migration/README.md)** — Manages deprecation and migration. [SKILL.md](skills/deprecation-and-migration/SKILL.md) · Reconciled source
- **[Documentation And ADRS](skills/documentation-and-adrs/README.md)** — Record consequential architecture, interface, implementation and research/project decisions with source identity, rationale, alternatives, scope and change history. [SKILL.md](skills/documentation-and-adrs/SKILL.md) · Reconciled source
- **[Doubt Driven Development](skills/doubt-driven-development/README.md)** — Challenge consequential assumptions, hidden incompatibilities and failure modes during development before relying on a decision, design, or correctness claim. [SKILL.md](skills/doubt-driven-development/SKILL.md) · Reconciled source
- **[Frontend UI Engineering](skills/frontend-ui-engineering/README.md)** — Builds production-quality UIs. [SKILL.md](skills/frontend-ui-engineering/SKILL.md) · Reconciled source
- **[Git Workflow And Versioning](skills/git-workflow-and-versioning/README.md)** — Structures git workflow practices. [SKILL.md](skills/git-workflow-and-versioning/SKILL.md) · Admitted source
- **[Human Factors & Usability Engineering](skills/human-factors-and-usability-engineering/README.md)** — Construct and assess interaction designs when users can misperceive system state, confuse actions or modes, lose context after interruption, or be unable to correct consequential errors. [SKILL.md](skills/human-factors-and-usability-engineering/SKILL.md) · Reconciled source
- **[Incremental Implementation](skills/incremental-implementation/README.md)** — Delivers changes incrementally. [SKILL.md](skills/incremental-implementation/SKILL.md) · Reconciled source
- **[Observability And Instrumentation](skills/observability-and-instrumentation/README.md)** — Instruments code so production behavior is visible and diagnosable. [SKILL.md](skills/observability-and-instrumentation/SKILL.md) · Reconciled source
- **[Performance Optimization](skills/performance-optimization/README.md)** — Measure and improve a specified or observed software or scientific-computing performance bottleneck using matched baselines, profiling and correctness checks. [SKILL.md](skills/performance-optimization/SKILL.md) · Reconciled source
- **[Planning And Task Breakdown](skills/planning-and-task-breakdown/README.md)** — Decompose a clear spec or substantial implementation goal into verifiable dependency-aware tasks and safe vertical slices. [SKILL.md](skills/planning-and-task-breakdown/SKILL.md) · Reconciled source
- **[Premortem](skills/premortem/README.md)** — run a premortem on any plan, launch, product, hire, strategy, roadmap, partnership, architecture change, or high-cost decision. use when the user says premortem this, run a premortem, what could kill this, future-proof this, stress test this plan, what am i missing, find blind spots, what could go wrong, poke holes in this, devil's advocate this, where will this break, or when a plan needs failure-first analysis before commitment. do not trigger for simple factual questions, open invention or ordinary feedback without a concrete plan or decision, or standalone mathematical reverse scenario construction. [SKILL.md](skills/premortem/SKILL.md) · Reconciled source
- **[Recurring Workflow Design](skills/recurring-workflow-design/README.md)** — Design reliable recurring or event-triggered operational workflows across actual tools, sources and destinations when recurrence, changes since last run, duplicate events, delayed or revised data, partial completion, dependent effect revisions, uncertain side effects or recovery affect the user's outcome. [SKILL.md](skills/recurring-workflow-design/SKILL.md) · Reconciled source
- **[Security And Hardening](skills/security-and-hardening/README.md)** — Harden actual software, data and execution trust boundaries. [SKILL.md](skills/security-and-hardening/SKILL.md) · Reconciled source
- **[Shipping And Launch](skills/shipping-and-launch/README.md)** — Prepares production launches. [SKILL.md](skills/shipping-and-launch/SKILL.md) · Reconciled source
- **[Source Driven Development](skills/source-driven-development/README.md)** — Ground consequential version-sensitive software implementation and integration choices in the actual installed dependency, official technical documentation, interface contracts and relevant tests. [SKILL.md](skills/source-driven-development/SKILL.md) · Reconciled source
- **[Spec Driven Development](skills/spec-driven-development/README.md)** — Specify or audit requirements, acceptance criteria and critical stateful safety, response, fairness and refinement obligations before substantial ambiguous or critical implementation. [SKILL.md](skills/spec-driven-development/SKILL.md) · Reconciled source
- **[Test Driven Development](skills/test-driven-development/README.md)** — Drives development with tests. [SKILL.md](skills/test-driven-development/SKILL.md) · Reconciled source

[Back to categories](#all-skills)

</details>

### Statistics and inference

<details>
<summary>Browse 13 Skills</summary>

- **[Bayesian Model Construction & Criticism](skills/bayesian-model-construction-and-criticism/README.md)** — Construct, diagnose and revise Bayesian generative models when priors, likelihood, latent structure, identifiability, computation or predictive criticism materially change a scientific or engineering conclusion. [SKILL.md](skills/bayesian-model-construction-and-criticism/SKILL.md) · Reconciled source
- **[Causal Effect Identification](skills/causal-effect-identification/README.md)** — Determine which intervention effects, contrasts of potential outcomes, or causal quantities follow from observational data, natural experiments, randomized encouragement, or complementary causal evidence. [SKILL.md](skills/causal-effect-identification/SKILL.md) · Reconciled source
- **[Causal Structure Discovery](skills/causal-structure-discovery/README.md)** — Construct and refine candidate causal graph structures from observational and interventional evidence, conditional independences, temporal constraints and stated causal assumptions. [SKILL.md](skills/causal-structure-discovery/SKILL.md) · Reconciled source
- **[Forecasting & Coherent Scenarios](skills/forecasting-and-coherent-scenarios/README.md)** — Construct and assess time-indexed probabilistic forecasts and coherent joint scenarios when forecast horizons, delayed or revised observations, component/aggregate consistency, dependence, changing regimes or decision-specific risks matter. [SKILL.md](skills/forecasting-and-coherent-scenarios/SKILL.md) · Reconciled source
- **[Human & Social Measurement](skills/human-and-social-measurement/README.md)** — Construct defensible nonclinical group-level measurement contrasts when a proxy, instrument calibration, response bias or item invariance changes the interpretation. [SKILL.md](skills/human-and-social-measurement/SKILL.md) · Reconciled source
- **[Rare Event & Reliability Engineering](skills/rare-event-and-reliability-engineering/README.md)** — Construct probability bounds, failure observations, rare-event estimators and reliability design alternatives when rare, dependent, clustered or cascading failures change a decision. [SKILL.md](skills/rare-event-and-reliability-engineering/SKILL.md) · Reconciled source
- **[Reverse Scenario Discovery](skills/reverse-scenario-discovery/README.md)** — Construct admissible precursor states, shocks, decisions and mechanisms that could produce a specified outcome. [SKILL.md](skills/reverse-scenario-discovery/SKILL.md) · Reconciled source
- **[Robust Intervention Designer](skills/robust-intervention-designer/README.md)** — Construct feasible interventions and nonanticipative policies under uncertainty, including exact finite two-stage robust designs with observation-dependent recourse, worst-case payoffs, infeasibility witnesses and information-value contrasts, and constrained scalar dynamic-control envelopes. [SKILL.md](skills/robust-intervention-designer/SKILL.md) · Reconciled source
- **[Scientific Evidence Synthesis](skills/scientific-evidence-synthesis/README.md)** — Construct scientific conclusions from multiple studies, heterogeneous results and complementary evidence that no individual study establishes, including conditional mixed-evidence bridges, unknown study composition and disconnected target sets. [SKILL.md](skills/scientific-evidence-synthesis/SKILL.md) · Reconciled source
- **[Statistical Design & Randomization](skills/statistical-design-and-randomization/README.md)** — Construct statistically valid experimental inference from the actual assignment, sampling or comparison mechanism. [SKILL.md](skills/statistical-design-and-randomization/SKILL.md) · Reconciled source
- **[Stochastic Sequential Decision Design](skills/stochastic-sequential-decision-design/README.md)** — Construct attainable stochastic policies when choices must adapt to observations, rewards and failure probabilities over time. [SKILL.md](skills/stochastic-sequential-decision-design/SKILL.md) · Reconciled source
- **[Stochastic Thermodynamic Reasoning](skills/stochastic-thermodynamic-reasoning/README.md)** — Construct finite stochastic-process and thermodynamic relations when probability currents, detailed balance, cycle affinities, path reversal, coarse-graining, entropy production or a physical reversal convention changes the result. [SKILL.md](skills/stochastic-thermodynamic-reasoning/SKILL.md) · Reconciled source
- **[Uncertainty Calibration & Abstention Design](skills/uncertainty-calibration-abstention/README.md)** — Construct and evaluate uncertainty representations, calibrated prediction sets, statistical risk controls and selective answer, abstention or information-acquisition rules. [SKILL.md](skills/uncertainty-calibration-abstention/SKILL.md) · Reconciled source

[Back to categories](#all-skills)

</details>
<!-- END GENERATED SKILL DIRECTORY -->

## What the evidence supports

A mathematical result carries the assumptions and proof of its claim. An executable demonstration checks its declared representation and fixtures. An experimental method or hypothesis needs evidence for the setting where it will be used. The changelog and Skill references record those boundaries, including ties, adverse cases and open questions. Repository CI checks structure and scoped behavior. General AI performance gains require independent measurements against a strong direct baseline.

## Project and licensing

[Architecture](docs/ARCHITECTURE.md) · [Contribute](CONTRIBUTING.md) · [Citation](CITATION.cff) · [Security](SECURITY.md) · [Release notes](docs/RELEASE.md)

This is the canonical full-library source. The [architecture](docs/ARCHITECTURE.md) explains source admission and Skill anatomy. The [release guide](docs/RELEASE.md) records publication readiness and the settings for the first public release.

The [MIT License](LICENSE) covers original material that FSDP Skills contributors have authority to license. Third-party notices and materials under review are identified in [licensing and release notes](docs/RELEASE.md#licensing-and-disclosure). Report security or private-data concerns through the [security policy](SECURITY.md).
