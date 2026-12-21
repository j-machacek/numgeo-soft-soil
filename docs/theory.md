# Soft Soil theory

The numgeo formulation combines pressure-dependent elasticity, a hardening compression cap and a Mohr–Coulomb shear surface. Plastic volumetric compression expands the cap. The UMAT stores its isotropic intercept in SDV1.

<figure class="ng-system">
<a href="benchmarks/soft-soil-cap.svg" title="Open the full diagram"><img src="benchmarks/soft-soil-cap.svg" alt="The cap expands from 84.84 kPa to 127.45 kPa during at-rest loading. The Mohr–Coulomb limit is shown in orange."></a>
<figcaption>At-rest loading increases the cap intercept from 84.84 kPa to 127.45 kPa. The orange line marks the shear limit.</figcaption>
</figure>

## numgeo manual

- [Constitutive equations](manual.html#theory)
- [Initial stress and cap pressure](manual.html#initialisation-and-stress-history)
- [Integration algorithm and tangent](manual.html#local-integration-algorithm)
- [Native numgeo input](manual.html#reference)

[Material constants and state variables](material.md) · [Fortran implementation](https://github.com/j-machacek/numgeo-soft-soil/blob/main/src/material_soft_soil_.f90) · [numgeo documentation](https://j-machacek.github.io/numgeo/dev/)
