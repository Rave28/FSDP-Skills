---
name: arithmetic-structure-and-obstructions
description: 'Plain language: solve a number theory problem using congruences, divisibility, prime powers or counting bounds to prove a result impossible or exact. Construct exact arithmetic obstructions, counting identities with explicit error bounds, and number-theoretic witnesses when integrality, congruences, divisibility, prime powers, algebraic integer norms, or ideal versus element factorization changes the conclusion. Use for analytic or algebraic number theory where a residue restriction, Mobius inversion, local-to-global gap, arithmetic invariant, or ideal lattice is the decisive mechanism. Distinguish finite verification, asymptotic estimates, necessary local conditions, sufficient global arguments, and ring-specific factorization. Not routine arithmetic, generic polynomial elimination over the reals, cryptographic attack design, or claiming a new theorem from bounded enumeration.'
---

# Arithmetic Structure and Obstructions v1.0-local

Fix the actual integer/rational/algebraic domain, quantified range, ring and units, relevant primes, and whether the goal is exclusion, existence, exact enumeration, or asymptotics. Do not replace arithmetic feasibility by real feasibility or forget integrality during a transformation.

## Build the decisive arithmetic relation

- For exclusion, derive a necessary residue, valuation, norm, descent or independent-basis condition. Find a residue or invariant that truly separates admissible worlds; verify all residue classes when the domain is finite. Local compatibility is not a global witness. If local tests pass, either construct a global solution or retain the gap. For a radical relation, first group exact squarefree parts and justify linear independence over the stated coefficient field; do not infer independence over arbitrary algebraic coefficients.
- For counting, start from an exact indicator or convolution (e.g. the squarefree Mobius identity). Preserve the interval endpoints and residue restrictions when interchanging finite sums. For truncation give a signed exact partial sum plus a proved absolute remainder; for asymptotics separate the main term, tail and rounding errors, with explicit dependence on moduli. Do not assume coprime residue formulas for nonunit classes. See [arithmetic witnesses](references/arithmetic-witnesses.md).
- For algebraic integers, specify the ring/order, embedding or basis, norm, units and whether primality, irreducibility, or ideal factorization is intended. Use the norm as a necessary condition, not a general converse. Construct ideal products and compare exact lattices in a fixed integral basis. Check the generators and quotient when claiming a prime ideal. Do not infer unique factorization of elements from unique factorization of ideals or class-number claims from one example.

## Return a checkable result

Produce an explicit arithmetic certificate or witness, a proof of its scope, and a boundary/counterexample to unjustified generalization. For the narrow local helper, run `python -B scripts/arithmetic_witnesses.py`; the reference gives the supported coprime progression count and the Z[sqrt(-5)] ideal product contract. Use direct reasoning for simple divisibility, Algebraic Elimination for polynomial relations over its admitted domain, and Algebraic Structure and Exactness for abstract functor/splitting questions. The helper does not prove unbounded Diophantine nonexistence, general analytic estimates, or compute arbitrary number fields.
