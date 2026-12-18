# Exact bounded belief reach-avoid

## Receiving contract

A finite action-selected plant has a nonempty initial state set, a complete deterministic observation label per state, and for each state a menu of selectable actions with nonempty finite sets of possible successor states. The actor sees the current label, remembers its own prior actions and observations, and selects one action at a time. Every possible successor is adversarially eligible; there are no independent autonomous transitions between modeled actions. The state must encode all consequential retained history, including unresolved effects, resource usage, permissions and eligibility if relevant. The safe set contains every state allowed at a decision epoch; every intermediate effect must also be safe or modeled explicitly. Stopping is an available operation exactly when all currently compatible states belong to the goal. No probability law or physical implementation is implied.

Do not use a missing response as proof that an effect is absent. A real retry requires independently established idempotence or absence plus no late effect, current authority and actual execution feasibility. A model may include uncertain effects, an explicit reconciliation action, and a separate acknowledgment of an already completed effect. Never synthesize authority or infer a stopping certificate from a tool receipt.

## Recurrence

An actor-history cell B is the nonempty set of all possible current states consistent with the initial set and this exact observation/action history. With k remaining actions, let V(B,k) be the minimum worst number of actions needed to reach a justified stop while remaining safe, or infinity if impossible within k.

- If any member is unsafe, V is infinity.
- If B is contained in the goal, V is zero.
- Otherwise V(B,0) is infinity.
- For k>0 take the intersection of all menus in B. For a common action a, let P be the union of its successors over B. Each delivered observation o gives the nonempty cell B_a,o of states in P with label o. Evaluate 1 + max_o V(B_a,o,k-1). Minimize over common actions; an empty menu gives infinity.

The actual initial observation partitions the initial set, and the overall worst value is the maximum of the initial cell optima. Current observation alone may be insufficient: separate earlier histories can produce different beliefs even when their current labels match. A repeated state inside one belief needs no multiplicity under this Markov, universal-outcome, action-count objective; different histories with equal complete belief and remaining horizon have identical continuation possibilities.

Necessity and sufficiency follow by induction on k: an admissible policy either stops under the goal law or chooses a common action; an adversary can realize each possible next observation through some consistent concrete trace. A winning policy must provide a winning suffix in each cell. Conversely choosing an action with all winning suffixes and then following the selected cell builds a nonanticipating winning policy. Since all permitted actions are searched, minimizing the worst suffix value gives the stated finite-class optimum. No conclusion about horizons larger than k follows from a losing root.

The helper memoizes (belief, remaining horizon) and emits an executable-in-the-model policy DAG, not a tool runner. Winning entries contain the selected action, next observation map, and rank; each selected edge decreases rank. For a losing entry, an unsafe state, horizon exhaustion, empty common menu, or one losing child for every common action is retained as a finite obstruction. The selected policy alone proves the stated bound, not its minimality; the recurrence and exhaustive search establish optimality. Exceeding the search budget returns UNRESOLVED_RESOURCE_LIMIT without an infeasibility claim.

## Worked distinction: ambiguous effect

Assume an earlier operation either failed without any possibility of a late effect or was applied, but the initial label does not reveal which. Retry is admitted only in the absent state. Assume reconciliation is admissible in both and yields distinct confirmed records; accept is available in the verified-applied record. The two-action policy is reconcile, then retry if quiescent absence is verified or accept if already applied. A one-step horizon is insufficient. If reconciliation yields the same label in both records and their next action menus are disjoint, even this route fails at horizon two. These are synthetic conditional facts, not observed service behavior. The operation complements the Long-Horizon Executor's bounded batch and ambiguous-effect recovery guidance; it neither executes a batch nor modifies that guidance.

For another contrast, two initial observations A/B allow the same advance action, then both successor labels are identical. One successor admits only left and the other only right. A memoryless latest-symbol policy fails, but the retained history supports both branches.

## Local use

Input JSON contains exactly states, initial, safe, goal, horizon. State IDs, observation labels and action IDs are nonempty strings of at most 100 characters. states maps 1..64 IDs to {observation, actions}; actions maps at most 32 IDs per state to a nonempty list of known successor IDs. initial, safe and goal are duplicate-free lists of known IDs (initial nonempty, goal subset safe). horizon is an integer 0..16. Empty safe/goal sets are legal but do not imply vacuous success. Up to 50,000 belief-horizon nodes; failure to search all offered actions is unresolved.

Run `python -B scripts/belief_reach_avoid.py examples/recovery-ambiguous-effect.json`. The test suite includes direct enumeration of concrete traces for 512 seeded small models, replay of every concrete path of winning policies, recursive losing-obstruction checks, memory, ambiguous effect, adverse nondeterministic outcome, stopping and input-limit tests. This does not constitute an independent model prompting experiment, physical validation, novel general control theory, or measured efficiency gain.

The earlier full-observation supervisor preserves its own event-enabling and uncontrollable-event semantics; this action-selected solver must not silently replace that model. Robust Intervention Designer owns richer payoff and persistent-world recourse; FSDP Observability Design owns measurement-eligibility and target identification on unchanged worlds. Use them when their actual contracts match better.
