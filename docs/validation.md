# PLAXIS SoilTest validation

How does drainage change the response of the same clay? Start with the two tests below or [explore all 78 simulations](#explore-every-path).

<figure class="ng-system">
<a href="benchmarks/soiltest-system.svg" title="Open the full drawing"><img src="benchmarks/soiltest-system.svg" alt="Clay at 100 kPa. The cube shortens in y. Effective lateral stress is fixed for the drained test and total lateral stress for the undrained test."></a>
<figcaption>Clay triaxial tests · The same 10% axial compression gives different effective stress paths when water cannot escape.</figcaption>
</figure>

<figure class="ng-system">
<a href="benchmarks/drainage-comparison.svg" title="Open the full plot"><img src="benchmarks/drainage-comparison.svg" alt="At 10% shortening, drained and undrained clay reach about 150 and 72 kPa deviatoric stress. Mean effective pressure rises with drainage and falls without it."></a>
<figcaption>At 10% compression the drained clay carries about twice the deviatoric stress of the undrained clay. Both simulations start at 100 kPa. The diamonds show PLAXIS SoilTest.</figcaption>
</figure>

## Explore every path

Select a test and press **Play**. The dashed cube shows the initial shape. The solid cube follows the recorded PLAXIS strains. The graph compares native numgeo with PLAXIS at the same increment.

<div id="ng-lab" class="ng-panel" hidden>
<div class="ng-controls">
<label>Loading path<select id="ng-case"></select></label>
<label>Quantity<select id="ng-metric"><option value="1">Deviatoric stress q</option><option value="0">Mean pressure p′</option><option value="4">Axial pressure −σ′yy</option><option value="6">Shear stress σxy</option><option value="8">Excess pore pressure</option></select></label>
</div>
<div class="ng-live">
<div class="ng-shape">
<svg id="ng-specimen" viewBox="0 0 248 224" role="img" aria-label="Deformed specimen from SoilTest strain data"></svg>
<div id="ng-pressure"></div>
<label><input id="ng-true" type="checkbox"> True scale</label>
</div>
<div class="ng-history">
<div class="ng-key"><span>numgeo</span><span>PLAXIS</span></div>
<svg id="ng-curve" viewBox="0 0 700 334" role="img" aria-label="numgeo and PLAXIS histories at corresponding increments"></svg>
<div id="ng-strain"></div>
</div>
</div>
<div class="ng-readouts"><span>numgeo<strong id="ng-native"></strong></span><span>PLAXIS<strong id="ng-ref"></strong></span></div>
<div class="ng-road-top"><label for="ng-i" id="ng-step">Increment</label><div class="ng-stage-lab"><button type="button" id="ng-animate">Play</button></div></div>
<input id="ng-i" type="range" min="1" value="200" max="200" step="1">
</div>

The two readings show the selected quantity in kPa. For the four undrained tests you can also select excess pore pressure. Strains are positive in extension. The drawing applies engineering shear as horizontal motion of the top face.

<figure class="ng-system">
<a href="benchmarks/loading-modes.svg" title="Open the full drawing"><img src="benchmarks/loading-modes.svg" alt="Initial and deformed shapes for isotropic, confined, simple shear, compression, extension and mixed loading."></a>
<figcaption>Six examples of loading. The dashed outline marks the undeformed specimen.</figcaption>
</figure>

## What was checked?

Native numgeo replayed **78 PLAXIS SoilTest 2026.1 simulations**. The tests cover clay, peat and dilatant materials, including low initial pressures, unloading and changes in principal stress direction. Eleven tests used a separate material set held back during implementation.

[Reproduce the comparisons](reproduce.md) · [Inputs and solver histories](benchmarks/data.zip) · [All setup drawings](benchmarks/systems.zip)

## Drained clay

The opening chart in the [Soft Soil film](benchmarks/soft-soil.mp4) shows this test. The lateral effective pressure stays at 100 kPa as the specimen shortens. The deviatoric stress reaches a plateau near 5% compression. At 10% compression both numgeo and PLAXIS SoilTest give **q = 149.53 kPa**.

[![Drained clay. Deviatoric stress, effective stress path and axial pressure for numgeo and PLAXIS SoilTest.](benchmarks/clay_cd.svg)](benchmarks/clay_cd.svg)

## Undrained clay at 100 kPa

Close the drainage boundaries and maintain 100 kPa total lateral pressure. As the specimen shortens, excess pore pressure builds up and mean effective pressure falls. The deviatoric stress levels off near **72 kPa**.

[![Undrained clay. Deviatoric stress, effective stress path and excess pore pressure for both solvers.](benchmarks/clay_cu.svg)](benchmarks/clay_cu.svg)

The numgeo specimen uses one stabilised U8P8-SAT-3D element with reduced integration, an initial void ratio of 1 and a water bulk modulus of 2.2 × 10⁶ kPa. Node 1 supplies the pressure. The PLAXIS pressure sign is reversed so a positive value indicates an increase.

## Overconsolidated material

The dilatant specimen starts at an isotropic pressure of 100 kPa with a cap intercept of 162.70 kPa. The initial stress state lies inside the cap. The change in slope marks yielding during drained compression.

[![Overconsolidated material. Deviatoric stress, effective stress path and axial pressure during drained loading.](benchmarks/dilatant_ocd.svg)](benchmarks/dilatant_ocd.svg)

## Independent material

The independent material has zero cohesion and a prescribed K₀<sup>nc</sup> of 0.64. This undrained test ends at **8% axial compression**. Select the independent material in the [path explorer](#explore-every-path) to see the other ten tests, including two with rotation of the principal directions.

[![Independent material. Deviatoric stress, effective stress path and excess pore pressure during undrained compression.](benchmarks/independent_cu.svg)](benchmarks/independent_cu.svg)

## Material sets

| Set | λ∗ | κ∗ | νur | c′ (kPa) | φ′ | ψ | K₀nc |
|---|---:|---:|---:|---:|---:|---:|---:|
| Clay | 0.050 | 0.010 | 0.15 | 1 | 25° | 0° | Auto |
| Peat | 0.150 | 0.030 | 0.15 | 2 | 23° | 0° | Auto |
| Dilatant | 0.085 | 0.018 | 0.15 | 1.5 | 30° | 5° | Auto |
| Independent | 0.098 | 0.024 | 0.22 | 0 | 27° | 0° | 0.64 |

All use p<sub>min</sub> = 1 kPa. Auto selects 1 − sin φ′. The drained tests use a unit cube and eight integration points. The triaxial cases impose axial strain and transverse forces. The general strain paths impose the recorded deformation, including shear. Low-pressure paths start at 3 or 10 kPa. Overconsolidated cases prescribe an initial cap. Exact boundary conditions and pressure histories are in the individual input files.

These are code-to-code validation tests. The curves test the implementation under the prescribed paths. They cannot establish an appropriate parameter set for a particular deposit. Continue to the [coupled column](consolidation.md), the [road embankment](embankment.md) or the [five comparisons including the UMAT](verification.md#five-direct-comparisons-with-plaxis).
