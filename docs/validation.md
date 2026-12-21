# PLAXIS SoilTest validation

Native numgeo was checked against **78 PLAXIS SoilTest 2026.1 simulations**. The largest stress-component difference, normalised by the peak absolute PLAXIS stress component on each path, was **1.49%** in undrained clay.

[All 78 plots](benchmarks/soiltest-plots.zip){ .md-button } [Inputs and results](benchmarks/data.zip){ .md-button }

## Triaxial compression of clay

<figure class="ng-system">
<a href="benchmarks/soiltest-system.svg" title="Open the full drawing"><img src="benchmarks/soiltest-system.svg" alt="Clay at 100 kPa. The cube shortens in y. Effective lateral stress is fixed for the drained test and total lateral stress for the undrained test."></a>
<figcaption>The drained test holds lateral effective stress constant. The undrained test holds lateral total stress constant.</figcaption>
</figure>

<figure class="ng-system">
<a href="benchmarks/drainage-comparison.svg" title="Open the full plot"><img src="benchmarks/drainage-comparison.svg" alt="At 10% shortening, drained and undrained clay reach about 150 and 72 kPa deviatoric stress. Mean effective pressure rises with drainage and falls without it."></a>
<figcaption>Lines show native numgeo. Diamonds show PLAXIS SoilTest. Both tests start at 100 kPa confinement.</figcaption>
</figure>

### Drained clay

The lateral effective pressure stays at 100 kPa as the specimen shortens. The deviatoric stress reaches a plateau near 5% compression. At 10% compression both numgeo and PLAXIS SoilTest give **q = 149.53 kPa**.

[![Drained clay. Deviatoric stress, effective stress path and axial pressure for numgeo and PLAXIS SoilTest.](benchmarks/clay_cd.svg)](benchmarks/clay_cd.svg)

### Undrained clay

Close the drainage boundaries and maintain 100 kPa total lateral pressure. As the specimen shortens, excess pore pressure builds up and mean effective pressure falls. The deviatoric stress levels off near **72 kPa**.

[![Undrained clay. Deviatoric stress, effective stress path and excess pore pressure for both solvers.](benchmarks/clay_cu.svg)](benchmarks/clay_cu.svg)

The numgeo specimen uses one stabilised U8P8-SAT-3D element with reduced integration, an initial void ratio of 1 and a water bulk modulus of 2.2 × 10⁶ kPa. Node 1 supplies the pressure. The PLAXIS pressure sign is reversed so a positive value indicates an increase.

## Overconsolidated material

The dilatant specimen starts at an isotropic pressure of 100 kPa with a cap intercept of 162.70 kPa. The initial stress state lies inside the cap. The change in slope marks yielding during drained compression.

[![Overconsolidated material. Deviatoric stress, effective stress path and axial pressure during drained loading.](benchmarks/dilatant_ocd.svg)](benchmarks/dilatant_ocd.svg)

## Independent material

The independent material has zero cohesion and a prescribed K₀<sup>nc</sup> of 0.64. This undrained test ends at **8% axial compression**. Eleven tests use this independent parameter set, including two with rotation of the principal directions.

[![Independent material. Deviatoric stress, effective stress path and excess pore pressure during undrained compression.](benchmarks/independent_cu.svg)](benchmarks/independent_cu.svg)

## Material sets

| Set | λ∗ | κ∗ | νur | c′ (kPa) | φ′ | ψ | K₀nc |
|---|---:|---:|---:|---:|---:|---:|---:|
| Clay | 0.050 | 0.010 | 0.15 | 1 | 25° | 0° | Auto |
| Peat | 0.150 | 0.030 | 0.15 | 2 | 23° | 0° | Auto |
| Dilatant | 0.085 | 0.018 | 0.15 | 1.5 | 30° | 5° | Auto |
| Independent | 0.098 | 0.024 | 0.22 | 0 | 27° | 0° | 0.64 |

All use p<sub>min</sub> = 1 kPa. Auto selects 1 − sin φ′. The drained tests use a unit cube and eight integration points. The triaxial cases impose axial strain and transverse forces. The general strain paths impose the recorded deformation, including shear. Low-pressure paths start at 3 or 10 kPa. Overconsolidated cases prescribe an initial cap. Exact boundary conditions and pressure histories are in the individual input files.

<figure class="ng-system">
<a href="benchmarks/loading-modes.svg" title="Open the full drawing"><img src="benchmarks/loading-modes.svg" alt="Initial and deformed shapes for isotropic, confined, simple shear, compression, extension and mixed loading."></a>
<figcaption>Six examples of loading. The dashed outline marks the undeformed specimen.</figcaption>
</figure>

[Reproduction steps](reproduce.md) · [CalculiX and numgeo](verification.md)
