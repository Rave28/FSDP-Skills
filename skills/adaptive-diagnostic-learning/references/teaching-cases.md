# Worked cases and negative transfer

## Fractions: preserve the valid sub-rule
Learner says 3/8 > 2/3 because 3 > 2. A numerator comparison is valid when denominators are equal and positive; preserve that insight. Contrast 3/8 versus 2/3 using common denominators (9/24 versus 16/24) or cross-products with positive denominators. Explain why equal-sized parts matter. Ask a new prediction with a justification, e.g. compare 2/3 and 3/7; later change representation to proportions of equal wholes and include equal-denominator cases. A memorized larger-numerator response and cross-product reasoning diverge in the unequal denominator contrast. The bundled fraction_transfer.json models only these two strategies, bounded mismatches, and coded side selections. Other shortcuts (always choosing left/right, denominator-only, remembering a visual pattern) may remain compatible. Ask for reasoning and choose additional contrasts if those rivals matter. No human answers are supplied in this example.

## Physics: discriminate force and velocity
State the ideal assumptions (constant mass, inertial reference frame, net force). A correct answer for a stationary body at zero net force may arise from Newton's law or a rule that zero force always means zero velocity. Construct a body initially moving on a frictionless track with net force zero. Ask what happens to its velocity and why. Preserve the idea that a zero net force produces no acceleration; clarify that acceleration is change in velocity, not velocity. Then give a fresh contrasting case with negative net force and positive velocity, asking about acceleration and the immediate direction of motion. The misconception is a candidate explanation, not a diagnosis; misunderstanding the phrase net force or a slip is another explanation.

## Programming: object identity versus value
If a learner predicts `b=a; b.append(2)` changes only b, distinguish reassignment of a name from mutation of a shared object. Show the same assignment with reassignment `b=[2]` and with in-place mutation. Preserve their valid insight that rebinding b need not rebind a. Ask for a prediction using dictionaries or another mutable container, and require explanation of aliasing. Include an independent-copy case. Validate the actual language/runtime semantics; do not generalize Python aliasing rules to every language. A correct response after seeing the exact code is not a fresh independent test.

## Language learning: context-sensitive meaning
A learner associates 'fine' with 'good'. Preserve this reading in a greeting; show a new context in which it denotes a monetary penalty or small particle size. Ask for meaning from context and sentence construction rather than demand English-only answers from someone who needs a translation. Treat language and notation access as separate from conceptual competence. Do not infer stable cognitive traits from response fluency.

## Failure cases
- A quiz score hides a correct alternative derivation or a wrong heuristic that happened to give the answer. Preserve the exact working and revise the strategy hypotheses.
- A diagnostic question is answer-revealing; assisted success cannot prove pre-instruction understanding. Start a new phase and use fresh independent evidence when needed.
- Two hypotheses give the same responses on all available tasks. Report ambiguity or use common instruction, not an invented classification.
- Every modeled hypothesis is inconsistent with the real response. Inspect question, coding and model class; don't force a label.
- Different labels require identical corrective moves. No need to identify a complete latent strategy before teaching.
- A correct response in an immediately practiced format does not establish retention or transfer. A later test is a separate observation, not an assumed result.
