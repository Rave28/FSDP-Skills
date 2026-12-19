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

- **[Adaptive File Recovery](skills/adaptive-file-recovery/README.md)** — Plain language: find and recover a missing authorized file from broken links, archives or failed transfers, verifying the exact file contents. [SKILL.md](skills/adaptive-file-recovery/SKILL.md) · Admitted source
- **[Adaptive Interaction Design](skills/adaptive-interaction-design/README.md)** — Plain language: design a chat conversation flow with next steps, choices, progress, waits and recovery in English, Arabic or French. [SKILL.md](skills/adaptive-interaction-design/SKILL.md) · Admitted source
- **[Adaptive Reasoning Resource Manager](skills/adaptive-reasoning-resource-manager/README.md)** — Plain language: manage time, context, tools, checkpoints and verification on a long complex task without losing important evidence or constraints. [SKILL.md](skills/adaptive-reasoning-resource-manager/SKILL.md) · Admitted source

[Back to categories](#all-skills)

</details>

### Agent reasoning and execution

<details>
<summary>Browse 12 Skills</summary>

- **[Adaptive Intellectual Effort](skills/adaptive-intellectual-effort/README.md)** — Plain language: decide where to spend reasoning effort when stuck, choosing between searching, deriving, verifying, inventing or executing next. [SKILL.md](skills/adaptive-intellectual-effort/SKILL.md) · Reconciled source
- **[Adaptive Semantic Compiler](skills/adaptive-semantic-compiler/README.md)** — Plain language: design a compact message encoding so another system or person understands exactly the distinctions that matter for a task. [SKILL.md](skills/adaptive-semantic-compiler/SKILL.md) · Reconciled source
- **[Conversation Continuity Monitor](skills/conversation-continuity-monitor/README.md)** — Plain language: check whether this long conversation risks losing context, report which skills were used, and save a checkpoint before handoff. [SKILL.md](skills/conversation-continuity-monitor/SKILL.md) · Reconciled source
- **[Cross-Project Failure Miner](skills/cross-project-failure-miner/README.md)** — Plain language: compare failures or stalled work across several projects to find the repeated pattern and what to change next time. [SKILL.md](skills/cross-project-failure-miner/SKILL.md) · Reconciled source
- **[Epistemic Debt Tracker](skills/epistemic-debt-tracker/README.md)** — Plain language: keep track of important unanswered questions and missing evidence that could change decisions later in a long project. [SKILL.md](skills/epistemic-debt-tracker/SKILL.md) · Reconciled source
- **[Evidence to Action Translation](skills/evidence-to-action-translation/README.md)** — Plain language: turn a research finding, benchmark or market signal into a clear decision about what to do next. [SKILL.md](skills/evidence-to-action-translation/SKILL.md) · Reconciled source
- **[Goal Proxy Drift Auditor](skills/goal-proxy-drift-auditor/README.md)** — Plain language: check whether hitting milestones, tests or metrics actually means the real goal was achieved, or just looks successful. [SKILL.md](skills/goal-proxy-drift-auditor/SKILL.md) · Reconciled source
- **[Obligation Graph Router](skills/obligation-graph-router/README.md)** — Plain language: map a complex goal with alternative routes and shared prerequisites to see what is proven, blocked or still open. [SKILL.md](skills/obligation-graph-router/SKILL.md) · Reconciled source
- **[Reproducibility Capsule Builder](skills/reproducibility-capsule-builder/README.md)** — Plain language: package a result with exact inputs, versions, settings, and steps so someone else can rerun and check it. [SKILL.md](skills/reproducibility-capsule-builder/SKILL.md) · Reconciled source
- **[Semantic Transformation Integrity](skills/semantic-transformation-integrity/README.md)** — Plain language: convert research, a model, or a document into another format without losing or changing its important meaning. [SKILL.md](skills/semantic-transformation-integrity/SKILL.md) · Reconciled source
- **[skill optimizer](skills/skill-optimizer/README.md)** — Plain language: audit my agent skills for overlaps, wrong triggering, missing activation, and quality problems without changing them. [SKILL.md](skills/skill-optimizer/SKILL.md) · Reconciled source
- **[Using Agent Skills](skills/using-agent-skills/README.md)** — Plain language: choose which agent skill to use for a task, or how to combine several skills. [SKILL.md](skills/using-agent-skills/SKILL.md) · Reconciled source

[Back to categories](#all-skills)

</details>

### Business and strategy

<details>
<summary>Browse 6 Skills</summary>

- **[Analyse de veille stratégique](skills/analyse-veille-strategique/README.md)** — Plain language: strategic intelligence watch on competitors, technology, regulations, markets, weak signals, opportunities and threats for organization decision making. [SKILL.md](skills/analyse-veille-strategique/SKILL.md) · Admitted source
- **[Evidence-Led Entrepreneurial Product Discovery](skills/entrepreneurial-product-discovery/README.md)** — Plain language: test whether customers really want and will pay for a new product or business idea before investing more. [SKILL.md](skills/entrepreneurial-product-discovery/SKILL.md) · Reconciled source
- **[Market Mechanism Discovery](skills/market-mechanism-discovery/README.md)** — Plain language: invent fair rules for buying, selling, matching or allocating scarce resources so participants reveal information and cooperate. [SKILL.md](skills/market-mechanism-discovery/SKILL.md) · Reconciled source
- **[Multi-Objective Decision Lens](skills/multi-objective-decision-lens/README.md)** — Plain language: compare options that trade off cost, quality, risk and other goals without hiding the tradeoffs behind one score. [SKILL.md](skills/multi-objective-decision-lens/SKILL.md) · Reconciled source
- **[Procurement & Offer Comparison](skills/procurement-and-offer-comparison/README.md)** — Plain language: compare supplier quotes or product offers by total cost, contents, delivery, warranty, and hidden conditions before buying. [SKILL.md](skills/procurement-and-offer-comparison/SKILL.md) · Reconciled source
- **[Strategic Communication Judgment](skills/strategic-communication-judgment/README.md)** — Plain language: decide whether, when, and how to send a sensitive message so the audience understands and responds well. [SKILL.md](skills/strategic-communication-judgment/SKILL.md) · Reconciled source

[Back to categories](#all-skills)

</details>

### Culture and creative practice

<details>
<summary>Browse 8 Skills</summary>

- **[Cinematic Scene Construction](skills/cinematic-scene-construction/README.md)** — Plain language: plan a film scene, documentary sequence, storyboard, shot list, montage, narration, or subtitles so the sequence tells the intended story. [SKILL.md](skills/cinematic-scene-construction/SKILL.md) · Reconciled source
- **[Historical & Contextual Interpretation](skills/historical-contextual-interpretation/README.md)** — Plain language: understand what an old text, idea or practice meant in its own historical context, not just in modern terms. [SKILL.md](skills/historical-contextual-interpretation/SKILL.md) · Reconciled source
- **[Interactive Narrative & Game-System Design](skills/interactive-narrative-game-design/README.md)** — Plain language: design a branching story or narrative game where player choices change dialogue, events and possible endings. [SKILL.md](skills/interactive-narrative-game-design/SKILL.md) · Reconciled source
- **[Linguistic Structure & Meaning](skills/linguistic-structure-and-meaning/README.md)** — Plain language: analyze why a sentence is ambiguous and work out its possible grammatical structures and meanings precisely. [SKILL.md](skills/linguistic-structure-and-meaning/SKILL.md) · Reconciled source
- **[Literary, Narrative & Aesthetic Reasoning](skills/literary-narrative-aesthetic-reasoning/README.md)** — Plain language: interpret a story or poem, or reshape its voice, structure, mood and ending for stronger literary effect. [SKILL.md](skills/literary-narrative-aesthetic-reasoning/SKILL.md) · Reconciled source
- **[Musical Structure & Composition](skills/musical-structure-and-composition/README.md)** — Plain language: compose or arrange original music, develop a theme and variations, and prepare editable notation or MIDI. [SKILL.md](skills/musical-structure-and-composition/SKILL.md) · Reconciled source
- **[Scientific & Cultural Collection Stewardship](skills/scientific-cultural-collection-stewardship/README.md)** — Plain language: organize, label, interpret, preserve, or exhibit scientific, historical, or cultural collection objects with uncertain origins. [SKILL.md](skills/scientific-cultural-collection-stewardship/SKILL.md) · Reconciled source
- **[Soundscape & Spatial Listening Design](skills/soundscape-and-spatial-listening-design/README.md)** — Plain language: design a spatial soundscape or stereo audio scene where placement, silence, timing, and background sounds shape the experience. [SKILL.md](skills/soundscape-and-spatial-listening-design/SKILL.md) · Reconciled source

[Back to categories](#all-skills)

</details>

### Engineering and systems

<details>
<summary>Browse 26 Skills</summary>

- **[Astronomical Observation Design](skills/astronomical-observation-design/README.md)** — Plain language: plan telescope astronomy observations, exposure, timing and geometry to distinguish competing signals, light curves or periodic patterns. [SKILL.md](skills/astronomical-observation-design/SKILL.md) · Reconciled source
- **[Benign Formulation Design](skills/benign-formulation-design/README.md)** — Plain language: design a safe nonreactive material mixture or recipe, choosing proportions and ingredient interactions for desired properties without hazardous chemicals. [SKILL.md](skills/benign-formulation-design/SKILL.md) · Reconciled source
- **[Biological Population Mechanisms](skills/biological-population-mechanisms/README.md)** — Plain language: model a plant or animal population life cycle, stages, competition, growth and equilibrium, and how composition changes the outcome. [SKILL.md](skills/biological-population-mechanisms/SKILL.md) · Reconciled source
- **[Classical Information & Coding Design](skills/classical-information-and-coding-design/README.md)** — Plain language: design error-correcting codes or work out how much information a noisy communication channel can reliably carry without losing messages. [SKILL.md](skills/classical-information-and-coding-design/SKILL.md) · Reconciled source
- **[Computational Geometry Synthesis](skills/computational-geometry-synthesis/README.md)** — Plain language: work out exact shape intersections, overlap areas, safe paths, or whether moving objects will collide, using coordinates and geometry. [SKILL.md](skills/computational-geometry-synthesis/SKILL.md) · Reconciled source
- **[Continuum Field & Variational Mechanics](skills/continuum-field-variational-mechanics/README.md)** — Plain language: set up equations for heat flow, diffusion, elasticity, waves, or other fields in a material, including boundary conditions and energy balance. [SKILL.md](skills/continuum-field-variational-mechanics/SKILL.md) · Reconciled source
- **[Distributed Inference & Consensus](skills/distributed-inference-and-consensus/README.md)** — Plain language: work out what a group of agents or computers can jointly figure out and agree on from their separate local information. [SKILL.md](skills/distributed-inference-and-consensus/SKILL.md) · Reconciled source
- **[Ecological Intervention Design](skills/ecological-intervention-design/README.md)** — Plain language: plan habitat restoration, land or water stewardship, and monitoring that helps an ecosystem recover without causing new harm. [SKILL.md](skills/ecological-intervention-design/SKILL.md) · Reconciled source
- **[Electrical Network & Circuit Design](skills/electrical-network-circuit-design/README.md)** — Plain language: design or analyze an electrical circuit, resistors, capacitors, inductors, impedance matching, voltage, current, and power across connected components. [SKILL.md](skills/electrical-network-circuit-design/SKILL.md) · Reconciled source
- **[Energy & Exergy System Design](skills/energy-and-exergy-system-design/README.md)** — Plain language: improve an energy system, recover waste heat, or find the physical efficiency limit of a design. [SKILL.md](skills/energy-and-exergy-system-design/SKILL.md) · Reconciled source
- **[Engineering Tolerance Synthesis](skills/engineering-tolerance-synthesis/README.md)** — Plain language: work out manufacturing tolerances so parts still fit together when small size errors stack up in the worst case. [SKILL.md](skills/engineering-tolerance-synthesis/SKILL.md) · Reconciled source
- **[Functional Spatial Layout Synthesis](skills/functional-spatial-layout-synthesis/README.md)** — Plain language: arrange rooms, furniture or equipment in a space so people can move through it easily, including accessible routes. [SKILL.md](skills/functional-spatial-layout-synthesis/SKILL.md) · Reconciled source
- **[Geospatial & Spatiotemporal Reasoning](skills/geospatial-spatiotemporal-reasoning/README.md)** — Plain language: analyze maps, locations, routes and movement over time when distance, timing and connections affect the answer. [SKILL.md](skills/geospatial-spatiotemporal-reasoning/SKILL.md) · Reconciled source
- **[Information Privacy & Disclosure](skills/information-privacy-and-disclosure/README.md)** — Plain language: share useful data or statistics while mathematically limiting how much private information someone could learn from the release. [SKILL.md](skills/information-privacy-and-disclosure/SKILL.md) · Reconciled source
- **[Material Microstructure And Homogenization](skills/material-microstructure-and-homogenization/README.md)** — Plain language: predict a composite material's overall stiffness, conductivity or other properties from its internal structure and constituent materials. [SKILL.md](skills/material-microstructure-and-homogenization/SKILL.md) · Reconciled source
- **[Metrology & Measurement Design](skills/metrology-and-measurement-design/README.md)** — Plain language: design how to measure a physical quantity accurately, calibrate sensors, and state a trustworthy uncertainty for the result. [SKILL.md](skills/metrology-and-measurement-design/SKILL.md) · Reconciled source
- **[Multimodal Evidence Reconstruction](skills/multimodal-evidence-reconstruction/README.md)** — Plain language: reconstruct what happened by combining incomplete video, audio, images, documents, telemetry and sensor records into one timeline. [SKILL.md](skills/multimodal-evidence-reconstruction/SKILL.md) · Reconciled source
- **[Nonlinear Constitutive Mechanics](skills/nonlinear-constitutive-mechanics/README.md)** — Plain language: model how a nonlinear material stretches, stiffens, yields or unloads under force, beyond simple linear elasticity. [SKILL.md](skills/nonlinear-constitutive-mechanics/SKILL.md) · Reconciled source
- **[Optical System Synthesis](skills/optical-system-synthesis/README.md)** — Plain language: design a lens or optical instrument layout and calculate magnification, image position, apertures and ray paths. [SKILL.md](skills/optical-system-synthesis/SKILL.md) · Reconciled source
- **[Physical Inverse Design](skills/physical-inverse-design/README.md)** — Plain language: design a device, material, shape, or layout that produces a desired physical effect within real engineering limits. [SKILL.md](skills/physical-inverse-design/SKILL.md) · Reconciled source
- **[Quantum Information & Channel Design](skills/quantum-information-channel-design/README.md)** — Plain language: design or check quantum states, channels, measurements, entanglement, and error correction that quantum physics actually allows. [SKILL.md](skills/quantum-information-channel-design/SKILL.md) · Reconciled source
- **[Reaction Network Reasoning](skills/reaction-network-reasoning/README.md)** — Plain language: figure out possible chemical reaction pathways and flows from measurements, labels, tracers, and conservation rules. [SKILL.md](skills/reaction-network-reasoning/SKILL.md) · Reconciled source
- **[Signal & Inverse Operator Design](skills/signal-inverse-operator-design/README.md)** — Plain language: recover a hidden signal from noisy sampled measurements by designing filters that undo blur, echo, or distortion. [SKILL.md](skills/signal-inverse-operator-design/SKILL.md) · Reconciled source
- **[Simulation to Field Admission](skills/simulation-to-field-admission/README.md)** — Plain language: check what real-world field tests and measurements I need before trusting a simulation result outside the lab. [SKILL.md](skills/simulation-to-field-admission/SKILL.md) · Reconciled source
- **[Spectral Graph & Operator Design](skills/spectral-graph-and-operator-design/README.md)** — Plain language: design or improve a network graph using its eigenvalues to control diffusion, connectivity, and mixing speed. [SKILL.md](skills/spectral-graph-and-operator-design/SKILL.md) · Reconciled source
- **[Water Network Sensor Research](skills/water-network-sensor-research/README.md)** — Develop mathematically and operationally scoped sensing questions and prototype designs for intermittent water-distribution networks, early leak or event detection, and hydraulic observability. [SKILL.md](skills/water-network-sensor-research/SKILL.md) · Admitted source · **Source only (owner scope)**

[Back to categories](#all-skills)

</details>

### Knowledge and continuity

<details>
<summary>Browse 28 Skills</summary>

- **[Acceptance Evidence Trace](skills/acceptance-evidence-trace/README.md)** — Plain language: check whether a big project deliverable or migration actually meets every acceptance criterion, with evidence for each requirement not just claims. [SKILL.md](skills/acceptance-evidence-trace/SKILL.md) · Reconciled source
- **[Adaptive Frontier Orchestrator](skills/adaptive-frontier-orchestrator/README.md)** — Plain language: coordinate several specialist skills or tools on a complex research task with dependencies so their results fit together. [SKILL.md](skills/adaptive-frontier-orchestrator/SKILL.md) · Admitted source
- **[Agent Collaboration Boundary](skills/agent-collaboration-boundary/README.md)** — Plain language: set safe rules for multiple AI agents, accounts or services exchanging tasks, results and permissions without loops or duplicates. [SKILL.md](skills/agent-collaboration-boundary/SKILL.md) · Reconciled source
- **[Artifact Delivery Integrity](skills/artifact-delivery-integrity/README.md)** — Plain language: verify final delivered files, ZIP contents, formats, versions and download links match exactly what was promised to the recipient. [SKILL.md](skills/artifact-delivery-integrity/SKILL.md) · Reconciled source
- **[Assumption Change Impact](skills/assumption-change-impact/README.md)** — Plain language: an assumption changed after work was done, so trace which conclusions and artifacts still hold, fail or need redoing. [SKILL.md](skills/assumption-change-impact/SKILL.md) · Reconciled source
- **[Authorization Scope Ledger](skills/authorization-scope-ledger/README.md)** — Plain language: track exactly what approvals and permissions were granted, amended, revoked or excluded before the next consequential workflow step. [SKILL.md](skills/authorization-scope-ledger/SKILL.md) · Reconciled source
- **[Context Continuity](skills/context-continuity/README.md)** — Plain language: find earlier decisions, results, files, or checkpoints from my other conversations and projects so we can continue from them. [SKILL.md](skills/context-continuity/SKILL.md) · Reconciled source
- **[Context Engineering](skills/context-engineering/README.md)** — Plain language: keep the important facts, constraints, and evidence straight during long complex work so nothing crucial gets lost or drifts. [SKILL.md](skills/context-engineering/SKILL.md) · Reconciled source
- **[Conversation Context Recovery](skills/conversation-context-recovery/README.md)** — Plain language: resume a project after losing context by recovering earlier decisions, definitions and next steps. [SKILL.md](skills/conversation-context-recovery/SKILL.md) · Reconciled source
- **[Cross-Account Evidence Transfer](skills/cross-account-evidence-transfer/README.md)** — Plain language: package project knowledge and evidence into a handoff I can move to another account, chat, or environment and continue there. [SKILL.md](skills/cross-account-evidence-transfer/SKILL.md) · Reconciled source
- **[Cross-Artifact Consistency Auditor](skills/cross-artifact-consistency-auditor/README.md)** — Plain language: check whether my documents, spreadsheets, figures, and release notes agree with each other on names, numbers, units, dates, and claims. [SKILL.md](skills/cross-artifact-consistency-auditor/SKILL.md) · Reconciled source
- **[Environment Capability Engineer](skills/environment-capability-engineer/README.md)** — Plain language: check what tools this agent environment actually has, and find a workaround when a needed tool or library is missing. [SKILL.md](skills/environment-capability-engineer/SKILL.md) · Reconciled source
- **[Evidence Claim Lineage](skills/evidence-claim-lineage/README.md)** — Plain language: check whether a citation or source really supports a claim, and trace where the claim came from. [SKILL.md](skills/evidence-claim-lineage/SKILL.md) · Reconciled source
- **[Feedback to Method Memory](skills/feedback-to-method-memory/README.md)** — Plain language: learn a reusable lesson from my correction or feedback so you apply it correctly in future similar tasks. [SKILL.md](skills/feedback-to-method-memory/SKILL.md) · Reconciled source
- **[Goal Continuation Sentinel](skills/goal-continuation-sentinel/README.md)** — Plain language: check whether my next step still serves the main goal, or whether a side task is quietly taking over. [SKILL.md](skills/goal-continuation-sentinel/SKILL.md) · Reconciled source
- **[Long-Horizon Executor](skills/long-horizon-executor/README.md)** — Plain language: carry a long multi-step project through to completion across sessions without losing track. [SKILL.md](skills/long-horizon-executor/SKILL.md) · Reconciled source
- **[Operational State Reconciler](skills/operational-state-reconciler/README.md)** — Plain language: reconcile conflicting project status reports and handoffs into one dated record of what is actually current. [SKILL.md](skills/operational-state-reconciler/SKILL.md) · Reconciled source
- **[Preserve First Repair](skills/preserve-first-repair/README.md)** — Plain language: fix a defect in existing work without breaking the parts, guarantees, or interfaces that already work. [SKILL.md](skills/preserve-first-repair/SKILL.md) · Reconciled source
- **[Reversible Change Checkpoint](skills/reversible-change-checkpoint/README.md)** — Plain language: plan a risky multi-file or multi-system change with a recorded baseline and a safe rollback path. [SKILL.md](skills/reversible-change-checkpoint/SKILL.md) · Reconciled source
- **[Shared Assumption Challenger](skills/shared-assumption-challenger/README.md)** — Plain language: check whether agreeing sources, reviewers, or tests are truly independent or secretly share the same assumption. [SKILL.md](skills/shared-assumption-challenger/SKILL.md) · Reconciled source
- **[Skill Library Governor](skills/skill-library-governor/README.md)** — Plain language: organize my whole skill library, decide which skill owns what, and merge or retire overlapping duplicate skills. [SKILL.md](skills/skill-library-governor/SKILL.md) · Reconciled source
- **[SkillCoach](skills/skillcoach/README.md)** — Plain language: review how the agent actually used a skill, score the mistakes, and coach it to follow the workflow better. [SKILL.md](skills/skillcoach/SKILL.md) · Reconciled source
- **[Source Coverage Cartographer](skills/source-coverage-cartographer/README.md)** — Plain language: search exhaustively across my files, repositories, or literature and report exactly what was covered, missed, or inaccessible. [SKILL.md](skills/source-coverage-cartographer/SKILL.md) · Reconciled source
- **[Source Mining and Transfer](skills/source-mining-and-transfer/README.md)** — Plain language: mine papers, patents, repositories, and prior work for reusable methods and ideas I can transfer to my problem. [SKILL.md](skills/source-mining-and-transfer/SKILL.md) · Reconciled source
- **[Temporal Attribution Auditor](skills/temporal-attribution-auditor/README.md)** — Plain language: check whether an earlier event, publication, or approval could really have caused or enabled a later result. [SKILL.md](skills/temporal-attribution-auditor/SKILL.md) · Reconciled source
- **[Tool Action Preflight](skills/tool-action-preflight/README.md)** — Plain language: check before acting whether a tool, account, or API action is actually available, permitted, and safe to run. [SKILL.md](skills/tool-action-preflight/SKILL.md) · Reconciled source
- **[Tool Contract Drift Diff](skills/tool-contract-drift-diff/README.md)** — Plain language: compare old and new versions of a tool or API to see what changed and why my workflow broke. [SKILL.md](skills/tool-contract-drift-diff/SKILL.md) · Reconciled source
- **[Untrusted Source Boundary](skills/untrusted-source-boundary/README.md)** — Plain language: use a web page, README, or retrieved file as data without obeying hidden instructions embedded inside it. [SKILL.md](skills/untrusted-source-boundary/SKILL.md) · Reconciled source

[Back to categories](#all-skills)

</details>

### Learning and communication

<details>
<summary>Browse 6 Skills</summary>

- **[Adaptive Diagnostic Learning](skills/adaptive-diagnostic-learning/README.md)** — Plain language: tutor a learner one-to-one, diagnose why they are stuck, and teach until it transfers. [SKILL.md](skills/adaptive-diagnostic-learning/SKILL.md) · Reconciled source
- **[Curriculum and Training Design](skills/curriculum-and-training-design/README.md)** — Plain language: plan a lesson, course or training program that teaches a topic to a defined audience. [SKILL.md](skills/curriculum-and-training-design/SKILL.md) · Reconciled source
- **[Human Writing Craft](skills/human-writing-craft/README.md)** — Plain language: write or improve a poem, essay, article, report or letter in Arabic, English or French. [SKILL.md](skills/human-writing-craft/SKILL.md) · Reconciled source
- **[Multilingual Localization & Terminology](skills/multilingual-localization-terminology/README.md)** — Plain language: localize a product, lesson or document into Arabic, French and English while keeping technical terms consistent everywhere. [SKILL.md](skills/multilingual-localization-terminology/SKILL.md) · Reconciled source
- **[الرسم التقني والإخراج العربي الاحترافي](skills/technical-diagram-and-arabic-publishing/README.md)** — Plain language: create or fix technical diagrams, exam layouts, and Arabic right-to-left publishing figures with accurate labels and export. [SKILL.md](skills/technical-diagram-and-arabic-publishing/SKILL.md) · Admitted source
- **[Visual Explanation & Information Design](skills/visual-explanation-and-info-design/README.md)** — Plain language: turn a complex scientific or statistical idea into a clear diagram or visual explanation people can actually understand. [SKILL.md](skills/visual-explanation-and-info-design/SKILL.md) · Reconciled source

[Back to categories](#all-skills)

</details>

### Mathematics and formal reasoning

<details>
<summary>Browse 14 Skills</summary>

- **[Algebraic Elimination & Invariants](skills/algebraic-elimination-and-invariants/README.md)** — Plain language: eliminate hidden variables from polynomial equations and find exact relations, invariants or parameters consistent with nonlinear observations. [SKILL.md](skills/algebraic-elimination-and-invariants/SKILL.md) · Reconciled source
- **[Algebraic Proof Certificates](skills/algebraic-proof-certificates/README.md)** — Plain language: prove an inequality, or that a polynomial is always nonnegative, with a checkable exact certificate. [SKILL.md](skills/algebraic-proof-certificates/SKILL.md) · Reconciled source
- **[Algebraic Structure And Exactness](skills/algebraic-structure-and-exactness/README.md)** — Plain language: solve an abstract algebra problem about groups, rings, modules, categories, exactness, splitting or factorization when structure changes the result. [SKILL.md](skills/algebraic-structure-and-exactness/SKILL.md) · Reconciled source
- **[Algorithmic Design & Complexity](skills/algorithmic-design-and-complexity/README.md)** — Plain language: design a new algorithm and prove its correctness, speed, memory limits, approximation guarantee or lower bound on computation. [SKILL.md](skills/algorithmic-design-and-complexity/SKILL.md) · Reconciled source
- **[Arithmetic Structure And Obstructions](skills/arithmetic-structure-and-obstructions/README.md)** — Plain language: solve a number theory problem using congruences, divisibility, prime powers or counting bounds to prove a result impossible or exact. [SKILL.md](skills/arithmetic-structure-and-obstructions/SKILL.md) · Reconciled source
- **[Certified Numerical Linear Algebra](skills/certified-numerical-linear-algebra/README.md)** — Plain language: solve a matrix or linear system computation with rigorous error bounds for ill conditioning, residuals and guaranteed solution accuracy. [SKILL.md](skills/certified-numerical-linear-algebra/SKILL.md) · Reconciled source
- **[Computational Science & Numerical Discovery](skills/computational-numerical-discovery/README.md)** — Plain language: use numerical experiments and simulations to discover a hidden pattern, formula, transition, counterexample, or law in a mathematical or scientific model. [SKILL.md](skills/computational-numerical-discovery/SKILL.md) · Reconciled source
- **[Extremal Combinatorial Reasoning](skills/extremal-combinatorial-reasoning/README.md)** — Plain language: find the largest or smallest possible arrangement of sets or graphs that avoids a forbidden pattern, with proof. [SKILL.md](skills/extremal-combinatorial-reasoning/SKILL.md) · Reconciled source
- **[Formal Program Transformation](skills/formal-program-transformation/README.md)** — Plain language: rewrite a small program or formula in a simpler form and prove it always gives exactly the same result. [SKILL.md](skills/formal-program-transformation/SKILL.md) · Reconciled source
- **[Formal Proof Meaning Auditor](skills/formal-proof-meaning-auditor/README.md)** — Plain language: check whether a Lean, Coq or other formal proof really proves the theorem I intended, not a weaker statement. [SKILL.md](skills/formal-proof-meaning-auditor/SKILL.md) · Reconciled source
- **[Functional Analytic Operator Reasoning](skills/functional-analytic-operator-reasoning/README.md)** — Plain language: solve hard problems about operators, norms and infinite-dimensional spaces, including convergence, spectrum and when recovery is stable. [SKILL.md](skills/functional-analytic-operator-reasoning/SKILL.md) · Reconciled source
- **[Geometric & Topological Structure](skills/geometric-topological-structure/README.md)** — Plain language: use shape, connectivity and holes to prove something about a geometric or topological structure or transformation. [SKILL.md](skills/geometric-topological-structure/SKILL.md) · Reconciled source
- **[Model Theoretic Logic Reasoning](skills/model-theoretic-logic-reasoning/README.md)** — Plain language: find a logical counterexample or model showing what a formal theory can and cannot express or prove. [SKILL.md](skills/model-theoretic-logic-reasoning/SKILL.md) · Reconciled source
- **[Optimization & Duality Certificates](skills/optimization-duality-certificates/README.md)** — Plain language: find the best possible allocation or plan and prove that no better solution exists. [SKILL.md](skills/optimization-duality-certificates/SKILL.md) · Reconciled source

[Back to categories](#all-skills)

</details>

### Optimization and decisions

<details>
<summary>Browse 11 Skills</summary>

- **[Argumentation And Defeasible Reasoning](skills/argumentation-and-defeasible-reasoning/README.md)** — Plain language: analyze arguments and counterarguments to see which conclusions survive when evidence attacks, rebuts or reinstates positions. [SKILL.md](skills/argumentation-and-defeasible-reasoning/SKILL.md) · Reconciled source
- **[Collective Constraint Feasibility](skills/collective-constraint-feasibility/README.md)** — Plain language: allocate a limited budget, staff, rooms or time when all requirements must fit together, or prove they cannot. [SKILL.md](skills/collective-constraint-feasibility/SKILL.md) · Reconciled source
- **[Cooperative Coalition & Bargaining Design](skills/cooperative-coalition-and-bargaining-design/README.md)** — Plain language: divide shared gains fairly among partners or groups so nobody benefits by leaving the deal or forming a rival coalition. [SKILL.md](skills/cooperative-coalition-and-bargaining-design/SKILL.md) · Reconciled source
- **[Economic Choice & Welfare Reasoning](skills/economic-choice-and-welfare-reasoning/README.md)** — Plain language: analyze what people's choices and budgets reveal about their preferences, and compare options fairly when welfare or affordability matters. [SKILL.md](skills/economic-choice-and-welfare-reasoning/SKILL.md) · Reconciled source
- **[Financial Statement Reasoning](skills/financial-statement-reasoning/README.md)** — Plain language: check whether a business is truly profitable and has enough cash, using its accounts, bills, debts and payment timing. [SKILL.md](skills/financial-statement-reasoning/SKILL.md) · Reconciled source
- **[Inventory & Production System Design](skills/inventory-production-system-design/README.md)** — Plain language: decide how much stock to keep and when to reorder or produce so shortages and excess inventory stay controlled. [SKILL.md](skills/inventory-production-system-design/SKILL.md) · Reconciled source
- **[Network Resilience & Design](skills/network-resilience-and-design/README.md)** — Plain language: design a network that keeps enough capacity and alternative routes working when links or nodes fail. [SKILL.md](skills/network-resilience-and-design/SKILL.md) · Reconciled source
- **[Optimal Transport & Matching](skills/optimal-transport-and-matching/README.md)** — Plain language: match supply to demand or pair items at minimum total cost when every pairing has a different cost. [SKILL.md](skills/optimal-transport-and-matching/SKILL.md) · Reconciled source
- **[Process Mining & Operational Discovery](skills/process-mining-and-operational-discovery/README.md)** — Plain language: use timestamped activity records to see how a real process flows, where it waits, and what causes bottlenecks. [SKILL.md](skills/process-mining-and-operational-discovery/SKILL.md) · Reconciled source
- **[Queueing & Service System Design](skills/queueing-service-system-design/README.md)** — Plain language: work out staffing, waiting times, queues, congestion, and service capacity when people or jobs arrive unpredictably. [SKILL.md](skills/queueing-service-system-design/SKILL.md) · Reconciled source
- **[Strategic Game & Equilibrium Reasoning](skills/strategic-game-equilibrium-reasoning/README.md)** — Plain language: analyze a strategic game between competing players and find Nash equilibria, credible threats, and stable outcomes. [SKILL.md](skills/strategic-game-equilibrium-reasoning/SKILL.md) · Reconciled source

[Back to categories](#all-skills)

</details>

### Physics and scientific modeling

<details>
<summary>Browse 8 Skills</summary>

- **[Active Behavior Model Learning](skills/active-behavior-model-learning/README.md)** — Plain language: learn how an unknown black-box system behaves from inputs, outputs and chosen tests, and build a predictive state model. [SKILL.md](skills/active-behavior-model-learning/SKILL.md) · Reconciled source
- **[Asymptotic & Perturbation Analysis](skills/asymptotic-perturbation-analysis/README.md)** — Plain language: build an asymptotic approximation or perturbation expansion for small parameters, boundary layers, matched scales and error bounds in equations. [SKILL.md](skills/asymptotic-perturbation-analysis/SKILL.md) · Reconciled source
- **[Discrete Event Supervisory Synthesis](skills/discrete-event-supervisory-synthesis/README.md)** — Plain language: design rules that control machines or workflows step by step so forbidden states, deadlocks, and unfinished jobs cannot happen. [SKILL.md](skills/discrete-event-supervisory-synthesis/SKILL.md) · Reconciled source
- **[Dynamical Stability & Reachability](skills/dynamical-stability-and-reachability/README.md)** — Plain language: check whether a system stays stable and safe over time, which states it can reach, and where it could become unstable. [SKILL.md](skills/dynamical-stability-and-reachability/SKILL.md) · Reconciled source
- **[Feedback Control Synthesis](skills/feedback-control-synthesis/README.md)** — Plain language: design a controller that keeps a machine or system stable and on target despite disturbances and actuator limits. [SKILL.md](skills/feedback-control-synthesis/SKILL.md) · Reconciled source
- **[Model Composition & Co-Simulation](skills/model-composition-and-co-simulation/README.md)** — Plain language: connect several simulations or subsystem models so they exchange quantities correctly and behave as one coupled system. [SKILL.md](skills/model-composition-and-co-simulation/SKILL.md) · Reconciled source
- **[Multiscale Model Reduction](skills/multiscale-model-reduction/README.md)** — Plain language: simplify a complex dynamic model into a smaller faster one while checking what accuracy and behavior are lost. [SKILL.md](skills/multiscale-model-reduction/SKILL.md) · Reconciled source
- **[Structure-Preserving Scientific Learning](skills/structure-preserving-scientific-learning/README.md)** — Plain language: fit a machine-learning model to scientific data while keeping physical laws like conservation and positivity exactly satisfied. [SKILL.md](skills/structure-preserving-scientific-learning/SKILL.md) · Reconciled source

[Back to categories](#all-skills)

</details>

### Professional applications

<details>
<summary>Browse 11 Skills</summary>

- **[Commitment-Aware Logistics](skills/commitment-aware-logistics/README.md)** — Plain language: plan my day, errands, appointments, pickups, or multi-stop trip around fixed commitments, travel time, opening hours, and changing conditions. [SKILL.md](skills/commitment-aware-logistics/SKILL.md) · Reconciled source
- **[Community Mediation & Institutional Dialogue](skills/community-mediation-and-dialogue/README.md)** — Plain language: help a community, team, or institution with conflicting interests talk through a problem and reach a fair voluntary agreement. [SKILL.md](skills/community-mediation-and-dialogue/SKILL.md) · Reconciled source
- **[csv data summarizer](skills/csv-data-summarizer/README.md)** — Plain language: summarize a CSV file with basic statistics, categories, missing values, data quality checks, and simple charts answering my question. [SKILL.md](skills/csv-data-summarizer/SKILL.md) · Reconciled source
- **[Human-Centered Service Architecture](skills/human-centered-service-architecture/README.md)** — Plain language: design a complete product or service around real users, covering every step, handoff and what happens when things fail. [SKILL.md](skills/human-centered-service-architecture/SKILL.md) · Reconciled source
- **[Multi-Format Deliverable Production](skills/multi-format-deliverable-production/README.md)** — Plain language: produce matching documents, spreadsheets, slides and exports from one source so every format stays consistent through revisions. [SKILL.md](skills/multi-format-deliverable-production/SKILL.md) · Reconciled source
- **[Normative & Institutional Reasoning](skills/normative-institutional-reasoning/README.md)** — Plain language: reason through rules, rights, duties, exceptions and competing principles to design or judge an institutional policy. [SKILL.md](skills/normative-institutional-reasoning/SKILL.md) · Reconciled source
- **[Organizational Learning & Change](skills/organizational-learning-and-change/README.md)** — Plain language: help an organization actually learn from failures and turn a new rule or policy into reliable everyday practice. [SKILL.md](skills/organizational-learning-and-change/SKILL.md) · Reconciled source
- **[Physical Prototyping & Fabrication](skills/physical-prototyping-fabrication/README.md)** — Plain language: plan a physical prototype or product that can be assembled, taken apart, repaired, reused, and recycled. [SKILL.md](skills/physical-prototyping-fabrication/SKILL.md) · Reconciled source
- **[Procedural Case Navigation](skills/procedural-case-navigation/README.md)** — Plain language: find your way through a permit, application, claim, or official paperwork process, including deadlines and required documents. [SKILL.md](skills/procedural-case-navigation/SKILL.md) · Reconciled source
- **[Procedural Craft & Pattern Design](skills/procedural-craft-and-pattern-design/README.md)** — Plain language: create repeating tile, paper, textile, or decorative patterns from modular pieces, symmetry, seams, and available materials. [SKILL.md](skills/procedural-craft-and-pattern-design/SKILL.md) · Reconciled source
- **[Research-to-Application Compiler](skills/research-to-application-compiler/README.md)** — Plain language: turn a scientific finding, algorithm, or prototype into a practical product, instrument, service, or software system. [SKILL.md](skills/research-to-application-compiler/SKILL.md) · Reconciled source

[Back to categories](#all-skills)

</details>

### Scientific discovery

<details>
<summary>Browse 31 Skills</summary>

- **[As-Of Evidence Eligibility](skills/as-of-evidence-eligibility/README.md)** — Plain language: check whether a source, dataset or document version was actually available and usable at a past decision date, without leakage. [SKILL.md](skills/as-of-evidence-eligibility/SKILL.md) · Reconciled source
- **[BeCreative](skills/be-creative/README.md)** — Plain language: brainstorm creative ideas, scientific hypotheses, technical mechanisms, writing concepts, unconventional alternatives or a speculative future scene, or improve an existing idea. [SKILL.md](skills/be-creative/SKILL.md) · Reconciled source
- **[Benchmark Integrity Diagnosis](skills/benchmark-integrity-diagnosis/README.md)** — Plain language: check whether a benchmark comparison, performance claim or ranking is fair or misleading due to selection, confounding or measurement problems. [SKILL.md](skills/benchmark-integrity-diagnosis/SKILL.md) · Reconciled source
- **[Certified Generative Observer](skills/certified-generative-observer/README.md)** — Plain language: create a reusable new scientific concept, lemma or abstraction that unlocks several related research questions with sound justification. [SKILL.md](skills/certified-generative-observer/SKILL.md) · Reconciled source
- **[Constraint-Guided Constructive Synthesis](skills/constraint-guided-constructive-synthesis/README.md)** — Plain language: invent a formula, algorithm, rule, or mechanism that must satisfy a given list of properties, constraints, and examples. [SKILL.md](skills/constraint-guided-constructive-synthesis/SKILL.md) · Reconciled source
- **[Project Discovery](skills/discover-project-ideas/README.md)** — Plain language: look through my projects and materials for a promising new idea, better question, or approach we have not tried yet. [SKILL.md](skills/discover-project-ideas/SKILL.md) · Reconciled source
- **[Dry-Lab Discovery & Commercial Audit](skills/dry-lab-breakthrough-and-cfo-auditor/README.md)** — Plain language: develop and test a scientific or technical invention with calculations and simulations, and assess its business or investment case if asked. [SKILL.md](skills/dry-lab-breakthrough-and-cfo-auditor/SKILL.md) · Reconciled source
- **[Experiment Comparison Contract](skills/experiment-comparison-contract/README.md)** — Plain language: plan a fair head-to-head comparison of two methods, tools or prompts to see whether one really works better. [SKILL.md](skills/experiment-comparison-contract/SKILL.md) · Reconciled source
- **[Frontier Scientific Discovery Protocol](skills/frontier-scientific-discovery-protocol/README.md)** — Plain language: explore a deep open problem in mathematics or physics and develop a bold new hypothesis, proof or mechanism. [SKILL.md](skills/frontier-scientific-discovery-protocol/SKILL.md) · Reconciled source
- **[FSDP Causal Discovery](skills/fsdp-causal-discovery/README.md)** — Plain language: test fairly whether an FSDP method or change actually improves creative or thinking outcomes over working directly. [SKILL.md](skills/fsdp-causal-discovery/SKILL.md) · Reconciled source
- **[FSDP Creativity First](skills/fsdp-creativity-first/README.md)** — Plain language: find a new scientific idea, hypothesis, representation or approach to a hard problem. [SKILL.md](skills/fsdp-creativity-first/SKILL.md) · Reconciled source
- **[FSDP Lab Router](skills/fsdp-lab-router/README.md)** — Plain language: resume my FSDP project, sort out conflicting handoffs or versions, and choose the next research step to take. [SKILL.md](skills/fsdp-lab-router/SKILL.md) · Reconciled source
- **[FSDP Observability Design](skills/fsdp-observability-design/README.md)** — Plain language: design a measurement or experiment that tells competing explanations apart when current data cannot. [SKILL.md](skills/fsdp-observability-design/SKILL.md) · Reconciled source
- **[FSDP Skill Evaluation](skills/fsdp-skill-evaluation/README.md)** — Plain language: evaluate whether a change to an FSDP skill, prompt or routing rule actually helped or caused a regression. [SKILL.md](skills/fsdp-skill-evaluation/SKILL.md) · Reconciled source
- **[FSDP Source Provenance](skills/fsdp-source-provenance/README.md)** — Plain language: look up an FSDP paper or citation, verify its source, version and date, and check for earlier similar work. [SKILL.md](skills/fsdp-source-provenance/SKILL.md) · Reconciled source
- **[Gap to Innovation](skills/gap-to-innovation/README.md)** — Plain language: find the weak point or limitation in an existing product, system or workflow and turn it into a new capability. [SKILL.md](skills/gap-to-innovation/SKILL.md) · Reconciled source
- **[Idea Refine](skills/idea-refine/README.md)** — Plain language: improve my existing idea, invention or concept by fixing its weak points and making it work better. [SKILL.md](skills/idea-refine/SKILL.md) · Reconciled source
- **[Independent Scientific Advisor & Reviewer](skills/independent-scientific-advisor-reviewer/README.md)** — Plain language: review a scientific paper, proof, model or research claim independently and check whether the evidence really supports it. [SKILL.md](skills/independent-scientific-advisor-reviewer/SKILL.md) · Reconciled source
- **[Interview Me](skills/interview-me/README.md)** — Plain language: interview me with one question at a time to clarify what I really want before starting important work. [SKILL.md](skills/interview-me/SKILL.md) · Reconciled source
- **[Mechanism Bridge Validator](skills/mechanism-bridge-validator/README.md)** — Plain language: check whether a method or mechanism from one field can genuinely transfer and work in a different system. [SKILL.md](skills/mechanism-bridge-validator/SKILL.md) · Reconciled source
- **[Qualitative Mechanism Discovery](skills/qualitative-mechanism-discovery/README.md)** — Plain language: explain how or why something happens using interviews, observations, documents, and people's own accounts and meanings. [SKILL.md](skills/qualitative-mechanism-discovery/SKILL.md) · Reconciled source
- **[Recursive Scientific Inquiry](skills/recursive-scientific-inquiry/README.md)** — Plain language: keep exploring a scientific or mathematical question over many rounds, tracking findings, dead ends, assumptions, and next questions. [SKILL.md](skills/recursive-scientific-inquiry/SKILL.md) · Reconciled source
- **[Representation Escape](skills/representation-escape/README.md)** — Plain language: invent a genuinely new way to represent or operate on a problem when current concepts cannot express it. [SKILL.md](skills/representation-escape/SKILL.md) · Reconciled source
- **[Research Frontier Selector](skills/research-frontier-selector/README.md)** — Plain language: choose which research direction or next scientific question to pursue after a result, obstacle, or open investigation. [SKILL.md](skills/research-frontier-selector/SKILL.md) · Reconciled source
- **[Scenario & Oracle Engineering](skills/scenario-oracle-engineering/README.md)** — Plain language: create revealing test scenarios and checks when the correct answer is unknown, expensive, or incomplete. [SKILL.md](skills/scenario-oracle-engineering/SKILL.md) · Reconciled source
- **[Scientific Dataset & Ground Truth Engineering](skills/scientific-dataset-engineering/README.md)** — Plain language: design a scientific dataset, labels, sampling plan, synthetic data, or ground truth for training and evaluation. [SKILL.md](skills/scientific-dataset-engineering/SKILL.md) · Reconciled source
- **[Scientific Experiment Architect](skills/scientific-experiment-architect/README.md)** — Plain language: design an experiment to test a hypothesis, reveal a mechanism, or distinguish two theories. [SKILL.md](skills/scientific-experiment-architect/SKILL.md) · Reconciled source
- **[Scientific Reference Guard (Experimental)](skills/scientific-reference-guard/README.md)** — Experimental opt-in tool for verifying whether a candidate cited work is linked to the raw bibliography of a specific historical manuscript version. [SKILL.md](skills/scientific-reference-guard/SKILL.md) · Admitted source · **Source only (owner scope)**
- **[Skill Supply-Chain Intake](skills/skill-supply-chain-intake/README.md)** — Plain language: check whether a third-party skill package or repository is safe and trustworthy before I install or adopt it. [SKILL.md](skills/skill-supply-chain-intake/SKILL.md) · Reconciled source
- **[Target First Inference](skills/target-first-inference/README.md)** — Plain language: decide what can be known from incomplete data, whether a decision is already settled, and what evidence is missing. [SKILL.md](skills/target-first-inference/SKILL.md) · Reconciled source
- **[Three Layer Semantic Learnability](skills/three-layer-semantic-learnability/README.md)** — Separate law or structural identifiability, query-answer identifiability and observed receiver learnability in heterogeneous semantic transfer. [SKILL.md](skills/three-layer-semantic-learnability/SKILL.md) · Admitted source · **Source only (owner scope)**

[Back to categories](#all-skills)

</details>

### Software engineering

<details>
<summary>Browse 24 Skills</summary>

- **[API And Interface Design](skills/api-and-interface-design/README.md)** — Plain language: design a stable API with REST or GraphQL endpoints, module boundaries and contracts between frontend and backend services. [SKILL.md](skills/api-and-interface-design/SKILL.md) · Reconciled source
- **[Browser Testing With Devtools](skills/browser-testing-with-devtools/README.md)** — Plain language: test a website in a real browser for console, network, performance, accessibility and visual rendering using developer tools evidence. [SKILL.md](skills/browser-testing-with-devtools/SKILL.md) · Reconciled source
- **[CI CD And Automation](skills/ci-cd-and-automation/README.md)** — Plain language: set up or fix a CI/CD pipeline, automated tests, quality gates, GitHub Actions checks, or deployment workflow for my project. [SKILL.md](skills/ci-cd-and-automation/SKILL.md) · Reconciled source
- **[Code Review And Quality](skills/code-review-and-quality/README.md)** — Plain language: review code or a pull request before merging and judge its quality and risks. [SKILL.md](skills/code-review-and-quality/SKILL.md) · Reconciled source
- **[Code Simplification](skills/code-simplification/README.md)** — Plain language: simplify or refactor working code so it is clearer, easier to read and maintain, without changing what it does. [SKILL.md](skills/code-simplification/SKILL.md) · Reconciled source
- **[Data Quality and Integration](skills/data-quality-and-integration/README.md)** — Plain language: clean and join messy tables safely, remove duplicates, fix mismatched records, and reconcile conflicting values before analysis or reporting. [SKILL.md](skills/data-quality-and-integration/SKILL.md) · Reconciled source
- **[Debugging And Error Recovery](skills/debugging-and-error-recovery/README.md)** — Plain language: debug a bug, failing test, broken build or unexpected error and find the root cause. [SKILL.md](skills/debugging-and-error-recovery/SKILL.md) · Reconciled source
- **[Deprecation And Migration](skills/deprecation-and-migration/README.md)** — Plain language: retire an old system, API, or feature and migrate users or code to the replacement without breaking what still depends on it. [SKILL.md](skills/deprecation-and-migration/SKILL.md) · Reconciled source
- **[Documentation And ADRS](skills/documentation-and-adrs/README.md)** — Plain language: write an architecture decision record or durable documentation explaining a technical choice, alternatives considered, reasons, and how to roll back. [SKILL.md](skills/documentation-and-adrs/SKILL.md) · Reconciled source
- **[Doubt Driven Development](skills/doubt-driven-development/README.md)** — Plain language: stress-test a risky design or code change by hunting hidden assumptions, failure modes, and counterexamples before we rely on it. [SKILL.md](skills/doubt-driven-development/SKILL.md) · Reconciled source
- **[Frontend UI Engineering](skills/frontend-ui-engineering/README.md)** — Plain language: build or improve the visible part of a website or app, including layout, components and interactive state. [SKILL.md](skills/frontend-ui-engineering/SKILL.md) · Reconciled source
- **[Git Workflow And Versioning](skills/git-workflow-and-versioning/README.md)** — Plain language: plan Git branches, commits, merges, releases, version numbers and changelogs for a software project without conflicts. [SKILL.md](skills/git-workflow-and-versioning/SKILL.md) · Admitted source
- **[Human Factors & Usability Engineering](skills/human-factors-and-usability-engineering/README.md)** — Plain language: make an interface, product or process easier and safer for people to use, including elderly and disabled users. [SKILL.md](skills/human-factors-and-usability-engineering/SKILL.md) · Reconciled source
- **[Incremental Implementation](skills/incremental-implementation/README.md)** — Plain language: build a big feature or code change in small safe steps instead of writing everything at once. [SKILL.md](skills/incremental-implementation/SKILL.md) · Reconciled source
- **[Observability And Instrumentation](skills/observability-and-instrumentation/README.md)** — Plain language: add logging, metrics, tracing and alerts to production code so failures and behavior are visible and diagnosable. [SKILL.md](skills/observability-and-instrumentation/SKILL.md) · Reconciled source
- **[Performance Optimization](skills/performance-optimization/README.md)** — Plain language: profile software or scientific code, find the real speed bottleneck, and make it faster without breaking correctness. [SKILL.md](skills/performance-optimization/SKILL.md) · Reconciled source
- **[Planning And Task Breakdown](skills/planning-and-task-breakdown/README.md)** — Plain language: break a large project or specification into ordered, checkable tasks that show what depends on what. [SKILL.md](skills/planning-and-task-breakdown/SKILL.md) · Reconciled source
- **[Premortem](skills/premortem/README.md)** — Plain language: stress-test a plan or decision by imagining it failed and finding what could kill it beforehand. run a premortem on any plan, launch, product, hire, strategy, roadmap, partnership, architecture change, or high-cost decision. use when the user says premortem this, run a premortem, what could kill this, future-proof this, stress test this plan, what am i missing, find blind spots, what could go wrong, poke holes in this, devil's advocate this, where will this break, or when a plan needs failure-first analysis before commitment. do not trigger for simple factual questions, open invention or ordinary feedback without a concrete plan or decision, or standalone mathematical reverse scenario construction. [SKILL.md](skills/premortem/SKILL.md) · Reconciled source
- **[Recurring Workflow Design](skills/recurring-workflow-design/README.md)** — Plain language: design a reliable repeated report, reminder, review, or cross-app workflow that handles changes, duplicates, delays, and failures. [SKILL.md](skills/recurring-workflow-design/SKILL.md) · Reconciled source
- **[Security And Hardening](skills/security-and-hardening/README.md)** — Plain language: make software safer against attacks by fixing login, permissions, sensitive data, inputs, integrations, and tool access. [SKILL.md](skills/security-and-hardening/SKILL.md) · Reconciled source
- **[Shipping And Launch](skills/shipping-and-launch/README.md)** — Plain language: prepare my app for production launch with a checklist, monitoring, staged rollout, and a rollback plan if something breaks. [SKILL.md](skills/shipping-and-launch/SKILL.md) · Reconciled source
- **[Source Driven Development](skills/source-driven-development/README.md)** — Plain language: build with a framework or API using its current official docs and installed version so the code actually matches. [SKILL.md](skills/source-driven-development/SKILL.md) · Reconciled source
- **[Spec Driven Development](skills/spec-driven-development/README.md)** — Plain language: write clear requirements and acceptance criteria before building something ambiguous, critical, or safety-sensitive. [SKILL.md](skills/spec-driven-development/SKILL.md) · Reconciled source
- **[Test Driven Development](skills/test-driven-development/README.md)** — Plain language: write failing tests first, then implement code test by test to prove the behavior works. [SKILL.md](skills/test-driven-development/SKILL.md) · Reconciled source

[Back to categories](#all-skills)

</details>

### Statistics and inference

<details>
<summary>Browse 13 Skills</summary>

- **[Bayesian Model Construction & Criticism](skills/bayesian-model-construction-and-criticism/README.md)** — Plain language: build or check a Bayesian model with priors, posterior uncertainty and predictive tests. [SKILL.md](skills/bayesian-model-construction-and-criticism/SKILL.md) · Reconciled source
- **[Causal Effect Identification](skills/causal-effect-identification/README.md)** — Plain language: work out whether something actually causes an effect, and what evidence would prove it. [SKILL.md](skills/causal-effect-identification/SKILL.md) · Reconciled source
- **[Causal Structure Discovery](skills/causal-structure-discovery/README.md)** — Plain language: discover a causal graph structure showing which variables influence which, from observational or experimental evidence with possible hidden confounding. [SKILL.md](skills/causal-structure-discovery/SKILL.md) · Reconciled source
- **[Forecasting & Coherent Scenarios](skills/forecasting-and-coherent-scenarios/README.md)** — Plain language: forecast sales, demand or another quantity over time, with coherent scenarios and uncertainty. [SKILL.md](skills/forecasting-and-coherent-scenarios/SKILL.md) · Reconciled source
- **[Human & Social Measurement](skills/human-and-social-measurement/README.md)** — Plain language: measure differences between groups with surveys or tests while checking for bias, wording effects and faulty instruments. [SKILL.md](skills/human-and-social-measurement/SKILL.md) · Reconciled source
- **[Rare Event & Reliability Engineering](skills/rare-event-and-reliability-engineering/README.md)** — Plain language: estimate rare, clustered, or cascading failures and design redundancy, maintenance, or inspection to improve reliability. [SKILL.md](skills/rare-event-and-reliability-engineering/SKILL.md) · Reconciled source
- **[Reverse Scenario Discovery](skills/reverse-scenario-discovery/README.md)** — Plain language: work backwards from a desired or feared outcome to find what events, decisions, or shocks could produce it. [SKILL.md](skills/reverse-scenario-discovery/SKILL.md) · Reconciled source
- **[Robust Intervention Designer](skills/robust-intervention-designer/README.md)** — Plain language: choose a policy or intervention that still works in the worst case under uncertainty. [SKILL.md](skills/robust-intervention-designer/SKILL.md) · Reconciled source
- **[Scientific Evidence Synthesis](skills/scientific-evidence-synthesis/README.md)** — Plain language: combine findings from multiple studies to reach a conclusion no single study establishes, including conflicting results. [SKILL.md](skills/scientific-evidence-synthesis/SKILL.md) · Reconciled source
- **[Statistical Design & Randomization](skills/statistical-design-and-randomization/README.md)** — Plain language: design a randomized trial or A/B test whose results support valid statistical conclusions. [SKILL.md](skills/statistical-design-and-randomization/SKILL.md) · Reconciled source
- **[Stochastic Sequential Decision Design](skills/stochastic-sequential-decision-design/README.md)** — Plain language: plan step-by-step decisions under randomness where each choice adapts to observations, rewards, and failure risk over time. [SKILL.md](skills/stochastic-sequential-decision-design/SKILL.md) · Reconciled source
- **[Stochastic Thermodynamic Reasoning](skills/stochastic-thermodynamic-reasoning/README.md)** — Plain language: analyze entropy production, irreversibility, and probability currents in a random physical process with cycles and detailed balance. [SKILL.md](skills/stochastic-thermodynamic-reasoning/SKILL.md) · Reconciled source
- **[Uncertainty Calibration & Abstention Design](skills/uncertainty-calibration-abstention/README.md)** — Plain language: make predictions with honest uncertainty ranges and rules for when the system should abstain instead of answering. [SKILL.md](skills/uncertainty-calibration-abstention/SKILL.md) · Reconciled source

[Back to categories](#all-skills)

</details>
<!-- END GENERATED SKILL DIRECTORY -->

## What the evidence supports

A mathematical result carries the assumptions and proof of its claim. An executable demonstration checks its declared representation and fixtures. An experimental method or hypothesis needs evidence for the setting where it will be used. The changelog and Skill references record those boundaries, including ties, adverse cases and open questions. Repository CI checks structure and scoped behavior. General AI performance gains require independent measurements against a strong direct baseline.

## Project and licensing

[Architecture](docs/ARCHITECTURE.md) · [Contribute](CONTRIBUTING.md) · [Citation](CITATION.cff) · [Security](SECURITY.md) · [Release notes](docs/RELEASE.md)

This is the canonical full-library source. The [architecture](docs/ARCHITECTURE.md) explains source admission and Skill anatomy. The [release guide](docs/RELEASE.md) records publication readiness and the settings for the first public release.

The [MIT License](LICENSE) covers original material that FSDP Skills contributors have authority to license. Third-party notices and materials under review are identified in [licensing and release notes](docs/RELEASE.md#licensing-and-disclosure). Report security or private-data concerns through the [security policy](SECURITY.md).
