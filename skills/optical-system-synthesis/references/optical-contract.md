# Paraxial optical synthesis contract

## Exact scope

All lengths use a single consistent unit; power is reduced-angle optical power per length, curvature inverse length, physical angle in radians, refractive indices dimensionless. Use integer or rational/decimal strings (no JSON floating point). The ray model is linear, centered, rotationally symmetric, meridional, ideal thin elements and positive homogeneous media. The supplied box is the full Cartesian product of symmetric height and reduced-angle ranges. It is not a probability law or a diffraction limit. The optional `angle_limit` (default 1/10 rad) is a declared screening condition, not a rigorously validated small-angle error tolerance. No lasers, devices or network access.

## Chain mode

Required: `mode: chain`, `elements` (1..64), `ray_box: [Y,U]` nonnegative. Optional `input_index` defaults to 1, `angle_limit`, `output_ray: [y,u]` reports an individual mapped ray whether or not inside the box. Elements in encounter order:
- `{"kind":"drift","length":d}`: nonnegative distance, current medium index n.
- `{"kind":"lens","power":Phi}`: ideal thin element, signed reduced optical power, same medium on either side. Physical focal length is n/Phi when nonzero.
- `{"kind":"interface","out_index":n2,"curvature":kappa}`: centered refractive interface; positive curvature means center to right in this convention. `curvature: 0` is planar; reduced angle preserved, physical angle changes.
- `{"kind":"stop","aperture":a}`: identity transfer with nonnegative half-aperture. Other elements may also have optional half-aperture at their output plane.

M = T_last ... T_first; determinant 1. `is_imaging_plane` iff B=0, magnification A. `ray_fourier_plane` iff A=0. `is_afocal` iff C=0. To add a drift t in output medium n solve B+tD/n=0: t=-nB/D if D!=0; D=0 has no finite plane by determinant one. A negative t refers to a virtual plane, not a negative physical propagation element. At each declared plane the support value of its height row is |A|Y+|B|U, and of its reduced-angle row |C|Y+|D|U; divide latter by current n. Each exact bound has an explicit corner witness. Check stops only at declared planes; within a homogeneous straight drift extrema of absolute ray height occur at endpoints, but undeclared physical obstructions are not included. Report full-box acceptance without silently clipping and analyzing the reduced set. Aperture failure means at least one corner ray is outside a declared stop.

## Relay mode

`mode: relay`, positive `length`, negative `magnification`, `ray_box`, optional `lens_apertures` (2 half-apertures) and `angle_limit`. Two positive air thin lenses, focal-plane object and image: drift f1, lens 1/f1, drift f1+f2, lens 1/f2, drift f2. Target length l and m imply f1=l/[2(1-m)], f2=-m f1. Direct multiplication yields diag(m,1/m). This is unique in this specified family, not among all optical architectures. Lens stop radii required are Y+f1 U and |m|Y+f1 U. Check both, and all angle limits separately.

## Worked examples

`relay.json`: length 12, m=-2, Y=1/10, U=1/20 -> f1=2, f2=4, required radii 1/5 and 3/10. `clipped-image.json`: same exact transfer, first lens radius 19/100 fails. `interface.json`: planar 1 to 3/2 interface followed by 3 length units; reduced angle remains unchanged, physical angle decreases, translation B=2. This is a constructive geometrical result, not measured image quality. Wavelength, finite lens thickness, off-axis deviations, manufacturing and alignment are unmodeled.

## Research basis

T. A. Corcovilos, *Beyond the ABCDs: A better matrix method for geometric optics by using homogeneous coordinates*, American Journal of Physics 91 (2023), DOI 10.1119/5.0083069. Repository abstract inspected 2026-11-29 (https://dsc.duq.edu/faculty/1275/), documenting centered paraxial limits and a broader method. J. R. Fienup, *Fourier-optics imaging analysis with ABCD matrices: tutorial*, JOSA A 41 (2024), 2361+, indexed abstract and reduced-angle excerpt inspected; no wave propagation implementation claimed. Matrix and support-function checks in this Skill are derived directly.
