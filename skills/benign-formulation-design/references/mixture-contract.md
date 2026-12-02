# Exact bounded nonreactive mixture designs

## Data and scope
The standard-library helper accepts `mode=design`, `scope=benign_nonreactive_model`, 2--5 distinct component names, an integer denominator 1--32 with at most 50,000 lattice points, optional fraction_bounds as rational intervals, and 1--6 named properties. Each property has `pure` intervals in component order, `pair` intervals in lexicographic index-pair order `(0,1),(0,2),...`, a `goal` (`max` means a lower threshold; `min` means an upper threshold), and `threshold`. Exact numbers are integers or strings such as `"9/2"` or `"0.1"`; binary floating-point inputs are rejected. Fractions enumerate all compositions of the denominator and sum to 1. No permission or material safety is established by the scope flag.

The supplied response model is

`f_j(x) = sum_i a_ji x_i + sum_(i<k) b_jik x_i x_k`.

Assume the coefficient vector ranges over the declared Cartesian intervals, fixed for a realization. Monomials are nonnegative on the simplex. For each composition the lower and upper coefficient corners attain scalar endpoints; if correlations restrict the box these remain outer bounds. Independent property extrema need not constitute one jointly realized response vector. The guaranteed objective vector consists of lower endpoints for maximized responses and negatives of upper endpoints for minimized responses. A frontier entry is a representative composition per nondominated guarantee vector, not a list of every tied composition and not true response dominance under each common world. A failed lower/upper target has a violating coefficient corner in the declared box. Empty lattice or no feasible lattice point does not prove continuous-simplex infeasibility. A 2,000,000 dominance-comparison cap returns SEARCH_LIMIT, retaining a feasible witness if found.

## Constructive example
`paint-proxies.json` is a fictional two-base waterborne craft-material design. The labels refer to hypothetical previously qualified nonreactive components, not a recommended recipe. All coefficients are invented illustrative property units. Component A gives coverage 4 and flexibility 8; B gives coverage 8 and flexibility 2. The coverage interaction ranges [4,8], flexibility interaction [-2,0]. Targets are coverage at least 7 and flexibility at least 4.5. On the quarter-fraction grid, the equal-fraction composition is the only robust-feasible point: coverage [7,8], flexibility [4.5,5]. Both pure bases fail one protected requirement. This demonstrates joint design under nonlinear responses, not the physical merit or safe use of any paint.

## Contrast mode
Input `mode=contrast`, `pure_a`, `pure_b`, `midpoint`, `error_bounds` (nonnegative individual absolute error bounds in that order). Assume all three observations share one additive offset, identical total amount and process; the ideal response follows the two-component quadratic law. The pair term is `beta=4*m-2*a-2*b`, with exact radius `2*ea+2*eb+4*em` under independent hard residual-error intervals. The weights sum to zero so an arbitrary common additive offset cancels. Do not claim cancellation of changed preparation, multiplicative gain, unequal drift or arbitrary correlated errors. The example gives beta in [26/5,34/5]. Independent corner enumeration tests verify the design envelopes and guarantee frontier on generated small grids.

## Useful measurement design
Only after appropriate safe material selection and permissions, distinguish response under controlled preparation from compatibility and actual product function. Construct feasible mixture points, document units/lot/procedure and environmental variables, randomize or block order where justified, include relevant reference/repeat and hold out a composition not used to fit. Do not infer chemical safety or field performance from this polynomial.

## Source basis (inspected public source, not local validation)
NIST/SEMATECH Engineering Statistics Handbook, [What is a mixture design?](https://www.itl.nist.gov/div898/handbook/pri/section5/pri54.htm), supplies the simplex and mixture/process distinction. The exact corner and contrast constructions follow by direct algebra under the declared model. No claim of new chemistry, measured coefficients, or comprehensive literature review.
