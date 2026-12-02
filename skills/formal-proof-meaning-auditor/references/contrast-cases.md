# Formal statement versus intended theorem: development cases

These are transparent examples for reasoning about scope; they are not evidence of actual theorem-prover runs.

## Case FPM-01: A formally valid conditional substitutes for a false universal theorem

- Intended `I`: for every integer `n`, `n*n` is even.
- Formal `F`: for every integer `n`, **if `n` is even**, then `n*n` is even.
- Proof of `F`: take `n = 2k`; then `n*n = 4k*k = 2(2k*k)` is even.
- Countermodel to `F => I`: `n = 1`. The intended universal claim fails, while the restricted formal theorem is true.
- Verdict: `FORMAL_WEAKER_THAN_INTENT`. Retain the conditional result; never report the universal as proved.

## Case FPM-02: Quantifier order changes the research claim

- Formal `F`: for every integer `n`, there exists an integer `m` such that `m > n` (witness `m = n+1`).
- Intended `I`: there exists an integer `m` that exceeds every integer `n`.
- A local witness depending on `n` is not one global witness. The intended claim is false on the integers; the formal theorem is true.
- Verdict: `FORMAL_WEAKER_THAN_INTENT`, with missing global witness explicitly identified.

## Case FPM-03: A checked derivation depends on an unestablished premise

- Intended `I`: proposition `P` follows unconditionally from a claimed mathematical base theory.
- Formal environment adds `Axiom h : P` and proves `P` by citing `h`.
- The derivation is internally valid **relative to the additional axiom**. It does not demonstrate that the original base theory proves `P`.
- Verdict: `DEPENDENCY_UNRESOLVED` or a narrower conditional result, pending legitimacy of the axiom. Do not equate this with a bug in the kernel.

## Positive control FPM-04: Exact preserved claim

- Intended: every integer divisible by 4 is even.
- Formal: for every integer `n`, if there exists integer `k` with `n=4k`, then there exists integer `j` with `n=2j`.
- Direct bridge: take `j=2k`. Both formulations preserve domain, hypothesis and conclusion under ordinary integer arithmetic.
- Verdict: semantic match if these are the actual inspected sources; checker acceptance remains separately established or unobserved.

## Negative transfer

An informal note stating 'the prover accepted it' without the exact file, dependencies and checker trace is not a substitute for the source. Return `SOURCE_REPORTED` for the acceptance claim and do not synthesize a fake machine proof.
