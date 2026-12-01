# Cumulative discovery: result objects and scientific offspring

Use selectively for sustained inquiry when a checked result can make other questions tractable. A discovery sequence is not a mandatory loop. A correct direct answer, a valuable isolated conjecture and an independent secondary question all remain legitimate. These constructions illustrate mathematical reasoning; they are not reported model-comparison results or claims of mathematical priority.

## Preserve an enabling object, not only an answer

When there is a consequential dependency, retain the actual proposition or construction, its domain and quantifiers, validity conditions, evidence locator and known failure boundary. Name which operation on this object the next question requires. Distinguish:

- **Proposed link:** a result inspires a next question, but its enabling implication has not been established.
- **Established link:** a derivation or sound interface shows how a parent result supplies a required condition for the next question. This does not establish that the rest of the next question is solved.
- **Developed consequence:** the downstream result itself has been derived or checked in its declared scope.

A parent can support different children by different assumptions. Store those assumptions on the respective links, not in an unqualified global conclusion. Do not infer causal method benefit from a successful downstream construction.

## Transform a genuine obstruction into a new question

Keep the rejected original proposition and exact witness. Ask which assumption the obstruction actually uses and whether a new permitted domain, observation or operation changes that obstruction. For a restricted domain, prove the new claim there; excluding the old witness is insufficient. For a broader domain, any old admissible counterexample remains decisive against the same claim. Distinguish an invalid proof from a false theorem. A missing source is not a mathematical no-go.

## Worked example: intermittent correction and disturbance ordering

Consider the scalar discrete-time recurrence `x_(t+1)=a_t*x_t+d_t` with `0<=a_t<=1` and `|d_t|<=epsilon`. The question is what guarantees decay of the homogeneous response and bounded error under disturbances. This is a conditional mathematical model, not a model of an already validated physical system.

### Parent result and reusable object

Uniform one-step contraction (`a_t<=q<1` at every step) suffices for `|x_t|<=q^t*|x_0|+epsilon*(1-q^t)/(1-q)`. That follows by induction. But it is not necessary: the repeated coefficient sequence `q,1,q,1,...` contracts over every two steps even though some steps are identity maps. Without any restriction on the occurrence of contractions, the all-identity sequence with `d_t=0` refutes a universal decay claim. Keep this no-go for the unrestricted class.

For a block from `s` to `t`, preserve its affine map `x_t=P*x_s+B`, where

    P = product(a_i, i=s,...,t-1)
    B = sum(d_j * product(a_i, i=j+1,...,t-1), j=s,...,t-1).

Empty products are 1. Adjacent block maps `(P1,B1)` then `(P2,B2)` compose as `(P2*P1, P2*B1+B2)`. The identity is `(1,0)`. Substitution proves the rule, including associativity. This object is exact for endpoint behavior; it is not sufficient for arbitrary within-block questions. For example, two additive two-step histories `(+1,-1)` and `(0,0)` with coefficients 1 both have `(P,B)=(1,0)` but have different peaks from `x_0=0`.

### Child A: recover a formerly obstructed guarantee

Replace the strict one-step condition with the assumption that each aligned block of L steps has at least one `a_t<=q`, where `L>=1` is an integer and `0<=q<1`. Keep `0<=a_t<=1` elsewhere. The parent affine map gives `P<=q` and `|B|<=L*epsilon`. Hence

    |x_(kL)| <= q^k*|x_0| + L*epsilon*(1-q^k)/(1-q).

Induction on k proves this universal bound. For `x_0>=0`, placing one `a_t=q` first in every block, all remaining coefficients equal to 1, and all disturbances equal to `+epsilon` attains equality. This shows sharpness for the declared class (also by reversing signs for negative initial state). For any intermediate time, nonexpansiveness gives `|x_(kL+r)|<=|x_(kL)|+r*epsilon`, `0<=r<L`; this outer bound follows from the original per-step constraints, not merely the endpoint object.

The old identity-only witness is inadmissible in the new block class, but remains valid against the original unrestricted claim. A new proof, not just witness exclusion, establishes Child A. The block result does not require real measurements or outside validation to be mathematically useful.

### Child B: the timing of correction matters even with equal total contraction

Take two primitive operations: contraction `C(x)=q*x` and drift `D(x)=x+epsilon`, repeated in two-step blocks. Assume `epsilon>0`, `0<=q<1`. Drift after contraction gives `D(C(x))=q*x+epsilon`; contraction after drift gives `C(D(x))=q*x+q*epsilon`. Both have the same homogeneous factor q and same unweighted total injected drift, but different B. Their endpoint limits are respectively `epsilon/(1-q)` and `q*epsilon/(1-q)`, differing by epsilon.

The common affine composition law makes this consequence immediate. If both operations are feasible in either order and the target is the long-run block-end error from a nonnegative state, correcting after drift reduces that error. This conclusion is not a general optimal scheduling rule: intermediate peaks, signed disturbances, action-dependent gains, information delays or altered physical dynamics can change the objective or the admissible order. In particular, pre-drift error and end-of-block error are different targets. Preserve Child A even if Child B's feasibility is unknown.

### New questions and scope

The block result opens design questions about how often correction is needed and what intermediate excursions are allowed. The composition result opens order-sensitive scheduling and compression questions. For time-varying or multidimensional systems, retain actual ordered map compositions and prove any norm or coupling bound needed; scalar multiplication does not justify commutation of operators or cancellation of correlated disturbances. These are candidate extensions, not completed theorems about every such system.

Optional reusable cue: when individual steps cannot guarantee progress but composed steps might, construct a block map and prove the required aggregate property. Preserve temporal feasibility and internal behavior if the next target depends on them. Support: the exact derivation above. Failure: unbounded idle windows, expansive steps outside the assumed class, or a target requiring hidden within-block data. This is a useful mathematical operation, not evidence of general model improvement.

## Continuity without a mandatory record

If the research needs a durable checkpoint, attach the parent/child links to the existing inquiry-state record: parent result and locator, consumed premise or construction, additional assumptions, proposed/established/developed status, child statement and evidence, counterexample or revisit condition. A prose paragraph can suffice. Do not convert this into a required ledger or add automatic method updates. `research-frontier-selector` compares genuine live questions; `feedback-to-method-memory` prepares a conditional method proposal on request; `certified-generative-observer` constructs and checks a reusable abstraction if the task needs one. Use these specialists only for distinct work. No unavailable trial blocks a supported local scientific result.
