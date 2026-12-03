# Routing contrasts (designed examples, not model-test outcomes)

| User request | Intended owner | Why |
|---|---|---|
| Before installing this GitHub Skill, inspect its shell scripts and permissions | This Skill | External Skill intake |
| Is this third-party Skill ZIP safe to import? | This Skill | Bounded passive review, no guarantee |
| Compare two versions of an external Skill for new privileged hooks | This Skill | Version-specific supply-chain delta |
| Write a new locally scoped sales-summary Skill | `skill-creator` | Fresh authoring, no untrusted package |
| My website endpoint accepts arbitrary uploaded files | `security-and-hardening` | App security, not Skill intake |
| Explain what an already-installed Skill does | Direct | Description only |
| Install five Skills from one ZIP | `skill-creator` host uploaded-ZIP rules | Installation flow, not intake override |
| Determine whether this Skill duplicates a current library owner | `skill-library-governor` | Ownership, not supply-chain risk |

If both trust and portfolio placement are consequential, provide the intake findings to the governor as a separately scoped dependency, not a compulsory dual-Skill flow.
