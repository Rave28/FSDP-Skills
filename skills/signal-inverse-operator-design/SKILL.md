---
name: signal-inverse-operator-design
description: Construct discrete signal-processing and inverse measurement operators
  when sampling, convolution, aliasing, frequency response, nuisance rejection or
  correlated noise changes target recoverability. Use for finite filter synthesis,
  target-specific deconvolution, spectral ambiguity, unbiased linear reconstruction,
  covariance-aware optimality certificates, and record-conditioned target intervals
  under explicitly shared bounded errors. Distinguish noiseless identifiability,
  unbiased variance, bounded error, regularized bias, numerical stability and measured
  instrument performance. Not ordinary audio/image editing, generic metrological calibration,
  abstract observation selection alone, or claims of physical performance from a synthetic
  model.
---

# Signal & Inverse Operator Design v1.1-local (joint hard-target range)
Construct the operator that makes the desired signal recoverable. Specify physical or mathematical source class, sample times, grid/bandwidth, observation map, nuisance terms, target functional, units and noise/error law. Separate the underlying continuous signal, discretized representation, realized sampled data, and estimated target. Do not silently choose periodic/circular convolution, zero extension, phase, stationarity, white noise or complete bandwidth.

## Expose the information loss

- Derive the actual matrix or integral operator from the acquisition and boundary conditions. For finite `y=A x+e`, unrestricted linear state `x` and target `c^T x`, determine whether `A^T w=c` is solvable. Otherwise find `Az=0, c^Tz!=0`; the paired source perturbation demonstrates exact aliasing in that declared domain. Recheck physical bounds before lifting it to constrained states. A target can be identifiable even when the entire waveform is not.
- For sampling and spectral claims, construct the actual sampled basis, including aperture/integration, phase and frequency wrap, and demonstrate collisions or independent columns. A filter cannot recover a component eliminated by sampling without independently justified priors. Distinguish an exact collision from poor conditioning. For continuous bandwidth bounds, prove the sampling/reconstruction assumptions; do not infer them from a finite grid or an FFT peak.
- For convolution, distinguish full, truncated, circular and unknown-kernel cases. Preserve initial/prehistory and boundary samples. Seek a target-specific contrast before inverting a poorly conditioned full operator. If a prior, regularizer or truncated spectrum is used, derive bias or prior dependence and compare to the exact observable subspace.

## Design the response and qualify noise

- Use explicit frequency, moment, phase, delay, support and gain constraints. Include real/imaginary response constraints for a real FIR. A zero at one frequency is not a whole stopband; a polynomial moment cancels the stated degree, not arbitrary smooth drift. Use independently justified continuous-band certificates when required.
- When errors are centered with known SPD covariance `R`, minimize `w^T R w` subject to `A^T w=c`. Use the stationarity certificate `Rw=A lambda` and the exact excess-variance identity for any other feasible weights. Construct the actual decoder and check dependent constraints. This is optimal only among linear unbiased estimators of the specified target under the covariance model. For singular R, stochastic unknown covariance, bounded systematic errors, or a constrained latent class, formulate the different problem; do not add a ridge silently.
- Distinguish gain and phase, estimator variance and confidence coverage, relative uncertainty and absolute bounded errors. Keep shared factor dependencies. Use Metrology & Measurement Design for actual reference, calibration, drift bounds and uncertainty budget; FSDP Observability Design for measurement menus/feasible interventions; Uncertainty Calibration for probabilistic coverage; Scientific Experiment Architect for physical excitation. Use them only for their separate operations.

## Optional exact helper

Read [operator and filter contract](references/operator-contract.md). Run `python -B scripts/signal_design.py examples/fir.json` for small rational models. Modes `linear`, `deconvolution`, `fir` construct the exact minimum-variance linear weights, detect contradictory constraints or return an explicit target-changing null direction. FIR supports polynomial moments and exact complex responses at multiples of pi/2 only. Requires Python and SymPy; no instrument, network or external data access. Use `examples/aliased.json` and `examples/deconvolution.json` for target-specific cases. Distinguish exact arithmetic from model assumptions; no general FFT reconstruction or arbitrary-frequency filter optimum is implemented.

Return the filter/decoder or obstruction, actual acquisition assumptions, exact guarantee and its scope, noise/conditioning limitations, and one feasible discriminating measurement when useful. Preserve useful tradeoffs between bandwidth, latency, bias and noise rather than inventing weights.

## Optional exact record-conditioned hard target

When the actual finite record has a declared additive primitive box, use [joint hard-target ranges](references/hard-target-range.md) and `python -B scripts/hard_target.py examples/hard-target-packet.json`. Preserve the producer's independently pinned packet and exact ordered row identities. Test compatibility with the full record before concluding identification or certifying a threshold. Return exact endpoints with compatible worlds, a target-changing null direction only after feasibility, or explicit inconsistency/search-limit. Keep the existing covariance-aware estimator for stochastic questions; a hard box is not an SPD covariance. This extension requires SymPy and supports at most ten active bounded factors. It does not establish the physical validity of a calibration or the claimed performance of a real sensor.
