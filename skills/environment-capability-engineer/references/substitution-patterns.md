# Constructive substitution patterns

## Functional replacement, not tool imitation

Represent the needed operation as an input domain X, a target property Q of its output, and constraints C on the actor's information, resources, allowed actions and side effects. An alternative route g is useful when its prerequisites are simultaneously feasible and the property P established by g under explicit assumptions implies Q. A missing capability may be unnecessary if Q needs less information than the original operation. Conversely a format-compatible output may lose the very property the next step needs.

For an exact replacement, show equivalence or sufficient entailment for the declared target on the full supported domain. A conditional replacement identifies an additional premise. A bounded approximation supplies a justified error bound; a numerical estimate without such a bound is not a certified approximation. A partial proxy answers a distinct narrower question. Do not mistake a finite check for a universal proof or a prepared file for an executed external action.

### 1. Replace a missing library with a different mathematical operation

Suppose a specialized interval solver is unavailable. A task asks whether a residual r guarantees positive unexplained loss L under nonnegative L and |r-L|<=e. Standard arithmetic gives L in [max(0,r-e), r+e], provided e>=0 and r+e>=0. If r+e<0, the observations and premises are inconsistent, not evidence of zero loss. Under the simple model, r>e guarantees L>0. Example r=8, e=3 gives [5,11]. This is exact for that constraint, not a generic interval-solver replacement, and cannot establish the physical cause of loss. If errors share dependencies, derive the joint bound rather than summing unrelated worst cases as if they were exact.

For rational linear algebra, exact Gaussian elimination using standard-library fractions can replace a missing symbolic package on a finite rational matrix. That does not support arbitrary symbolic parameters, transcendental identities or unbounded problem size. Define supported inputs and check singular/rectangular/empty cases before reusing the helper. For a bounded combinatorial problem, enumeration can establish a witness or impossibility only if all feasible assignments under the original constraints are included. A search timeout or sampled subset cannot certify infeasibility.

#### Executable miniature: exact finite assignment without a solver package

If the required operation is just a complete feasibility check on a small finite assignment domain, construct a standard-library helper rather than imitate a general SMT solver:

```python
from itertools import product


def feasible_assignments(domains, capacity):
    """One unit of demand per task; explicitly finite allowed slots."""
    answers = []
    for assignment in product(*domains):
        if all(assignment.count(slot) <= capacity[slot]
               for slot in set(assignment)):
            answers.append(assignment)
    return answers


capacity = {0: 1, 1: 1, 2: 1}
assert feasible_assignments([(0,), (0, 1), (1, 2)], capacity) == [(0, 1, 2)]
assert feasible_assignments([(0,), (0, 1), (1,)], capacity) == []
print("Two exact finite assignment examples passed.")
```

Every candidate is in the Cartesian product of the explicitly supplied domains; each is admitted exactly when all slot capacities are satisfied. The function is exact for this simple model when all referenced capacities are supplied and domains are finite. It is not a general scheduler or a proof for a timetable with omitted constraints. Exponential growth can make the enumeration impractical. A large case may require a different algorithm, or an unresolved result rather than a false infeasibility certificate. This example is deliberately small and does not depend on absence of any particular installed package.

### 2. Compose primitives into a new capability

A system lacks a native bulk transformation, but exposes authorized per-record reads and local parsing. A local join keyed by stable IDs can compute the required aggregate if pagination is complete, versions refer to the same snapshot, duplicate handling is defined and units agree. Individual records from different revisions may not form an admissible dataset. Verify counts, schema, join cardinality, missing rows and at least one justified expected aggregate. Do not write the aggregate back remotely unless a separate permitted action exists. If completeness is unknown, label the aggregate partial and bound it only if a valid bound on omitted records is known.

### 3. Use a different representation or measurement target

A report requires the maximum cash deficit over a sequence of signed flows. If no optimization library exists and ordering is given, compute the running sums S_k (including S_0=0); the minimum nonnegative opening cash to avoid a negative balance is -min_k S_k. Proof: every prefix balance is B+S_k. For flows (-4,+7,-5), prefixes are 0,-4,3,-2, so B=4 suffices and is necessary. If ordering is unknown or transfers are delayed, the same calculation on one sequence cannot guarantee all admissible schedules; introduce the actual joint timing constraints or retain a conditional result.

An unavailable visual renderer cannot be replaced by extracting document text when the target is visual layout. Extraction can support a text-only review. A generated image cannot substitute for an editable specification or a functioning implementation. Preserve the required format and acceptance criterion.

### 4. Do not counterfeit observations

A missing independent model execution cannot be replaced by prompting one model to adopt two roles and reporting them as two independent runs. Same-session adversarial reasoning can still find a counterexample. Keep it as same-session critique. If a real independent-run comparison was required, mark it unrun.

A missing historical data vintage cannot be substituted by the latest revised data in an as-of forecast. Synthetic scenarios may establish conditional model behavior, but do not create authentic historical evidence. If a source is inaccessible, request a permitted export or work on a genuinely independent branch; do not invent observations.

### 5. Distinguish technical limitation from permission boundary

No callable management read action, denied page access, an unconnected app, or a restricted credential is not authority to try raw HTTP, alternate browser interfaces, hidden endpoints, local cookie extraction or a different agent. Respect the explicit boundary. A user may provide an authorized export; compare it offline. The offline comparison is not observation of current remote state unless the export's source and currency are established. A policy refusal is not a computational problem to optimize around.

### 6. Verify real actions and uncertainty

A response with an accepted job ID is not a terminal success receipt. A timeout on a remote write is neither proof of failure nor authorization to repeat. Reconcile the actual side effect through an authorized status mechanism; reuse an idempotency key only when the receiver's documented and applicable semantics support it. If the state remains unknown, report it and avoid duplicate effects.

### 7. Choose between useful alternatives

Compare only the dimensions that matter for the target: fidelity, information and permission requirements, joint feasibility, reliability, evidence quality, real-world usefulness and remaining gaps. Different approaches may offer complementary capabilities. Do not rank scientific work by financial cost unless the user actually asks an economic question. For a substantial helper, preserve a concise recipe: triggering gap, supported domain, inputs and operation, verification and failure boundary. Do not create a new Skill for every one-off helper.
