# Joint reading discrimination over complete histories

## Scope and exact construction

Use the original reconstruction JSON unchanged. Select a target choice group and a nonempty list of distinct existing query IDs:

    python -B scripts/joint_discrimination.py references/examples/joint_readings.json --group match --queries t x

Each selected query is the prospective difference `to - from` with its declared independent closed additive error radius `observation_error` (default zero). Within each coordinate dimension, all selected queries must share the same `from` variable; the anchor need not be that dimension's normalization origin. Different dimensions can have different anchors. The helper rejects other anchor configurations, unmodeled input fields and invalid query/group IDs. No new observation is admitted; the inputs specify hypothetical future readings. A cross-modal instrument might not supply these readings, or may have common errors or different measurement supports. Bind actual acquisition and calibration separately.

For two feasible complete choice assignments A and B with different target options, duplicate their difference-constraint graphs without sharing latent quantities across rival worlds. Within each world retain every common constraint and every selected option, including nuisance choices. Align the two copies of the query anchor in each selected dimension by equality; this is without loss of generality because within-world constraints depend only on differences, so the arbitrary coordinate translation can be chosen independently in each world. Then add edges expressing

    |x_A - x_B| <= 2 e_q

for each selected query's `to` coordinate x. In the aligned coordinates this is equivalent to the two possible true differences lying within 2e_q. The two closed error intervals for the reading have a common value exactly in that case. Independence of the declared errors allows the common reading vector to be chosen componentwise (midpoints suffice). Hence the paired graph is feasible exactly when a common reading vector exists. A negative-weight cycle certifies no common vector for that pair; graph feasibility gives two complete origin-normalized worlds and a common vector. The selected anchor alignment does not impose physical equality of two different unknown worlds or fix a real clock.

Exhaust every pair of feasible branches belonging to different target options, not merely one representative per option. All pairs disjoint is necessary and sufficient for perfect discrimination of that target group under the declared guaranteed-reading and error model. One overlapping pair suffices to refute perfect discrimination. Do not interpret this as a probability of success or as global hypothesis completeness. A candidate with an unmatched or missing-detection branch must include that branch if it remains physically possible.

## Worked contrasts

**Lag contrast.** In world A, y-x=0; in B, y-x=2; x,y in [0,4]. Every scalar reading overlaps between worlds, yet with e_x=e_y=3/8 the combined measurement vector separates. A joint overlap would require 2 <= 2(e_x+e_y)=3/2, impossible. At e_x=e_y=1/2 the sets touch and a common reading exists. Two true worlds (1,1) and (0,2) yield the same reading (1/2,3/2) at the boundary.

**Complementary time and position.** In `examples/joint_readings.json`, two target options allow (t,x) = {(0,0),(2,2)} or {(0,2),(2,0)} (seconds and meters, respectively). Each scalar marginal is the same disconnected set {0,2}, even at zero error. With both error radii 1/2, all four cross-option pairs are disjoint; at radius 1 the intervals touch and there are overlap witnesses. This is finite association uncertainty coupling distinct coordinates, not an assumption that seconds and meters can be combined numerically. No actual recording or calibrated instrument is claimed.

## Results and limits

- `DISJOINT`: every feasible cross-option branch pair has a negative cycle; `OVERLAP`: at least one has two compatible world assignments and `common_readings`. The per-pair results retain which complete choices were compared.
- `ALREADY_RESOLVED`: a single feasible option exists; `INCONSISTENT_MODEL`: no compatible base history exists. Neither is a vacuous measurement certificate.
- `UNKNOWN_LIMIT`: the base branch/work cap or the pair/work cap was exceeded; no exhaustive joint result. `--max-branches` retains the original cap. `--max-pairs` defaults to 1024 and is bounded by 4096; a conservative paired-graph work estimate also limits enumeration. These are not timing guarantees.
- Negative cycles label original constraints with A/B world prefixes and anchor/reading bridge edges explicitly; verify closed cycle and negative exact weight. Check overlap witnesses against each world's complete constraints and every selected error radius.

This extends the scalar helper's declared limit on joint multivariate query images only for common-anchor queries and independent hard errors. It does not solve arbitrary multi-anchor difference-of-differences, shared correlated reading errors, continuous nonlinear registration, or statistical inference. A missing observation is not a guaranteed prospective reading. If using astronomical or optical results, first bind exposure-integrated predictions, actual aperture-admitted ray support, the response/measurement map, time/geometry and error contract to the same candidate worlds. Geometric support alone is not detected signal or flux, and a retrieved locator is not inspected evidence.
