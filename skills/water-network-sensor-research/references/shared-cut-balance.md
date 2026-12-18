# Shared-cut balance and attainable loss bounds

Use for two abstract sectors on the same synchronized window, after accounting for storage and other modeled transfers. Let rA,rB be observed residual volumes after covered legitimate demand. The model is

    rA = LA + mA + eA + c
    rB = LB + mB + eB - c

with nonnegative losses LA,LB; missed legitimate demand 0 <= mi <= Mi; independent bounded residual errors |ei| <= Ei; and one opposing cut-meter error |c| <= C. Independence here means an unrestricted Cartesian admissible error set conditional on the common c, not a probabilistic independence assumption. All units coincide. Additional physical couplings, pressure effects, correlated errors, or unknown storage require the actual model, not this formula.

For given c, the loss intervals are [max(0,rA-c-MA-EA), rA-c+EA] and [max(0,rB+c-MB-EB), rB+c+EB]. Feasible c belongs to [max(-C,-rB-EB), min(C,rA+EA)]. An empty interval is inconsistency. Otherwise the minimum total loss is the minimum of the sum of the two lower endpoints over feasible c. The sum is continuous piecewise affine, so it suffices to test the interval endpoints and the two lower-endpoint kinks. The sum of upper endpoints is constant, so the maximum total is rA+rB+EA+EB. Both extrema are attained; for each selected sector loss, the remaining residual lies in [-Ei,Mi+Ei], and selecting missed use max(0,residual-Ei) constructs a valid error. The feasible set is convex, hence the full projected total interval is attained. The individual sector extrema occur at the corresponding cut interval endpoints.

## Independent synthetic example

In arbitrary volume units set rA=rB=4, MA=MB=1, EA=EB=0, C=3. Each sector's marginal loss interval is [0,7]; adding them independently gives only an outer bound [0,14]. The shared equation cancels c, and the exact total interval is [6,8], with attainable witnesses. This identifies positive total loss under the stated model but cannot identify a unique location. Missing-demand bounds and the cut-error relation require actual physical evidence before the conclusion applies to a network.

Run from the Skill directory:

    python -B scripts/joint_balance.py 4 4 1 1 0 0 3
    python -B -m unittest discover -s tests

This is a target-first projection and common-dependency preservation operation. No need to recover individual nuisance states when the user's target is total loss. It is not a new independent measurement, a general hydraulic solver, or an empirical performance result. Do not treat derived totals as independent readings; they carry the same errors and omissions. If missing consumption is unbounded, a positive residual need not distinguish leakage from legitimate use. If actual calibration/coverage premises are not established, report a conditional result and plan the discriminating observation. For field decisions, use applicable domain safety and authority; the script only solves the stated finite-parameter continuous model.
