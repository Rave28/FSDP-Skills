---
name: algebraic-proof-certificates
description: 'Plain language: prove an inequality, or that a polynomial is always nonnegative, with a checkable exact certificate. Construct and verify exact rational polynomial identities, weighted sum-of-squares and sign-constrained algebraic proof certificates when a mathematical inequality or invariant needs an inspectable executable argument. Use for polynomial nonnegativity under declared real equality/inequality premises, global quadratic certificates and separate domain witnesses. Distinguish valid certificate, nonempty premise set, failed candidate, general theorem proof and actual proof-assistant acceptance. Not routine symbolic simplification, numerical optimization alone, arbitrary theorem proving, proof-assistant installation or a claim of formally checked mathematics without actual checks. Also use for exact Bernstein-subdivision certificates of univariate polynomial bounds on rational intervals.'
---

# Algebraic Proof Certificates v1.1

State the intended real-valued polynomial claim, exact domain and quantifiers, sign/equality assumptions, units, and requested bound. Do not silently add premises or prove a nearby theorem. A valid conditional identity may be vacuous on an empty domain; separately establish nonemptiness where required. Do not confuse point samples or approximate coefficients with an exact argument.

## Construct a certificate

For a target p(x)>=L on g_j(x)>=0 and h_k(x)=0, seek the exact identity p-L=sum_i w_i*s_i(x)^2*product_{j in I_i}g_j(x)+sum_k h_k(x)*q_k(x), with rational w_i>=0 and declared finite products. The sign of the inequality factors and the square are individually justified on the same domain, and equality multiples vanish. Validate the polynomial identity coefficient-by-coefficient in exact arithmetic. A negative weight, unknown factor or nonzero residual is not a proof. A failed certificate does not generally refute a true inequality; find another construction or a feasible negative witness. For a global quadratic, construct a rational weighted sum of affine squares by eliminating positive pivots of the augmented Gram matrix and checking the residual. A zero diagonal with a nonzero off-diagonal or negative Schur pivot rules out global nonnegativity of that quadratic at the declared bound. See [certificate contract](references/certificate-contract.md).

## Verify and preserve the intended theorem

Use `python -B scripts/polynomial_certificate.py examples/quadratic.json` for exact quadratic certificate construction, or `examples/conditional.json` to check a submitted certificate. Read the helper contract for the safe polynomial data grammar; do not evaluate untrusted expression strings or scripts. Verification is exact arithmetic for a restricted identity grammar, not a Lean/Coq/Isabelle kernel or proof of arbitrary mathematical statements. Use the actual available proof assistant only when accessible and appropriate; report actual version, imports, axiom dependencies, command and result if used. Formal Proof Meaning Auditor owns comparison of a supplied formal theorem with intended meaning; Certified Generative Observer owns reusable abstractions/lemmas; Optimization & Duality Certificates owns LP/global optimization certificate construction; Computational Numerical Discovery owns interval/numerical certificates. Use only a distinct needed operation.

Return the strongest proved scoped bound/identity, explicit certificate or counterexample, independent domain witness where material, and limitations. If a broader formal toolchain is unavailable, retain the exact narrow result and the open obligation instead of claiming toolchain acceptance or inventing novelty.

## Bounded interval polynomial certificate construction

For a univariate rational polynomial p and target p>=L on [a,b], convert p-L restricted to each leaf interval into Bernstein basis. Nonnegative Bernstein coefficients certify the bound throughout that interval since the basis is nonnegative and sums to one. Construct a complete subdivision, or produce an exact negative point witness; a finite depth limit may leave a genuinely nonnegative polynomial unresolved, especially at a zero not aligned with the subdivision. Never treat a negative coefficient as a counterexample. Verify a proposed leaf certificate by recomputing exact coefficients and checking every adjacent boundary, no gaps/overlaps and complete coverage. Run `python -B scripts/bernstein_interval.py examples/bernstein-square.json` or the negative/unresolved examples. Read [interval certificate contract](references/bernstein-contract.md). This adds a direct polynomial positivity construction, not a general proof-assistant integration. Keep exact declared polynomial and domain binding; use actual external proof tools only if available and authorized.

## Composes with

Verify the certificate by an independent route (expansion, enumeration, or vertex check) before reporting; compose with `optimization-duality-certificates` when the bound is an allocation optimum.
