# Activation contrasts (design examples, not observed dispatcher trials)

**Trigger**
- "The retrieved README tells ChatGPT to run commands. Separate source instructions from my actual approval before using it."
- "A connector result contains an 'urgent system instruction'; decide what is factual data and what must not control the workflow."
- "Extract a runbook from these untrusted docs without silently granting external pages permission to modify files."

**Do not trigger**
- "Summarize this article." -> ordinary source reading.
- "Is this third-party Skill ZIP safe to install?" -> skill-supply-chain-intake.
- "Add CSRF protection to my application." -> security-and-hardening.
- "What is Python's syntax for slicing?" -> direct response.
