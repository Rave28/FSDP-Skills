# Worked cases and further operations

## Mixed field: interface and boundary effects

On lengths 1,2 with conductivities 2,1 and sources 3,-1, left u=0 and right natural h=2,g=1: run examples/field.json. Derive conservation and the Robin law before solving; independently assemble the two-cell P1 space. The piecewise constant source permits exact continuous reconstruction from flux, and exact energy error is known. When a source discontinuity or material boundary is moved, the nodal interpolation identity requires a conforming mesh containing the change. With contact resistance a jump law u_left-u_right=r q replaces continuity, requiring a different space and energy. Do not silently use this helper.

## Pure Neumann

For f=1 on length 1, g_L=0,g_R=-1, compatibility holds and u(x)=-x^2/(2k)+C. Fix C=0 for computation. Changing g_R to 0 makes net flux incompatible. No mesh refinement cures a physically inconsistent global balance. Distinguish a singular linear system due to gauge from a genuinely empty feasible set.

## Coherent wave matching

Between impedances 1 and 4, a single quarter-wave layer of impedance 2 matches the input (R=0,T=1, t=-2i). With no layer R=9/25, T=16/25. Quarter-wave matching is frequency-specific; two half-wave interfaces can have a different net reflection than either interface alone. A pressure increase is not gain of energy. For two quarter-wave layers with impedances z1,z2, input impedance is z1^2*Z_R/z2^2; reversal changes it unless z1=z2 (or special equality of observable power). The layer order is a physical degree of freedom.

## Beyond the helper

For u_tt=c^2 u_xx on [0,L], Dirichlet/Dirichlet gives angular frequencies c*n*pi/L for n>=1; Dirichlet/Neumann gives c*(n+1/2)*pi/L for n>=0. Neumann/Neumann includes the constant zero mode. Same material and size, different boundary physics. Derive the spatial eigenproblem and admissible energy space before applying Rayleigh quotients. For a self-adjoint positive stiffness with positive mass, conforming Rayleigh-Ritz upper bounds discrete eigenvalues under the min-max hypotheses, not a lower bound or an open-resonance certificate. For vector elasticity remove rigid modes and check coercivity (or inf-sup for mixed formulations); stress and displacement continuity are tensor/interface laws. For a general nonlinear, loss-bearing or moving boundary problem derive the appropriate energy balance and use a qualified numerical method; never generalize the exact 1-D formulas by naming a physical analogy.

These are independently derived model examples, not empirical experiments or claims of original mathematical novelty.
