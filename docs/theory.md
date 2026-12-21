# Soft Soil theory

[Read the Soft Soil chapter of the numgeo manual](manual.html#theory){ .md-button .md-button--primary }

<figure class="ng-system">
<a href="benchmarks/soft-soil-cap.svg" title="Open the full diagram"><img src="benchmarks/soft-soil-cap.svg" alt="The cap expands from 84.84 kPa to 127.45 kPa during at-rest loading. The Mohr–Coulomb limit is shown in orange."></a>
<figcaption>From the numgeo manual · Follow the dotted loading path from the green cap to the blue one. Plastic compression raises the cap pressure stored in SDV1.</figcaption>
</figure>

The [numgeo documentation](https://j-machacek.github.io/numgeo/dev/) is versioned. This package includes the input and theory chapters from the 20 December 2026 manual, with equations and the cap diagram available offline. The [material reference](manual.html#reference) gives the native input syntax. The [online Soft Soil chapter](https://j-machacek.github.io/numgeo/dev/theory/constitutive-models/mechanical-models/soft-soil.html) will be available when the development manual is published with this model.

## Read the UMAT results

The small-strain UMAT receives effective stress. Normal compression is negative. The output variables **p′**, **q** and **p<sub>c</sub>** are positive magnitudes. The normal pressure plotted in an oedometer is −σ′<sub>yy</sub> with the loading direction used in the SoilTest decks.

| Physical question | Quantity to inspect | Numerical example |
|---|---|---|
| Is the material loading the cap? | Compare equivalent pressure SDV4 with the cap SDV1. They coincide during primary isotropic compression. | [Isotropic test](verification.md#isotropic-compression-and-unloading) |
| What changes on unloading? | Mean pressure SDV2 falls. The cap remains at its largest value. The ratio in SDV5 increases. | [Cap history](verification.md#cap-hardening) |
| Is the soil approaching shear failure? | Follow the stress path in p′–q space and the accumulated shear measure SDV7. The shear limit depends on the principal stresses. | [Drained and undrained paths](validation.md) |
| Why does a rate-independent soil settle over time? | In a coupled model, drainage changes effective stress even at constant total load. At fixed drained effective stress the model predicts no additional creep. | [Hold and column](consolidation.md) |

## Initialise a new analysis

Use the modified indices λ∗ and κ∗. They describe slopes in logarithmic pressure space. The swelling index sets the elastic bulk stiffness. The difference λ∗ − κ∗ sets the hardening rate. Zero for K₀<sup>nc</sup> selects 1 − sin φ′. The eighth constant is a pressure floor in the current stress units.

A prescribed cap is an isotropic pressure intercept. An anisotropic initial stress can imply an equivalent pressure greater than the mean. Check that the initial cap contains that stress state. The [UMAT material card](material.md) shows how to prescribe SDV1, how the code handles a smaller intercept and how all eight state variables are ordered.

For the constitutive update itself, see [the integration algorithm](manual.html#local-integration-algorithm) and the [Fortran kernel](https://github.com/j-machacek/numgeo-soft-soil/blob/main/src/material_soft_soil_.f90).
