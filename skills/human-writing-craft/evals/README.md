# Proposed regression cases — not executed model evaluations

`regression_cases.json` contains 24 curated writing prompts and expected failure conditions: Arabic/English/French, draft/edit/coach/audit, science/formal/technical/literary/business/public. These prompts are a test **specification**, not model responses or proof of quality.

To run a future test, give each prompt and the same source context to a direct model arm and a skill-guided arm (separate runs), then archive actual output and compute blinded human preferences after hard semantic checks. Do not add extra material to the skill arm. Use `references/evaluation-protocol.md` for gates and model-version logging.

`must-preserve` anchors in fixtures include lexical concepts as well as exact literals. An exact string missing from a paraphrase **does not automatically prove semantic error**; an editor must check the meaning. Conversely, passing exact-anchor checks does not prove semantic fidelity.

Negative transfer is intentional in the cases: not every rhetorical contrast is bad, a beautiful literary sentence can merit no edits, and an author who asks for coaching should retain control.
