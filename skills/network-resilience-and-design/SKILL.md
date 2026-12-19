---
name: network-resilience-and-design
description: 'Plain language: design a network that keeps enough capacity and alternative routes working when links or nodes fail. Construct and certify capacitated network designs when connectivity, capacity bottlenecks, failure scenarios and shared pre-failure augmentations change service. Use for directed single-commodity maximum flows, exact cut witnesses, finite robust capacity augmentation, alternative routes and declared outage scenario service guarantees. Distinguish static rerouting, common investment feasibility, multicommodity or transient capacity, probabilistic reliability and actual infrastructure. Not routine route finding, bipartite marginal transport alone, generic graph description, network attack planning, or physical safety certification. Also use for static robust flow and capacity investment with a declared partial outage observation partition. Ownership: flow, capacity and service guarantees in networks; use spectral_graph_and_operator_design for eigenvalue and operator-based design.'
---

# Network Resilience & Design v1.0

Start from a useful service function and the admitted network, not a graph drawing or a connectivity score.

## Model the shared design and the flow

Specify nodes, directions, units and admissible edge capacities, source/sink or supply/demand, shared capacities, simultaneously competing commodities, failure scenarios, allowed topology or capacity changes, and what may be observed and rerouted after failure. A connected path can have inadequate capacity. Do not infer traffic latency, hydraulic pressure, stochastic independence or recovery time from static max-flow. For several commodities sharing edges, independently feasible flows need not be jointly feasible; construct a joint capacity model or scoped cut obstruction instead of adding independent maxima. For unsafe requests do not enable operational failure; keep examples benign and synthetic.

- In a directed single-commodity flow model, construct a feasible edge flow with all conservation and capacity equations and a cut containing source but not sink. Any feasible flow value is at most the total capacity of edges leaving the cut. Equality is a global maximum-flow certificate; keep parallel/antiparallel edges distinct and use correct residual reverse arcs.
- For a finite explicit set of allowable common upgrades and outage scenarios, choose one augmentation subset before the scenario is realized. Recompute capacities and maximum flow after each declared loss. Take the minimum service across scenarios. A separate best design in each scenario is not a common design. If rerouting cannot depend on observed outages, this calculation is only an optimistic recourse bound; solve the common flow/policy problem instead.
- For a target, find the least number of offered upgrade bundles that satisfies every scenario under the supplied limit; also return the maximum worst-case service within that limit. Counts are model constraints, not an invented financial objective. Preserve a cut certificate for the binding scenario and each returned flow. A full search gives menu-scoped optimality; a limit means unresolved. Do not infer a reliability probability from a finite outage list or completeness beyond that list.

## Optional exact helper

Run `python -B scripts/network.py examples/two-paths.json`, `examples/insufficient-budget.json`, or `examples/shared-bottleneck.json`. Read [flow and design contract](references/contract.md). The standard-library helper uses exact rational capacities, Edmonds-Karp residual augmentation, primal/dual flow checks and bounded enumeration. It solves a declared static directed single-commodity model, not nonlinear hydraulics, simultaneous multicommodity routing, electrical power flow, operational attack analysis or actual deployment.

Return the modeled service, common design witness, scenario-specific flows and cuts, worst binding scenario, proof scope, remaining physical and operational gaps. Optimal Transport & Matching owns fixed marginal couplings; Geometric & Topological Structure owns invariants and homology; Rare Event & Reliability owns stochastic failure laws; Collective Constraint Feasibility owns general joint shared-resource assignment; use those only when distinct.

## Optional partial outage observation (v1.1 candidate)

If the operator observes only a label shared by several outage scenarios, require the same entire edge-flow vector in those scenarios, not just the same scalar flow value. For one static directed commodity and hard capacity constraints, intersect their edge capacity vectors componentwise, and solve one max flow per label under the same chosen upgrade set. Read [outage-observation contract](references/outage-observation-contract.md) and run `python -B scripts/observation_network.py examples/outage-observation.json`. Contrast exact full-information and label-observed design optima over the same menu, return class cuts and common flow witnesses. Treat a larger information benefit as conditional on the actual observation map and response authority; no reliability probability or real infrastructure attack analysis.
