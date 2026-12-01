# Signature-preserving reduction

## Contract

Given a resettable deterministic local test, an ordered trace of at most 16 events and a specific failure signature, find a shorter trace without substituting another error. Supply a Python callable `probe(tuple_of_events) -> Observation` from trusted caller code. The helper does not interpret data as code, launch processes or contact services. Use a fresh independent fixture for each probe; do not mutate input events or carry hidden state between probes. For nondeterministic systems first qualify a reproduction/unknown rule; no deterministic minimality follows from a flaky predicate.

Return `Observation('FAIL', exact_signature)` for a witnessed violation, `PASS` for no failure, `INADMISSIBLE` only for a demonstrated precondition violation, and `UNKNOWN` for insufficient evidence. A different failure signature is a resolved nonmatch only if the probe establishes the target did not occur; if it masks the target, return UNKNOWN. Probe exceptions are UNKNOWN, not a matching failure. Do not infer a precondition failure merely from unavailable setup.

`reduce_trace(events, probe, signature, budget=4096)` returns original position indices, trial count and status. The full original must reproduce first. Search shorter lengths in increasing order; first match is shortest among order-preserving subsequences if all shorter candidates are resolved. A budget or unknown shorter case yields `WITNESS_ONLY`, preserving a verified witness but no minimum claim. No claim about reorderings, altered values, newly generated events, actual causality, or global shortest tests. Same-length unknowns do not affect length minimality. For long traces, use a scoped manual or greedy reduction with explicitly weaker guarantees.

## Worked local example

The bundled test fixture declares an atomic range patch: lower <= upper, unknown fields rejected, no mutation on rejection, omitted fields preserved. It starts at [0,10]. The setup sets upper to 5; a rejected patch lower=7 must leave [0,5]; the next patch upper=6 is legitimate. Both versions return the same 422 for the rejected patch. The deliberately faulty fixture mutates first, and later returns 422 instead of 200. The corrected fixture validates a candidate copy before assigning. This is only an in-memory sequential example, not a persistent transaction or concurrency guarantee.

Run `python -B -m unittest discover -s tests -v` from this Skill directory. The test's seven-event sequence includes reads and a valid label update; the exact reducer returns positions 1, 3, 5 (zero-based). All shorter subsequences have been checked under the named deterministic probe. A plain any-failure reducer could retain only a different visible divergence. The tests include nonmonotone failure, unrelated error, unknown earlier candidate, exhausted budget, duplicate positions and nonreproduction.

Use TDD's stateful witness for the unchanged test body and bad/fixed observations, API and Interface Design for the specified error/effect relation, and Incremental Implementation for the actual publication boundary. Never replay real writes merely to minimize a trace.
