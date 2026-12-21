# CalculiX UMAT and native numgeo

Across **seven finite-element tests** and **1,320 increments**, the largest stress-component difference was **0.00703 kPa**. The two solvers used different meshes of the same unit cube.

<figure class="ng-system">
<a href="benchmarks/solver-meshes.svg" title="Open the full drawing"><img src="benchmarks/solver-meshes.svg" alt="Two stacked CalculiX C3D8 elements with 16 integration points and one native numgeo U8 solid with eight points. Both cubes have 1 m sides."></a>
<figcaption>Filled dots inside the cubes are integration points. The four copper nodes at mid-height can move vertically.</figcaption>
</figure>

[Triaxial test](#drained-triaxial-compression) · [Isotropic cycle](#isotropic-compression-and-unloading) · [Five tests with PLAXIS](#five-direct-comparisons-with-plaxis)

## Drained triaxial compression

<figure class="ng-system">
<a href="benchmarks/triaxial-system.svg" title="Open the full drawing"><img src="benchmarks/triaxial-system.svg" alt="A 1 m cube at 100 kPa, shortened 2% in the vertical z direction. CalculiX applies face pressure and numgeo uses the equivalent corner forces."></a>
</figure>

Both solvers maintain 100 kPa lateral pressure while compressing the [example material](material.md) by 2%. For this zero-cohesion material, the two solvers reach **q = 88.87 kPa**.

![Deviatoric stress against axial compression in CalculiX and native numgeo.](benchmarks/ss_triaxial.svg)

The [drained clay test in the film](validation.md#drained-clay) uses a different material and continues to 10% compression.

## Isotropic compression and unloading

<figure class="ng-system">
<a href="benchmarks/cycle-system.svg" title="Open the full drawing"><img src="benchmarks/cycle-system.svg" alt="Compress each axis by 0.2% over 100 increments and unload to 0.19% by increment 120. Keep shear strain at zero."></a>
</figure>

The reversal at increment 100 separates virgin compression from elastic unloading. The two codes use the same deformation increments and different step clocks.

![Mean effective pressure during loading and unloading with a dashed line at increment 100.](benchmarks/ss_isotropic.svg)

For virgin compression with zero cohesion, the analytical solution is **p′ = 100 exp(−εᵥ / λ∗)** kPa. At εᵥ = −0.006 and λ∗ = 0.05, it gives 112.750 kPa. Both solvers reach 112.748 kPa before unloading.

## Cap hardening

Both calculations store the cap separately from pressure. It remains at 112.748 kPa on the unloading branch and reaches 162.454 kPa at the end of the triaxial path. Checking the state history matters because the next loading cycle starts from this surface.

![SDV1 cap pressure through both loading paths with the isotropic unloading interval shaded.](benchmarks/cap.svg)

## Five direct comparisons with PLAXIS

Brown lines show native numgeo, green circles show the CalculiX UMAT and purple diamonds show PLAXIS SoilTest 2026.1. Each solver follows the same prescribed strain path. The drawings exaggerate deformation and mark the original shape with dashed lines.

### Confined compression of clay

<figure class="ng-pair">
<a href="benchmarks/clay_oed-system.svg" title="Open the loading diagram"><img src="benchmarks/clay_oed-system.svg" alt="Oedometer with restrained lateral strains and 4% vertical compression."></a>
<a href="benchmarks/clay_oed.svg" title="Open the comparison"><img src="benchmarks/clay_oed.svg" alt="Vertical pressure in oedometer compression for numgeo, CalculiX and PLAXIS."></a>
<figcaption>Holding lateral strains at zero allows both lateral stresses to change. The clay has an effective cohesion of 1 kPa.</figcaption>
</figure>

### Simple shear of clay

<figure class="ng-pair">
<a href="benchmarks/clay_dss-system.svg" title="Open the loading diagram"><img src="benchmarks/clay_dss-system.svg" alt="Clay with 50 mm horizontal motion of the top and no normal strain."></a>
<a href="benchmarks/clay_dss.svg" title="Open the comparison"><img src="benchmarks/clay_dss.svg" alt="Shear stress in clay up to 5 percent shear strain in all three codes."></a>
<figcaption>At 5% shear strain all three solvers give a shear stress of 34.43 kPa.</figcaption>
</figure>

### Combined shear and compression

<figure class="ng-pair">
<a href="benchmarks/clay_mixed-system.svg" title="Open the loading diagram"><img src="benchmarks/clay_mixed-system.svg" alt="Simultaneous compression in x and y, extension in z and shear in xy."></a>
<a href="benchmarks/clay_mixed.svg" title="Open the comparison"><img src="benchmarks/clay_mixed.svg" alt="Shear stress versus fraction of the prescribed mixed path."></a>
<figcaption>The specimen shortens in x and y while extending in z. Shear stress develops as the top face moves horizontally.</figcaption>
</figure>

### Isotropic compression of peat

<figure class="ng-pair">
<a href="benchmarks/peat_iso-system.svg" title="Open the loading diagram"><img src="benchmarks/peat_iso-system.svg" alt="Peat under 1% shortening in each direction."></a>
<a href="benchmarks/peat_iso.svg" title="Open the comparison"><img src="benchmarks/peat_iso.svg" alt="Isotropic compression of peat in all three codes."></a>
<figcaption>Equal strains give equal principal stresses here. The mean pressure therefore equals −σ′ₓₓ. The peat has λ∗ = 0.15 and κ∗ = 0.03.</figcaption>
</figure>

### Simple shear of the held-out material

<figure class="ng-pair">
<a href="benchmarks/independent_dss-system.svg" title="Open the loading diagram"><img src="benchmarks/independent_dss-system.svg" alt="Held-out material at 85 kPa with 40 mm horizontal displacement."></a>
<a href="benchmarks/independent_dss.svg" title="Open the comparison"><img src="benchmarks/independent_dss.svg" alt="Simple shear on the independent material set in the three solvers."></a>
<figcaption>This independent material has K₀<sup>nc</sup> = 0.64 and was held out during implementation.</figcaption>
</figure>

[Reproduce the seven tests](reproduce.md) · [Download all setup drawings](benchmarks/systems.zip)

**Abaqus status.** The [Abaqus/Standard jobs](abaqus.md) have input files, an ODB checker and a batch launcher. They await a licensed solver run. The plotted UMAT results come from CalculiX.
