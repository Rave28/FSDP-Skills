# Exact cell and laminate contract

## Inputs and execution

Run from the Skill directory with `python -B scripts/homogenize.py <example.json>` (Python 3, SymPy; no network). All scalar values are integers or rational/decimal strings, not JSON floats. `exact_io.py` enforces bounded number strings, a 1 MB input and unique JSON keys. Arrays are in declared coordinate order. Outputs are exact rational strings. No unit inference. Keep every shift and measure consistent with a common physical coordinate system.

### Anisotropic laminate

Supply `mode: laminate`, `layers` (1..32 records each with positive `fraction` and symmetric positive definite 2x2 `tensor` in global coordinates; fractions sum to 1). Optional `normal` is an exact rational unit vector (default [1,0]); `gradient` is the imposed mean gradient (default [1,0]). The tangent is the normal rotated counterclockwise by 90 degrees. The field convention is j=K g (the sign of a physical diffusion flux may be minus this). Ideal layers have perfect contact and scale separation.

In normal/tangent axes write K_i=[[a_i,b_i],[b_i,c_i]]. Let H=sum f_i/a_i, C=sum f_i b_i/a_i, T=sum f_i(c_i-b_i^2/a_i). For mean g, common tangential g_t and common normal flux J_n give g_n^i=(J_n-b_i g_t)/a_i. Averaging implies J_n=(g_n+C g_t)/H. Averaging tangential flux yields the local effective tensor [[1/H,C/H],[C/H,T+C^2/H]]. Rotate back. Check that averaged gradients and fluxes match, common normal flux is exact, energy equals mean-field energy, and arithmetic-tensor minus effective and effective minus harmonic-tensor are positive semidefinite. These are exact ideal laminate formulas, not a numerical RVE extrapolation.

### Periodic discrete cell

Supply `mode: periodic`, `nodes` (1..24 indexed from zero), `edges` (1..96 records `tail`, `head`, 2-vector `shift`, strictly positive `conductance`), positive `measure`. An edge shift is the affine macroscopic increment vector in the chosen periodic coordinates, including an appropriate node-position offset if used. A self-edge is allowed only for nonzero shift. Parallel edges are distinct physical paths. Count each unoriented physical edge once with arbitrary reference orientation. Disconnected components are permitted. Optional `gradient` defaults to [1,0], `trial_potential` defaults to a zero vector per node, `trial_flux` defaults to zero per edge. Both trial vectors refer to the same orientation and gradient; a supplied trial flux must satisfy B j=0.

Define B with -1 at tail, +1 at head, D with one row per shift, K diagonal conductance. For mean gradient g, minimize `(Dg+B^T u)^T K(Dg+B^T u)/measure`. Positive weights give the linear normal equations `B K B^T u = -B K Dg`; one fixed gauge in every connected component removes constant nullspaces. With two unit gradients get U and J=K(D+B^T U). The effective matrix is `(D+B^T U)^T J/measure = D^T J/measure`. B J=0 proves node balance, and the tensor is symmetric positive semidefinite. Rank deficiency supplies an exact null direction. Changing internal affine-coordinate origin by D -> D+B^T W leaves effective response unchanged. Reversing an edge changes both B column and D row signs, not response.

For any trial u, its energy is an upper bound. For any balanced j, complete the square in e=Dg+B^T u: e^T K e >= 2 j^T e-j^T K^-1 j; j^T e=j^T Dg. Divide by measure. At the solution j=K e equality holds. The tool reports the actual lower and upper trial values and equal optimal dual value, not merely a converged solver status. A contractible finite component admits cancellation of all affine shifts if they are internal coordinate differences. A winding cycle can create nonzero effective response. A graph cycle alone is not sufficient; shifts must contribute nonzero periods.

## Worked cases and limits

`anisotropic-laminate.json`: equal fractions of [[2,1],[1,3]] and [[4,-1],[-1,2]] yield [[8/3,1/3],[1/3,13/6]], although the arithmetic tensor is diagonal. `periodic-cell.json`: horizontal series loop with conductances 1 and 3, vertical period edge 2 gives diag(3/4,2). `parallel-cell.json`: the same conductance values on two parallel horizontal period edges and one vertical edge yield diag(4,2). The latter changes the geometry; no equal mass, length or phase-fraction claim follows from the conductance multiset.

These finite networks are exact models, not automatic representations of continuum cells. A continuum RVE needs the actual PDE, boundary/interface law, correctors, mesh/discretization justification, scale separation and validation. Mechanical elasticity, plasticity, damage, frequency dispersion and thermal interface resistance require additional independent constitutive laws. No fabricated material property or manufacture guarantee.

## Research basis

- Continuum periodic correctors and effective conductivity: *Imposing different boundary conditions for thermal computational homogenization problems with FFT- and tensor-train-based Green's operator methods*, DOI 10.1002/nme.7423. Indexed article passage inspected on 2026-11-29, supporting the distinction between periodic cell and finite apparent property; not a source for every discrete formula above.
- *Stress minimization for lattice structures. Part I: Micro-structure design*, DOI 10.1098/rsta.2020.0109. Indexed article passage on cell problems, not independently reimplemented elasticity. The finite network and laminate identities above are derived directly and checked locally. No novelty or literature-completeness claim.
