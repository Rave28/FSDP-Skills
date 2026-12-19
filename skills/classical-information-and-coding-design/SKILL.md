---
name: classical-information-and-coding-design
description: 'Plain language: design error-correcting codes or work out how much information a noisy communication channel can reliably carry without losing messages. Construct classical information channels, error-correcting and erasure codes, zero-error codebooks, and information-theoretic bounds when noise, rate, redundancy, distinguishability or communication constraints matter. Use for coding and decoding witnesses, channel capacity brackets, confusability, minimum distance, compression limits and side-information-aware transmission. Also use for exact finite target coding with receiver side information and a noisy one-use channel. Distinguish finite-block guarantees from asymptotic capacity, error detection from correction, and a physical message channel from semantic interpretation or authentication. Not ordinary file compression, cryptographic security certification, quantum channels, or routine communication writing.'
---

# Classical Information & Coding Design v1.1-local

Start with the source alphabet/distribution, sender-visible data, channel law or admissible errors, receiver-visible data, target recovery and allowed blocklength, latency, interaction, codebook size and error criterion. Do not infer a stochastic channel from an arbitrary deterministic uncertainty set, or equate average and worst-case error.

## Construct the communication mechanism

- For exact zero-error transmission, build confusability from common possible outputs, then choose a pairwise nonconfusable codebook and a decoder on its output supports. With receiver side information preserve joint feasible source/channel/side-information worlds; target-specific messages may need fewer distinctions than full recovery. A one-shot independent set is not an asymptotic zero-error capacity theorem. Use Adaptive Semantic Compiler for meaning/query transfer rather than merely symbol recovery.
- For bounded symbol errors and erasures, construct a code with appropriate minimum distance, a decoder and a failure/ambiguity policy. For a binary linear code with distance d, every combination of e errors and s erasures is uniquely correctable when 2e+s<d. Verify generator rank, actual distance, and codeword/decoder consistency. A checksum detects some faults but does not authenticate origin or guarantee correction. Avoid a deterministic guarantee outside the declared adversarial or stochastic model.
- For a finite memoryless stochastic channel W, use a feasible input distribution p to bound capacity below by I(p;W). With an output reference distribution Q covering channel support, max_x D(W_x||Q) bounds capacity above. At Q=pW the gap exposes which rows might improve the input allocation. Use convexity/duality or validated bounds if claiming a global optimum. Finite-block performance needs a code and appropriate error analysis; Shannon asymptotic capacity is not a guarantee for a finite packet.
- For source compression distinguish lossless exact recovery, entropy-rate limits, prefix code construction and lossy distortion. Do not count a model's prior knowledge as information transmitted unless the allowed side-information contract includes it. A low-dimensional semantic representation can preserve a target without reconstructing the entire source. For adversarial integrity use Security & Hardening; for quantum resources use Quantum Information & Channel Design.

## Exact small helper

Read [coding and channel contract](references/coding-contract.md). Run `python -B scripts/coding.py examples/capacity.json`. Modes `capacity` (rational outward log bounds for a finite memoryless channel), `zero_error` (exact one-shot maximum codebook), `code` (verify small full-rank binary linear code and decode bounded errors/erasures), and `synthesize` (exhaustive small systematic generator construction, optimal linear-code distance). This is not a large-scale telecom simulator, general source coder, secure protocol implementation or physical hardware test.

Return the code/encoder/decoder or capacity bound, admissible channel and error semantics, exact witness and scope. Keep symbol recovery, semantic success, integrity, timing and actual performance as distinct obligations.

## Optional exact v1.1 operation

Exact finite target coding with receiver side information and a noisy one-use channel. Read [side-information.md](references/side-information.md) when the declared model needs this operation. Run `python -B scripts/side_information.py examples/side-information.json` and the owner's unit tests. Preserve channel capacity, one-shot codebooks, linear code synthesis and bounded decoding. Add exact minimal distinct-symbol encoders for all declared sender/side/target worlds under a fixed offered noisy channel, with conflict and decoder witnesses. Do not substitute this bounded model for the older operations or infer measured real-world or model-performance improvement.
