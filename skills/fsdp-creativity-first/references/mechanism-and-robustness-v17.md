# Scoped source-derived mechanisms and robustness checks — v1.7, 2026-11-11

**Use only if one of the triggers exists.** These are local mathematics and source checks, not proven creativity or biomedical results. Read source originals if a specific numerical claim is decisive.

## Trigger A — a frozen decision must work under uncertain nuisance/drift

1. Distinguish **pointwise decision equivalence** (same classifier outputs for every full observation word), **actual target risk** (depends on data distribution) and **minimax risk** (worst-case over a specified uncertainty set). They are not interchangeable.
2. First compare to a full-schedule, correctly decoded, unrestricted direct adaptive decision strategy; do not force an extra heuristic. If a finite-horizon risk is a known-degree polynomial in nuisance `q`, seek a real interval certificate, not just grid points. Check derivative sign via Bernstein coefficients, interval arithmetic or another lawful proof and verify one extra unused point.
3. Illustrative source: fixed bit error epsilon=.01, unknown stationary q in [0,.1], uniform c/p, R and S measurement menu, six-reading cap. The existing `RSRSRS` classifier with suffix-invariance early stopping attains exact worst-case risk `4475846413/244140625000` = 1.83330669%, and mean <= `8526848/1953125` = 4.365746176. Positive Bernstein derivative coefficients show increasing risk and mean; endpoint exact dynamic programming meets risk, which proves minimax risk **only in this finite model and interval**. It does not prove minimax mean or general physical efficacy.
4. A diagnostic grid at true q=0,.005,.02,.05,.1,.2,.5 shows frozen classifier remains pointwise decision-equivalent to its pruned rule but target error varies; e.g., q=.1 gives 1.8333%, not the design 0.3134%. At q=0 a correctly calibrated decoder on the same full schedule beats the frozen one. Intervals must have empirical justification in real applications.
5. Reject transfer when epsilon/prior uncertainties, nonstationary q, unequal measurement timing or backaction alter the model. This operation does **not** apply to stopping GPT reasoning, tools or code tests on subjective confidence.

## Trigger B — two mechanisms fit a biological or physical signal

1. Identify the *exact desired target*: `t90` is not generally inferable from `t50` via a single exponential. In Balleza/Kim/Cluzel (2018 issue), published mGFPmut2 37C t50=5.6±.4 min, t90=28.8±4.5 min. A single-exponential conversion gives t90 ≈18.60 min, inconsistent with the reported tail on the given marginal intervals. The illustrative 22-minute decision threshold was chosen **after** seeing this, so do not claim preregistered confirmation.
2. Challenge **initial-state composition**. A one-step mixture `c exp(-a t)+(1-c)exp(-b t)` is exactly mimicked over every `t` by homogeneous serial rates `a<b` with fraction `w=c(b-a)/b` initially in stage 1 and `1-w` already in stage 2. Extra points on the same aggregate curve cannot distinguish them; a measured initial-state constraint or state-sensitive observable may.
3. To break an exchange ambiguity in decay/process vs sensor response, test whether a *lawful selective perturbation* changes only the process rate `k -> alpha*k` while leaving sensor rate `r` fixed. Exact Prony-style recurrence can label both rates from two five-point traces under ideal mode visibility, gains and offsets. This is **structural identification** only; the physical selectivity is unproven.
4. Noisy transfer failed: 75 constructed two-run scenarios at SD=0,.0001,.001,.01 gave algebra successes 3/3,15/24,0/24,0/24 versus direct joint fit 3/3,24/24,14/24,1/24 using the same observations and predeclared 20% target. The strong direct solver may use the algebraic result as a start. Do not call exact five-point recovery a reliable noisy measurement recommendation.
5. Separate **structural identifiability**, **statistical recoverability** and **intervention feasibility**. Keep historical failures and refrain from inventing feasible biology based on a generic sensor ODE.

## Nontriggers

Do not run this source-specific checklist on every original scientific question, generic mathematics, task summarization, unrelated physical processes, source-format inspection, or model Skill-efficacy testing. New experiments should seek fresh domain families after a genuine boundary is reached, rather than reopening this solved finite model.
