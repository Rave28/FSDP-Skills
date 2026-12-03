# Exact delayed-feedback mixture on coherent finite laws

Use for a fixed joint-outcome alphabet and a fixed expert menu whose laws were actually issued at each origin. All atoms must describe admissible coherent scenarios under the same declared target definition. A convex mixture preserves their support and any common linear probability constraints; it does not establish calibration, causal structure, or real-vintage provenance.

## Construction and conditional certificate

At each increasing origin, process only labels whose **declared delivery time is at or before that origin**, with deliveries at a tied tick preceding issuance. Use the fixed evaluation vintage for every label. Assign the forecast to the first free lane, or open a new lane if every lane has an unscored forecast. Each lane starts with expert weights 1 and can issue again only after its preceding label is delivered. Mix the expert probability vectors using normalized lane weights. For a delivered label z, compute each expert's half-Brier loss `l_i = (1/2) sum_j (p_ij - 1[j=z])^2`, which is in [0,1]. Update the issuing lane once by `w_i <- w_i(1-eta*l_i)`, with 0<eta<1. Score the stored mixture, not a retrospectively recomputed forecast. Changing an unreceived label cannot change past issuance. If a label is missing, its lane remains busy; do not silently train or evaluate on a different vintage.

Let K be the expert count, L the number of lanes actually opened, and assume all issued labels have been delivered at the scoring cutoff. For each lane, the weight sum obeys `W_next = W(1-eta*weighted_loss)`. Convexity gives mixture half-Brier loss <= weighted loss. From `log(1-x)<=-x` and `log(1-x)>=-x-x^2/(2(1-eta))` for 0<=x<=eta (the series remainder bound), compare the weight sum with the final weight of any fixed expert i. Summing over the lanes proves

    total_mixture_loss - total_expert_i_loss
      <= L log(K)/eta + eta/(2(1-eta)) sum_t l_i(t)^2.

This is a pathwise finite-sequence upper bound against a fixed supplied expert, not a probabilistic confidence bound, a guarantee of improvement over that expert, or an optimized delay algorithm. The helper reports the exact coefficient of log(K), the exact quadratic term, and a rational (possibly loose) upper using log(K)<=K-1. It issues no full-horizon certificate if any labels are still missing at the cutoff. Scores on the matured subset are reported with the common denominator, not a comparison of unmatched origins. No claim of stationarity or independence is needed. Changing the label timing or target support requires a new replay.

## Input and example

`python -B scripts/delayed_mix.py examples/delayed-labels.json` uses standard library only. Fields: `outcomes` (distinct labels, 1..32), `eta` (exact rational), `evaluation_vintage` (one ID), `cutoff` (integer delivery tick), `origins` (1..128 increasing origin rows). Each row has `origin`, `target_at` (>origin), `forecasts` (same 1..16 named normalized rational laws on the declared alphabet), `label` (null or `{available_at,outcome,vintage}`, with availability >= target). Ticks are integer, same clock; this helper is for future targets, not nowcasts. If data later revise, use a separately pinned evaluation-vintage replay; actual release/delivery evidence is external. Missing/extra keys, duplicate JSON keys, invalid probabilities, floats/booleans, mismatched labels and nonmonotone origins are rejected.

The example has two experts and four origins, with origin 1's label delivered before origin 0's label. Two lanes suffice. Origin 2 uses weights (1/3,2/3) and origin 4 uses (2/3,1/3); neither sees the still-unreceived label for its lane. A future-label perturbation leaves all prior issuance unchanged. A missing label forces the affected lane to remain occupied. For large input/complex probability models choose a suitable other method. This is a declared-record computational aid, not historical or live forecasting evidence.
