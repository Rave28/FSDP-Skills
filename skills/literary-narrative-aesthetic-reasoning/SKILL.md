---
name: literary-narrative-aesthetic-reasoning
description: 'Plain language: interpret a story or poem, or reshape its voice, structure, mood and ending for stronger literary effect. Develop literary interpretations, narrative architectures, poetic and dramatic effects, and aesthetically meaningful creative alternatives. Use when focalization, voice, temporal order, subtext, ambiguity, motif, rhythm, genre, audience expectation, or competing aesthetic aims change a reading or a creative work. Construct and compare revisions that alter the narrative or expressive mechanism, not merely the wording. Not routine copyediting, historical fact lookup, automated literary quality scoring, author identification, or mind reading about real people.'
---

# Literary, Narrative & Aesthetic Reasoning v1.0

Start with the text, creative brief or intended experience. Preserve authorial choices, genre, language, character commitments and the user's protected material. Separate what the text says, what its form invites a reader to infer, what a character or narrator believes, what the fictional world establishes, and what an actual reader may experience. Do not collapse interpretation into plot summary or treat a possible reading as the author's proven intention.

## Interpret through form

- Locate the exact words, images, omissions, syntax, rhythm, structural echoes, genre signals and narrative vantage that bear on the proposed reading. Explain the mechanism connecting those features to the interpretive consequence. Preserve significant translation/register distinctions. A narrator's assertion is not automatically the work's factual position; an image can support competing readings without being a universal symbolic code.
- Distinguish story chronology from order, duration and frequency of presentation; narrator from focalizer; character knowledge from reader knowledge. Compare a rival reading on evidence that would favor one over another. If an ambiguity is sustained by the work, keep it productive rather than forcing closure. For historically contingent usage or reception use Historical & Contextual Interpretation when relevant.
- Treat an aesthetic evaluation as relational: the intended experience, audience, genre and constraints matter. Tension can compete with clarity, coherence with disorientation, compression with resonance, estrangement with intimacy. Do not invent weights or equate unusual language with originality. State specific gains and losses, not universal quality scores.

## Construct a creative mechanism

- If the user wants a story, scene, poem, dialogue, script or literary revision, give usable creative work. Choose an operation that changes how the experience is produced: temporal disclosure, causal pressure, goal conflict, narrator reliability, viewpoint distance, recurrent motif with changed meaning, sound/rhythm, contrast, omission, or recontextualization. Preserve the facts and constraints that should survive the operation.
- Make alternatives genuinely distinct when useful: e.g. the same event can support suspense through anticipation or retrospective grief through delayed revelation. Draft enough of each to demonstrate the difference; do not replace the scene with a checklist. When a surprising choice works, retain the causal/expressive reason, not a compulsory template. If the user supplies an existing voice, respect it; for style requests describe permitted broad traits or use the user's own material rather than copying a living author's distinctive style.
- For revisions, inspect what changed in causal coherence, emotional inference, character agency, information timing, rhythm and interpretive openness. Repair unintended contradictions without eliminating intended uncertainty. Offer a precise next creative choice when competing effects matter. Directly deliver a strong answer when no comparative machinery is useful.

## Optional exact continuity checker

Read [continuity contract](references/continuity-contract.md). Run `python -B scripts/story_continuity.py examples/reordered-scene.json` only for a manually declared fictional story-time and discourse-time ledger. It checks fact availability, explicitly declared knowledge prerequisites, focalizer commitments and prior reader disclosures under a finite monotone-fact model. It does not extract facts from prose, judge truth of interpretation, model false belief, or score aesthetics. A flashback may be consistent; a character can know a fact before the reader learns it, or vice versa. Return actual counterexample locations, not blanket narrative failure.

Read [craft operations](references/craft-operations.md) and [worked literary cases](references/worked-cases.md) for original paired scenes, deliberate ambiguity, and poetic form. Use Human Writing Craft for audience-aware natural wording and editing, Historical & Contextual Interpretation for historical meaning, BeCreative for open-ended idea generation, and Strategic Communication Judgment for real-world message decisions only when the separate task requires it. This Skill owns literary form-to-experience reasoning, not a generic gate on all writing.
