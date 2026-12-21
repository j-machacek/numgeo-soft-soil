# Soft Soil material model

This rate-independent model combines pressure-dependent elasticity, a hardening compression cap, non-associated Mohr–Coulomb shear and a zero-tension cutoff. Use it for primary compression and unloading of compressible soil.

Read the [Soft Soil theory in the numgeo manual](manual.html#theory) for the derivation, or follow the [UMAT notation guide](theory.md) to relate it to the output variables below.

## Abaqus material card

```text
*Material,name=SOFT-SOIL
*Depvar
8
*User Material, constants=8, unsymm
0.05, 0.01, 0.15, 0., 25., 0., 0., 1.
```

The eight entries below use kPa for stress. Change the cohesion, pressure floor, initial stresses and cap pressure together when changing stress units.

| Position | Symbol | Input |
|---:|:---|:---|
| 1 | λ∗ | Modified compression index, greater than κ∗ |
| 2 | κ∗ | Positive modified swelling index |
| 3 | ν<sub>ur</sub> | Unloading Poisson ratio from 0 to below 0.5 |
| 4 | c′ | Nonnegative effective cohesion |
| 5 | φ′ | Effective friction angle in degrees, strictly between 0 and 90 |
| 6 | ψ | Dilatancy angle in degrees, from 0 to φ′ |
| 7 | K₀<sup>nc</sup> | Normally consolidated lateral stress ratio, below 1. Zero selects 1 − sin φ′ |
| 8 | p<sub>min</sub> | Positive pressure floor for stiffness and initial cap |

Use modified indices directly. A conventional compression index measured on an e–log₁₀ p plot requires conversion.

## Stress update

Let s₁ ≥ s₂ ≥ s₃ be compression-positive principal pressures and p their mean. The bulk modulus is **K = max(p + c′ cot φ′, p<sub>min</sub>) / κ∗**. The cap uses the modified stress difference D = s₁ − s₂ + a(s₂ − s₃), with a = (3 + sin φ′) / (3 − sin φ′).

For k = K₀<sup>nc</sup>, r = λ∗ / κ∗ and ν = ν<sub>ur</sub>, the following equations define the cap.

```text
d   = (1 + 2k)(1 − 2ν)r − (1 − k)(1 + ν)
M²  = 9 [ ((1 − k)/(1 + 2k))² + (1 − k)(1 − 2ν)(r − 1)/d ]
peq = p + D² / [ M² (p + c′ cot φ′) ]
```

The denominator d must be positive. During primary compression the equivalent pressure reaches the cap intercept p<sub>c</sub>. Plastic cap compression of magnitude Δε increases that intercept by a factor exp[Δε/(λ∗ − κ∗)]. The shear limit is (1 − sin φ′)s₁ − (1 + sin φ′)s₃ = 2c′ cos φ′. When both surfaces are exceeded the algorithm tries the cap first. If shear controls, the cap expands enough to enclose the returned stress.

## Initial state

The supplied examples start at −100 kPa in all three normal directions. Place this example before the first Abaqus step to start with a 150 kPa isotropic cap.

```text
*Initial Conditions, type=STRESS
SOIL, -100., -100., -100., 0., 0., 0.
*Initial Conditions, type=SOLUTION
SOIL, 150., 0., 0., 0., 0., 0., 0.
0.
```

Specify the pressure intercept in SDV1. Leave the other values zero. With all SDVs initially zero, the model takes the larger of the initial equivalent pressure and p<sub>min</sub>. It also raises any smaller prescribed cap to that limit. The cap intercept has units of stress. An OCR is dimensionless.

## Integration-point history

| SDV | Meaning |
|---:|---|
| 1 | Isotropic cap intercept |
| 2 | Mean effective pressure p, positive in compression |
| 3 | Deviatoric stress q = √(3J₂) |
| 4 | Equivalent cap pressure p<sub>eq</sub> |
| 5 | Cap intercept divided by equivalent pressure, regularized near zero |
| 6 | Accumulated cap plastic volume strain, negative in compression |
| 7 | Accumulated engineering shear measure from the shear multiplier |
| 8 | Current unloading modulus 3K(1 − 2ν<sub>ur</sub>) |

The update subdivides the strain path and differentiates the complete path numerically when plastic flow or subdivision occurs. The tangent can be unsymmetric.

**Formulation** · PLAXIS 3D Material Models Manual, 2026.1, chapter 10. The intersection rule and regularization are implementation choices in the numgeo model. [Inspect the kernel](https://github.com/j-machacek/numgeo-soft-soil/blob/main/src/material_soft_soil_.f90).
