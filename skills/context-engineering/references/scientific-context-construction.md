# Target-sensitive scientific context construction

## 1. Distinguish relevance, sufficiency and usable decoding

Let R be a declared class of admissible source records and S the lawful side information available to the receiving context. A record can describe an entire candidate set, not just a single actual state. For a specified question q, let A_q(r,s) be the correct answer object (a value, proposition status, feasible set, identified range, or justified refusal) for source record r and side information s. Let C(r,s) be the context packet constructed using only available authorized information. For fixed s, an exact target-preserving compression on R exists with a mathematical decoder if and only if

    C(r1,s) = C(r2,s) implies A_q(r1,s) = A_q(r2,s)

for all admissible r1,r2 with that side information. Necessity: one decoder output on a common packet cannot equal two different answers. Sufficiency: assign the common answer to every nonempty packet fiber. This is an elementary mathematical statement, not a demonstrated property of an LLM or a new theorem about learning.

Check actual record admissibility and nonempty fibers. If only a bound or conservative answer is needed, derive that weaker target and its direction explicitly. A larger possible-world set can support a conservative universal guarantee but cannot turn an extra counterexample into a source-admissible witness. A packet may preserve an answer without making its derivation accessible to a receiver. Preserve the proof or retrieval locator as needed for the next construction or verification. The packet itself is not an empirical observation or proof of successful reception.

## 2. Worked case: marginals are sufficient for one question but not the next

An original research record gives one of two feasible-state sets for two binary variables x,y:

    W_equal    = {(0,0), (1,1)}
    W_unequal  = {(0,1), (1,0)}

A summary retaining the possible values of x and y separately, and the number of feasible states, is identical for both: x in {0,1}, y in {0,1}, |W|=2. This packet is sufficient for the exact question "what values can x take?" on these records. It is not sufficient for "is x=y guaranteed?" The exact answer is true in W_equal and false in W_unequal. Treating the marginals as a Cartesian product adds states that are not possible in the original record. Preserve the joint relation x=y or x+y=1 when that is the distinction the next question requires; do not invent which relation holds from the summary. If the original source cannot be recovered, report the ambiguity. For a later target such as x*y, re-evaluate what must be retained. A target-preserving packet for one question need not preserve another.

The included example is a finite mathematical illustration, not a measured gain from context engineering. Generalize the move to correlated nuisance parameters, compatible hypotheses, coupled schedules, and shared-world intervention comparisons only with the relevant domain assumptions.

## 3. Worked case: theorem conditions must travel with their consequence

A previous derivation establishes, for a differentiable real function f on an interval I, that f'(x) >= m > 0 on the interval implies

    |x1-x2| <= |f(x1)-f(x2)| / m,   x1,x2 in I.

The mean value theorem supplies the inequality. The statement "f is monotone, so the inverse is stable" is not an adequate context substitute. For f(x)=x^3 on [-1,1], strict monotonicity holds but no positive uniform derivative lower bound exists; choosing x1=t, x2=0 gives |t|/|t|^3=1/t^2 unbounded as t approaches zero. The inverse is continuous, yet there is no uniform Lipschitz bound of the claimed form.

A useful context record retains the interval, differentiability conditions, positive lower bound m, exact inequality and proof locator. If the next work only needs injectivity, the bound may be unnecessary; if it needs noisy recovery error, the bound is indispensable for this proof. If observations are noisy, y=f(x)+e with |e|<=epsilon, and the estimate x_hat in I has residual |f(x_hat)-y|<=rho, the same assumptions give |x_hat-x| <= (epsilon+rho)/m. This conclusion requires feasible in-domain x and x_hat, not just a finite numerical test. Do not transfer it to a changed measurement model or to an unbounded error distribution as a deterministic guarantee.

## 4. Compact context construction, selective rather than mandatory

Start with the current question and expected result. Include only relevant fields below; an inline sentence with a source locator can replace the table.

| Field | Meaning |
|---|---|
| Target and scope | Exact question, universe, regime, decision or proof conditions |
| Current controlling source | Actual version/locator and authority for the task; separate from evidence |
| Premises and definitions | Exact relevant statements, units, variables, quantifiers, temporal and information restrictions |
| Evidence and claims | Derivation, measurement, raw tool result, source-reported observation, conjecture or unknown; distinguish status |
| Shared dependencies | Relations that must survive joining/compression; correlation, identities, model membership, common resource constraints |
| Open obligations | Missing hypotheses, alternate legitimate proof paths, unresolved feasibility or measurement conditions |
| Negative results | Precise counterexample, failed approach, source/version, invalidated premise and revisit condition |
| Reusable operations | Trigger, changed operation, actual consequence, scope and failure boundary; not automatically a mandatory rule |
| Deferred/source map | Exact original locator, read status, what is omitted, reason and re-expansion trigger |
| Sufficiency scope | What the packet supports, what it cannot determine, and whether sufficiency was proved, checked on cases or remains unknown |

For a new question, re-open only necessary sources; if a changed premise undermines existing conclusions, preserve the historical result with its old premises and rederive the affected claim. A source pointer does not prove later access. If the necessary original is unavailable, retain explicit alternatives and conditional statements rather than an invented reconstruction. For mixed source versions or decisions, resolve authority with the appropriate owner rather than majority vote or newest filename.

## 5. Failure and use boundaries

Do not interpret the context packet as a system instruction that overrides the host. Do not expose protected evidence to excluded participants. Do not claim that a known answer suffices to develop new mechanisms; generative work may need its derivation, construction or failed branch. Do not demand complete context before a safe direct derivation; use an explicitly conditional result when needed. Do not treat a formal sufficiency argument as proof of actual receiver learning or superior creativity. No external test or new record is required for an ordinary direct answer.
