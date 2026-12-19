---
name: algebraic-structure-and-exactness
description: 'Plain language: solve an abstract algebra problem about groups, rings, modules, categories, exactness, splitting or factorization when structure changes the result. Construct algebraic decompositions, equivariant lifts, splitting or nonsplitting witnesses, universal-property factorizations, and exactness or homology changes when a group action, ring/module structure, field characteristic, quotient, functor, or coefficient change matters. Use for abstract algebra, representation theory, categorical factorization and homological algebra with explicit maps and exactness obligations. Separate vector-space from module splitting, functoriality from exactness, and object dimensions from map-level invariants. Not routine matrix multiplication, general polynomial elimination, topological complex construction alone, arbitrary category formalization without a concrete map, or certification of arbitrary theorems by finite tests.'
---

# Algebraic Structure and Exactness v1.0-local

Bind the objects, base ring/field and characteristic, actions, morphisms, equivalence sought, and exact diagrams. An isomorphism of underlying sets/vector spaces is not automatically equivariant, natural, integral or an isomorphism in the intended category.

## Construct maps before comparing invariants

- For splitting/lifting, write the inclusion/projection and solve the actual section/retraction equations with commutation or naturality conditions. Construct the lift, or exhibit an incompatible constraint. When averaging, verify the relevant group order is invertible in the coefficient ring; failure of averaging is not by itself nonsplitting. Distinguish one object/sequence from a semisimplicity theorem for a whole category.
- For factorization, specify the universal property and its ambient category. Verify existence, uniqueness, commutativity and morphism status; e.g. a linear map descends through a quotient iff it kills the kernel. Do not assert a functor preserves a universal construction without its hypotheses.
- For exactness, compute the actual kernels/images, not just dimensions. Establish d^2=0, identify homology classes with nonboundary witnesses, and track induced maps. Before applying a functor or base change, check flatness/exactness assumptions and explicitly examine what can appear/disappear. A right-exact tensor need not preserve injections. See [split and base-change witnesses](references/structural-witnesses.md).

## Check and return

Produce a commuting map or explicit obstruction and a scope-sensitive comparison before/after changing coefficients. `python -B scripts/exactness_witnesses.py` demonstrates cyclic permutation augmentations and rank-one integer-complex base change. It is exact within those models only. For simplicial construction and induced topology maps use Geometric & Topological Structure; for number-theoretic ideal norms use Arithmetic Structure and Obstructions; for general polynomial identities use Algebraic Proof Certificates. Do not force categorical abstraction onto an elementary solvable question. No general-purpose category or proof-assistant claim.
