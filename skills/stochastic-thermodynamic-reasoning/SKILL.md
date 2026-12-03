---
name: stochastic-thermodynamic-reasoning
description: Construct finite stochastic-process and thermodynamic relations when
  probability currents, detailed balance, cycle affinities, path reversal, coarse-graining,
  entropy production or a physical reversal convention changes the result. Use for
  stationary Markov fluxes, exact cycle decomposition, declared forward/reverse path
  laws, hidden circulation and entropy inequalities; extend to thermodynamic models
  only with independently justified state, reservoir and time-reversal semantics.
  Distinguish endpoint statistics, path-law irreversibility, microscopic model entropy,
  physical heat/work, and measured evidence. Not routine probability calculations,
  protocol spectral inverse design alone, generic stability, or ungrounded physical
  dissipation claims.
  Also use for observed path-law irreversibility, sequence-length discriminators and hidden conditional divergence.
---

# Stochastic Thermodynamic Reasoning v1.0

Start with the actual process and the intended physical quantity. Bind state definitions (including odd time-reversal variables), clock, generator or kernel, driving protocol, initial and terminal distributions, path observable, reservoirs, energies, units, conservation and independence assumptions. State what defines the reverse experiment rather than assume reversal means matrix transpose or endpoint exchange.

## Derive path and flux relations

- For a finite stationary Markov model in row convention, check stochasticity (or generator signs/row sums), normalization and stationarity exactly where possible. Let F_ij=pi_i P_ij per step or pi_i q_ij per time off-diagonal. Net current J=F-F^T has zero divergence. Detailed balance is pairwise equality, stronger than stationarity. Decompose the positive net circulation into directed cycles with nonnegative weights, verifying reconstruction. The decomposition need not be unique.
- Under identity state reversal and the admitted stationary path comparison, entropy production is sum_{i<j} (F_ij-F_ji) log(F_ij/F_ji), with zero pairs contributing zero and strictly one-way support producing infinity. Separate the exact support/equality/sign result and symbolic log expression from ordinary numerical evaluation. For an affinity use the product of forward/backward flux ratios on an actual cycle; verify the entropy sum by distributing currents over cycles. A positive stationary current is not a proof of a specified energy source. For heat, work or thermodynamic efficiency require an explicit energy balance and local detailed-balance/reservoir relation, with units and physically appropriate reverse dynamics.
- Coarse-grain by summing joint fluxes over the same partition; compare with the reversed aggregated law using the log-sum inequality. Hidden currents can disappear even with perfect aggregate data. A coarse Markov process needs lumpability or a separate memory model; aggregated pair fluxes alone do not imply one. Use this difference to design a discriminating readout, not to infer a unique microscopic entropy from coarse observations.
- For time-dependent discrete kernels P_t, propagate the actual forward marginals. Compare the full forward path law with a reverse path law starting at the forward final distribution and running declared Q_t in reverse order. Sum adjacent-joint KL terms using forward marginals, or derive the explicit path likelihood. Coarse endpoint KL is a lower bound by marginalization. Same-forward-protocol swapped endpoints are a different comparison and can be infinite when the physically reversed path KL is zero. Do not smooth away exact support failures or apply identity reversal to odd state variables without justification.

## Optional exact helper

Read [finite stochastic thermodynamics contract](references/stochastic-contract.md). Run `python -B scripts/stochastic.py examples/stationary-cycle.json` or `examples/reversed-protocol.json`. `stationary` handles declared finite discrete kernels or continuous-time generators with a supplied positive stationary law, optional partition. `protocol` handles finite ordered discrete kernels with a supplied reverse family. Exact rational probability and current arithmetic, exact zero/positive/infinite classification, log expressions plus ordinary floating-point approximations. No simulation of hardware, reservoir inference, general stochastic differential equation solver, path work calculation or thermodynamic optimization. Standard library only.

Use Physical Inverse Design for realizable fixed-spectrum protocol orientation, Reaction Network Reasoning for flux/tracer identification, Dynamical Stability for stability certificates, Structure-Preserving Scientific Learning for fitting admissible kernels, and Rare Event Engineering for rare-event probabilities. Do not duplicate their distinct operations. Return the declared forward/reverse comparison, conserved balances, actual witness, expression/units, hidden information and model/physical boundary.

## Observed path-law and hidden divergence (v1.1-local)

When a reversible observed pair or endpoint may hide temporal asymmetry, compare full observed words from the same declared forward and pulled-back reverse experiment without assuming coarse Markov dynamics. Read [observed path irreversibility](references/observed-path-irreversibility.md); run `python -B scripts/observed_path.py examples/hidden-cycle-word.json`. Locate the first nonzero prefix comparison, distinguish lost information using conditional path divergence, and retain exact support/equality witnesses. Never subtract two infinities or infer physical heat/work from sequence KL. Scope: bounded finite identity-reversal model, time-even deterministic observation map; search exhaustion is unresolved.
