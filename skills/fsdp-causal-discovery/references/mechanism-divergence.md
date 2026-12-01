# AI-mechanism discovery, not unfocused physics brainstorming

Only activate after recording an AI behavior bottleneck, single controllable intervention, baseline, checker, matched budget and stop. Distinguish mechanisms by *operations on an input/output*:

1. **Representation switch:** map x to y and back, annotate preserved invariants and lossy cases; M1 already tests this and remains frozen.
2. **Assumption inversion:** search for smallest premise whose removal flips the outcome; measure whether a model finds actual counterexamples more often, versus direct prompting.
3. **Verifier-first:** generate only when simple exact cheap checks cannot answer; compare with strong tool-using direct baseline at same full budget.
4. **Candidate-selection by falsifiability:** prefer a candidate with a cheaper decisive null test; no invented numeric information gain/cost without justified probabilities.
5. **Failure-conditioned repair:** supply a genuine development failure once, test on fresh controls against equivalent-budget neutral/shuffled feedback.
6. **Delayed exemplar exposure:** independent first answer before examples, then evidence-conditioned regeneration; measure against examples-first at matched context and attempts.

Generate at most three different candidates for a single D decision; preserve a meaningful exploratory alternative when feasible. For each give observable behavioral change, strongest null, one cheap falsifier, verifier eligibility, and cost exposure. If a candidate is a restatement of current FSDP P2 or M1, mark `KNOWN_NO_DELTA`. Do not call numerical toy success a world-first discovery. The correct output may be `NO_SURVIVOR`.
