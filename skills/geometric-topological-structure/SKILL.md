---
name: geometric-topological-structure
description: Construct geometry- or topology-sensitive invariants, explicit cycles,
  homology witnesses, and certified transformations when connectivity, holes, orientation,
  metric distortion, quotient structure or invariance under a map changes a mathematical
  or scientific result. Use for finite simplicial complexes, induced homology maps,
  obstruction witnesses, geometric predicates and exact affine simplex transformations.
  Distinguish combinatorial, metric, embedded and physical structure, homological
  evidence and stronger equivalence. Not routine CAD, map drawing, generic graph connectivity
  alone, proof of arbitrary homeomorphism from Betti numbers, or empirical structural
  certification.
---

# Geometric & Topological Structure v1.0

Identify which relation is meant to survive: geometric distance/angle/volume, orientation, adjacency, connectivity, homology, homotopy or embedding. Bind the actual domain and maps; a point cloud, its graph and a filled complex are different objects. State the equivalence class sought before choosing an invariant. A matching invariant is not automatically a complete invariant.

## Construct discriminating structure

- Derive the geometric representation from the original object, including coordinate convention, units, orientation and boundary. Use exact orientation/determinant predicates near degeneracy; do not round a nearly singular transformation into an exact rank claim. Separate affine invariance from Euclidean isometry; derive the pullback metric where appropriate. For intersections, projection, quotient or gluing prove map/identification assumptions instead of relying on a drawing.
- For finite topology, declare the coefficient field, construction of cells/simplices, face closure and boundary operators. Check boundary-of-boundary zero. Distinguish a cycle from a nonbounding class. Construct a cycle and a dual cocycle that annihilates all boundaries but pairs nontrivially with it; a Betti number alone does not locate the relevant obstruction. Separate combinatorial holes from physical inaccessible regions.
- For comparison across scales or transformations, construct the actual chain map, prove it respects boundaries, compute the induced map on homology, and locate disappearing/appearing classes. Two snapshots with the same Betti numbers can lose a particular class and gain another. For inclusions supply the actual filling chain for any killed class or combination. For non-inclusions, require a valid chain map and a separate derivation. For persistent homology preserve a filtration, monotonicity and coefficient field; a single inclusion rank is not a full barcode.
- Use topological obstructions to change the problem representation only if the lifting to the original target is valid. Do not infer dynamical stability, physical flux, knot equivalence, homeomorphism or torsion from mod-2 homology. A filled triangle has trivial first homology while its one-skeleton still admits graph circulation. Choose the appropriate chain complex for the mechanism.

## Optional exact helper

Read [finite topology and affine contract](references/topology-contract.md). Run `python -B scripts/topology.py examples/filled-cycle.json`. Modes `homology` and `inclusion` compute finite abstract simplicial homology over F2 through dimension 3, explicit independent cycles and dual cocycles, inclusion rank and kernel filling chains. `affine` computes exact signed volume and squared edge changes for a rational full-dimensional simplex vertex list (including degeneracies). Use `examples/tetrahedron-surface.json` and `examples/affine.json`. Python and SymPy. No point-cloud complex inference, arbitrary manifold recognition, mesh generation, integral torsion or field validation.

Use Algorithmic Design & Complexity for resource-aware general algorithms, Geospatial & Spatiotemporal Reasoning for actual spatial observation supports, Continuum Field & Variational Mechanics for field physics, Physical Inverse Design for geometry-to-function synthesis, and Certified Generative Observer for an abstraction with a lifting obligation. Return the actual invariant, explicit witness/map, assumptions and what it fails to distinguish.
