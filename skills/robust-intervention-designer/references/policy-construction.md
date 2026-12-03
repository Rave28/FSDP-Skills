# Policy construction patterns

Choose an appropriate representation and adapt it to the actual model. The examples are exact mathematical illustrations under declared assumptions, not evaluated Skill behavior or field evidence.

## One-step common action

For each actor observation y, let W_y be the nonempty set of compatible worlds and A(w) the feasible actions. If success means G(w,u), then the safe common-action set is

    C(y) = intersection over w in W_y of {u in A(w): G(w,u)}.

Construct u(y) in C(y). A nonempty intersection establishes feasibility for that observation and stated class. For a whole observation domain, provide a well-defined implementable selection across its relevant nonempty classes; in a continuous model check measurability, regularity or computational constraints if the claim requires them. An empty intersection for an actually possible y rules out an observation-only policy for that class. A world-specific safe action for every world does not establish a common action.

If constraints are affine over a polytope, robust constraint reduction to extreme points may be valid for affine expressions (or appropriate convex maxima), subject to the actual domain and assumptions. A grid sample is not the same as enumerating all vertices or proving a bound.

## Sequential policy synthesis on a finite scenario tree

Represent each actual scenario by one coherent exogenous world, including persistent parameters and a joint disturbance path. At time t, group reachable histories by what the actor has actually observed, including previous known actions and permitted measurements. Assign one decision to each information set. Choose a legal action and derive the possible next histories and observations under that action. For terminal success, reason backward through a finite horizon: an information set is viable if there exists an admissible common action whose every possible next information branch admits a feasible continuation. This recursion assumes the chosen representation preserves relevant histories and shared uncertainty; use full compatible history/model sets if current state alone is insufficient. Under partial observability, do not run a full-information state recursion and call its policy implementable.

For a finite explicit scenario/policy class, exhaustive feasible enumeration can prove exactness if completeness is established. More general control problems may need invariant sets, mixed-integer constraints or analytic bounds. An existential trajectory is not a robust policy, and a failure to solve an optimization instance does not prove infeasibility.

## Worked example: information versus attainable target

Let x in {-2,2}, disturbance d in [-1,1], allowed u in [-2,2], and x'=x+u+d. With exact x, u=-x gives |x'|<=1. If the only observation is y=|x|=2, both states require a common u. The worst absolute value over d for fixed x is |x+u|+1. Maximizing over the two x gives 3+|u|. The best common action u=0 guarantees radius 3, and radius 1 is impossible with that information and action class. Observing the sign restores radius 1; noisy sign information that leaves both possibilities admissible does not restore that exact worst-case guarantee. The radius-3 design is a different objective, not a repair of the original radius-1 requirement. Seek alternative actuators or mechanisms if the original target must be preserved.

## Worked example: use the joint constraint to avoid a false impossibility

Two loads a,b each lie in [0,1] but satisfy a+b=1. A shared controllable supply u in [0,1] must cover a+b. The common policy u=1 succeeds on the exact joint set. Treating the marginals independently creates the spurious case a=b=1 and makes the same bound appear impossible. The product of the marginal intervals is a conservative outer set, not the true joint set. Infeasibility on it is not an impossibility proof. Recover the coupling if it is justified, or report conditional feasibility if it is not known.

## Useful alternative designs

- Information substitution: remove a hidden variable from the action law through a robust invariant or alternative mechanism.
- Information acquisition: ask for an observation only if its possible classes allow genuinely different feasible decisions. Include availability and measurement errors.
- Actuator redesign: determine which common safe-action constraint is limiting and propose a bounded permissible change.
- Adaptive timing: defer a reversible decision until discriminating evidence arrives while maintaining interim safety.
- Objective frontier: derive achievable guarantees as a function of the actual permissible action/information changes; keep the originally requested target visible.

Do not infer that any information or actuator is physically obtainable from a mathematical sufficiency result. Preserve conditional value when deployment is unknown.
