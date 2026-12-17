<img src="skills/target-first-inference/assets/icon.svg" width="56" height="56" alt="FSDP Skills mark">

# FSDP Skills

**Reusable Agent Skills for scientific discovery, mathematics, engineering and professional work.**

FSDP Skills gives researchers, engineers, developers and other practitioners concrete methods to use with an AI agent. A Skill can turn an open-ended question into a testable construction, find a counterexample to an inference, carry measurement uncertainty into a decision, or preserve the evidence behind a design change. Skill folders pair instructions with the references, examples and executable checks that the method actually needs.

[![Validate library](https://github.com/Rave28/FSDP-Skills/actions/workflows/validate.yml/badge.svg)](https://github.com/Rave28/FSDP-Skills/actions/workflows/validate.yml)
[![Agent Skills format](https://img.shields.io/badge/format-Agent%20Skills-157a75)](https://agentskills.io/specification)
[![MIT terms for original work](https://img.shields.io/badge/original%20work-MIT-24496b)](LICENSE)

[Browse the full catalog](catalog/README.md) · [Install one Skill](docs/INSTALL.md) · [Contribute](CONTRIBUTING.md) · [Cite the library](CITATION.cff)

## Start with your problem

| Question | Start with | What to ask for |
| --- | --- | --- |
| Can the data determine which action is better? | [Target-First Inference](skills/target-first-inference/SKILL.md) | Bound the decision contrast over jointly compatible states. If its sign is ambiguous, show two states with opposite rankings. |
| Can a computation certify the mathematical result I need? | [Certified Numerical Linear Algebra](skills/certified-numerical-linear-algebra/SKILL.md) | State the target claim and produce an independently checkable residual or dual certificate under the stated assumptions. |
| Which measurement could change an engineering decision? | [FSDP Observability Design](skills/fsdp-observability-design/SKILL.md) | Compare feasible measurement designs on a decision-relevant quantity, including noise and nuisance effects. |
| How can I advance a stalled research question? | [FSDP Creativity First](skills/fsdp-creativity-first/SKILL.md) | Try a construction, adversarial example or change of representation. Show what each candidate establishes and where it fails. |
| Do these two tables describe the same operational facts? | [Data Quality and Integration](skills/data-quality-and-integration/SKILL.md) | Reconcile units, keys and missing values while retaining unresolved disagreements and source lineage. |

## Quick start

Clone the repository when you have access and install a single Skill into a project. From the project root, with the library checked out next to the project:

```sh
mkdir -p .agents/skills
test ! -e .agents/skills/target-first-inference &&
  cp -R ../FSDP-Skills/skills/target-first-inference .agents/skills/
```

In Codex, select `$target-first-inference` and enter “Two schedules share an unknown delay. Under these constraints, can either schedule be certified better for every compatible delay?” Provide your constraints, observations and decision rule. The [installation guide](docs/INSTALL.md) covers ChatGPT and Claude, selective ZIP builds, composition and troubleshooting.

## What the evidence supports

A mathematical result carries the assumptions and proof of its claim. An executable demonstration checks its declared representation and fixtures. An experimental method or hypothesis needs evidence for the setting where it will be used. The changelog and Skill references record those boundaries, including ties, adverse cases and open questions. Repository CI checks structure and scoped behavior. General AI performance gains require independent measurements against a strong direct baseline.

## Project and licensing

This is the canonical full-library source. The [architecture](docs/ARCHITECTURE.md) explains source admission and Skill anatomy. The [release guide](docs/RELEASE.md) records publication readiness and the settings for the first public release.

The [MIT License](LICENSE) covers original material that FSDP Skills contributors have authority to license. Third-party notices and materials under review are identified in [licensing and release notes](docs/RELEASE.md#licensing-and-disclosure). Report security or private-data concerns through the [security policy](SECURITY.md).
