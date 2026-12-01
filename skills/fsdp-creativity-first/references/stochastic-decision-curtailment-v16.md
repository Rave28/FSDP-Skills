# XL13 — Decision-invariant curtailment under stochastic readout and drift

**Evidence:** user-supplied `FSDP_Stochastic_Readout_and_Drift_2026-11-11.md`, 16 fixed synthetic conditions. Replayed source scripts; a distinct exact rational forward enumeration reproduced the highlighted result and a changed-drift adverse case. Classical curtailed sampling applies. `LOCAL_STRUCTURAL_VERIFIED` for this finite model; no real instrument, AI-agent, or creativity-uplift evidence.

## Narrow trigger

A finite, externally specified measurement schedule and classifier already produce a meaningful decision; measurements have an observable prefix/suffix structure; the output target is unchanged when stopping early. The scientific bottleneck is reducing *actual physical observations* while preserving the frozen full classifier's outcome, not reducing reasoning effort. State separately the nuisance dynamics and readout noise, action effects on the physical system, costs and posterior assumptions.

## Executable operation

1. Start with a **strong fixed scientific comparator**: choose allocation, order and full-horizon decoder freely (not a known-poor block order); retain raw observations. If studying performance, also compare an unrestricted outcome-adaptive strategy at matched constraints and report both risk and counts.
2. Freeze the full schedule and its complete mapping `D_full(y_1,...,y_H)` from possible words to decisions, including tie handling. A prefix `u` may stop **iff all possible remaining suffixes** yield the same `D_full(u,suffix)`. Otherwise continue the same schedule. Exhaustively check all continuations when finite; otherwise prove an appropriate invariant or refrain.
3. Label two different claims: `DECISION_PRESERVING` is **pointwise** equivalence to the frozen full classifier (independent of probabilities of those words). `MODEL_OPTIMAL` and numeric error are conditional on noise, drift, prior, action set, horizon and cost model. Neither implies the classifier is scientifically correct.
4. Preserve the raw sequence and a negative-transfer check under at least one changed nuisance process. Stopping must not alter the target, change the schedule of later observations, or create unmodeled action-dependent state changes. Re-check if the measurement itself affects the system.

## Constructed certificate and adverse example

At independent bit-flip probability `epsilon=0.01`, polarity-drift probability `q=0.02`, uniform prior, six readings maximum: optimize fixed `RSRSRS`, use the full MAP classifier and stop whenever the complete suffix cannot change its decision. The 64 possible full words match pointwise. `E[N]=8056917077/1953125000 = 4.125141543424`; `P(error)=95634632083/30517578125000 = 0.003133755624...` (0.3133755624%). Its full six-reading comparator has the same modeled risk; expected readings fall 31.2476409%. The exact six-horizon adaptive search achieves the same risk and minimum mean within that finite model.

**Negative transfer:** changing the actual drift to `q=0` while retaining the *nominal q=0.02 classifier* preserves pointwise decisions but changes its risk to `0.000878208804` versus `0.000595822392` for the full schedule's q=0-optimized MAP rule. The excess error is ~`0.000282386412` (about 0.02824 percentage points); in a correctly specified low-drift regime, the stale classifier is not optimal. This changed-input check is local development, not independent physical validation.

The previous XL12 hard shared-error rule is **not** licensed under stochastic faults or drift. Under drift, both query order and decoding change the experiment; improving a decoder alone can fail. A naive paired-parity compression can also lose useful raw information in the stable limit. Preserve the failed controls and do not promote a post-hoc repair to global default.

## Nontriggers and strong boundary

Do **not** apply this to open-ended scientific discovery, ordinary LLM reasoning, code/tool verification, web citations, ambiguous future outputs, stochastic GPT completions or unsafe/destructive measurements. Never instruct an assistant to terminate work merely because it feels confident or because a frozen plan appears complete. For genuine scientific measurements, prove suffix-invariance and examine actual nuisance uncertainty before claiming savings. Do not conflate query count with cost, elapsed time or independent evidence.

## v2.4 bounded-uncertainty refinement (source: 2026-11-11 robust-drift study)

When `q` is unknown inside an explicitly justified interval, report a **worst-case error bound** instead of copying the design-point error. Pointwise decision preservation holds regardless of word probabilities, but the predicted target risk does not. In the illustrated epsilon=.01, q in [0,.1] six-read cap, exact positive Bernstein derivative coefficients and an exact endpoint adaptive optimum prove the frozen policy minimax **for risk** over that interval, with supremum 1.8333066907648%. The same policy takes at most 4.365746176 expected readings; no global minimax reading-count, physical validation, or causal GPT result follows. Consult [mechanism-and-robustness-v17.md](mechanism-and-robustness-v17.md) for proof/transfer boundaries.
