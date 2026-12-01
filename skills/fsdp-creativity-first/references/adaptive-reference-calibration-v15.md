# Adaptive calibration with a shared hard error budget — scoped operator XL12

**Source and evidence:** `FSDP_Agent_Pilot_and_Adaptive_Calibration_2026-11-11.md`, submitted 2026-11-11. The supplied Python minimax code and a separately implemented local history-reconstruction DP both found the same 5-vs-6 result; the analytic lower bound is in the original report. Classical error-correction/search-game prior art applies. This is not a new theorem or AI creativity result.

## Trigger

A scientific measurement is confounded by a fixed shared nuisance (e.g., unknown polarity); an independently acquired, stable reference is available; each observation may be repeated; the target is well defined; and a **hard global upper bound** on total faults across both channels is justified. The goal is worst-case target-identification measurements, not generic reading cost optimization.

## Executable example

Binary hidden target c and nuisance p. Reference R=p, sample S=c XOR p. At most one arbitrary flipped bit over the *entire* procedure; c,p fixed. Read R twice and S twice. If both pairs agree, infer c=R XOR S after 4 observations. If only one pair disagrees, take a fifth observation of that channel, then infer using that reading and the agreeing pair. If both pairs disagree, return OUT_OF_MODEL. The worst case uses 5 readings. No deterministic adaptive policy using only R,S guarantees c in 4 readings. The best fixed schedule takes 3 R and 3 S (6 total) with majority decoding.

## Counterexamples, nontriggers, and transfer boundary

- A separate one-flip allowance for **each** channel gives worst-case adaptive optimum 6; the fifth-reading guarantee disappears.
- Without a reference R, (c,p) and (1-c,1-p) are indistinguishable from S forever.
- Unknown drift in p, inconsistent sample state, independent unbounded/stochastic errors, destructive sampling, and unverified fault budgets violate this narrow construction.
- A reference must supply independently acquired, genuinely different information. Duplicating an existing channel does not solve confounding.
- Never reinterpret an LLM error, a model answer, a web citation, a tool failure, or a code bug as one flipped bit under a shared hard budget. No automatic instruction to shorten AI verification is warranted.

## Reusable reasoning transformation

Start with a target-invariance audit: do allowed nuisance transformations make distinct targets observationally identical? If so, identify an available reference that breaks ambiguity. Then compare a fixed plan with an adaptive plan **only after** specifying shared vs per-channel fault budgets. Prove the target-level distinguishability and an adverse case; do not assume adaptive always wins. Outcome is a scientific measurement-design lesson with local exact evidence, not a user-controllable GPT-uplift claim.

## Forward-only boundary clarified by XL13

Later stochastic readout/drift evidence disproved automatic transfer of the five-reading plan without a hard global bound. For a stochastic calibration or decision-preserving full classifier, consult `stochastic-decision-curtailment-v16.md`. The five-versus-six minimax certificate remains correct only under its original hard-error assumptions.
