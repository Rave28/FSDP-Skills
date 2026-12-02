# Worked cases and failure boundaries

All cases here are synthetic mathematical reconstructions, not recorded observations or demonstrations of a deployed system.

## 1. Camera and sound: unknown association and shared clock

The camera shows two distinct abstract switching motions P and Q at local times 10 and 14 s. The reference microphone detects R at t=18 s. Assume a constant camera correction c in [0,8], and exactly one of the two motions generated the detection with lag 1 to 2 s. Then t_P=10+c, t_Q=14+c. P match imposes 18-(10+c) in [1,2], so c in [6,7]. Q match gives c in [2,3]. Both complete histories are feasible: c=6.5 gives P=16.5, Q=20.5, R=18; c=2.5 gives P=12.5, Q=16.5, R=18. The correct feasible c set is [2,3] union [6,7], not [2,7]. Its gap includes c=4.5, which matches neither delay. The absolute P range is [12,13] union [16,17], and Q is [16,17] union [20,21]. Despite overlapping marginal ranges, Q-P=4 in **every** compatible history. See `examples/camera_audio.json`.

New discriminating observation: a calibration flash independently seen by camera at local 8 s and reference recorder in [10,11] s gives c in [2,3] and eliminates the P option. This identifies Q **conditional on** the exhaustive two-source and lag assumptions; it does not establish that actual causation occurred. A prospective independent offset reading of error radius e perfectly separates the two initial branch sets iff e<1.5 s; at e=1.5 the reading 4.5 can arise with c=3 or c=6. The example's two physical timing hypotheses can be narrowed by a synchronization observation that does not observe the switch response directly. See `examples/camera_audio_calibrated.json`. If another unobserved source might generate R, include an unmatched option and appropriate bounds; do not exclude it from the actual model just because the two-option toy resolves.

## 2. Joint space/time: same identity must work in both

Keep case 1 and additionally assume the camera provides calibrated one-dimensional local coordinates P=2 m, Q=5 m, with known global translation +5 m, and an independent contact sensor identifies the response at global coordinate 10 m. Assuming actual co-location of the response-generating switch, a P match would require 7=10, impossible; Q gives 10=10. Time alone permits both; the admitted joint space/time model permits Q only and consequently c in [2,3]. Removing the co-location relations (while retaining unrelated position data) restores both alternatives. This is a scoped ablation of constraints, not an experiment on real equipment. Use `examples/spacetime_match.json`. For actual 3D cameras the 1D translation assumption is often inadequate; independently prove the geometric registration or retain its uncertainties.

### Strict complementary contribution

Add a third motion W at camera-local 22 s, at the same global coordinate as Q. The camera correction is still [0,8]; W cannot generate the reference response at t=18 with a positive lag. The timing constraints alone admit P and Q. The co-location constraints alone admit Q and W. The two modalities together identify Q. This is not a vote or an averaging of confidence scores: the *same correspondence* must satisfy both. Removing either relation family restores a different ambiguity. With the admitted timing relation, the spatial evidence also resolves the camera correction to [2,3]. See `examples/complementary_modalities.json`. Co-location, one-of-three coverage and clock law are explicit premises, not independently verified physical facts.

## 3. Clock conflict and rival repair

Same device sees A at local 10, B at local 14; reference times are A in [10,11], B in [16,17]. The first anchor needs c in [0,1], the second needs c in [2,3], with no intersection. Allowing separate corrections would create a false compatible history under the constant-offset premise. The negative cycle certificate in `examples/clock_conflict.json` identifies which constraints cannot jointly hold. Rival explanations: mismatched anchor identity, a changed clock offset, unsupported uncertainty interval, a recording edit, or incorrect extraction. Do not select any without evidence. If a device-reset hypothesis is physically plausible, add a separate branch with two clock segments and obtain a synchronization observation between them. The new branch changes the model; it does not erase the original contradiction.

## 4. One-to-one association

Two observed cues u and v must map one-to-one to reference events A=10, B=14. Without the joint rule both could map to A or both to B. Under the actual declared one-to-one premise, u/v have two possible assignments; v-u is exactly -4 or +4, never zero, despite a hull containing zero. Adding u=10 selects the first assignment and identifies v=14. See `examples/one_to_one.json`. Repeated detections of one event may require many-to-one instead. The matching relation must follow the sensing protocol.

## 5. Hidden event from complementary state observations

A same-device latch is reliably closed at t=0 and open at t=5; the only allowed state transitions flip its binary value. An audio record in this interval may contain a candidate click, but its identity is unverified. A physical state argument proves at least one flip and odd parity, not a click at a chosen time or a unique flip. If an independently justified minimum time between flips exceeds 5/2 s, three flips cannot fit in a five-second interval, so exactly one flip follows in that model. Without that bound, one or three flips are compatible. A continuous calibrated transition sensor could discriminate. An unknown recording gap or detection error cannot be treated as evidence that no other event happened. This example shows how the reconstruction can yield a necessary event that no source records directly while preserving rival explanations.

## 6. Domain transfers

- Laboratory experiments: align trigger, instrument integration windows, images and sample identity; separate preparation, observation and report times. A synchronized reference event may solve a latent delay without revealing the underlying mechanism.
- Equipment/robotics: align camera, encoder and controller logs with shared frame/clock calibration; derive timing and co-location alternatives before inferring a fault. If contact or propagation constraints are uncertain, do not claim cause from compatible times.
- Water networks or environmental sensing: preserve intermittent supply regime, storage, pressure/flow integration and common device clocks; a hydraulic forward model is required before inferring a leak or real warning lead. No generic coincidence rule gives field performance.
- Historical/scanned records: bind extracted amounts/dates to the right page, row, unit and effective period; a screenshot or repeated quote does not independently corroborate a document. Use chronology or source lineage specialists for a pure attribution dispute.
- Education/behavior research: align observable action and stimulus timing; do not infer an unobserved mental state solely from a matching timestamp or label. Protect participant privacy.

## 7. What not to force into the helper

Calibrated multi-camera triangulation, moving unknown rotations, continuous affine rate uncertainty, signal deconvolution, nonlinear sensor dynamics, correlated probabilistic noise and jointly dependent multivariate measurement errors require their own models. For exact finite choices plus suitable closed difference bounds, the helper is useful. Otherwise derive the relation directly or use appropriate solvers and qualify approximations. No extra measurement is required when the target already follows. No claim of scientific priority or improved ChatGPT performance is made from these examples.
