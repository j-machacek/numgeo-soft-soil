# Road embankment on peat and clay

The second lift of fill rests on a surface that has already settled **651 mm** at the centreline. How much more will the ground move during construction and after the last lift?

<figure class="ng-system">
<a href="benchmarks/road-section.svg" title="Open the full drawing"><img src="benchmarks/road-section.svg" alt="Two 2 m lifts over 3 m of peat, 3 m of clay and 4 m of sand. Ten 6 m drains at 2 m spacing. Locations A, B and C measure settlement, horizontal movement and pressure."></a>
<figcaption>Section through the centreline and right slope. Soft Soil describes the peat and clay. The fill and sand use Hardening Soil with Mohr–Coulomb shear.</figcaption>
</figure>

[Watch the film](benchmarks/soft-soil.mp4) · [Explore all 73 states](#follow-construction) · [Compare with PLAXIS 3D](#comparison-with-plaxis-3d) · [Download the model](benchmarks/tutorial25.zip)

## Tutorial 25 in numgeo-FreeCAD

Place the first 2 m of fill in one day. Wait one day for the excess pore pressure to dissipate, then place the second 2 m lift over the next day. At the end of filling, centre settlement reaches **939 mm**. Consolidation adds another **99 mm**.

<video controls playsinline muted preload="none" style="width:100%;height:auto" poster="benchmarks/tutorial25-mesh.png" aria-label="Tutorial 25. Two lifts placed on soft ground at true scale, followed by pore pressure dissipation.">
<source src="benchmarks/tutorial25.mp4" type="video/mp4">
<a href="benchmarks/tutorial25.mp4">Watch the 33-second animation</a>
</video>

The simulation uses `*Model change, add, position=deformed` for the second lift. Its new nodes follow the settled surface of the first lift. Both animations show **1× displacement**. The first sequence above shows vertical settlement in millimetres. The replay shows excess pore pressure during the final hold.

[Download the solver input](benchmarks/tutorial25.zip){ .md-button } [73 saved states](benchmarks/tutorial25.csv){ .md-button } [Detailed replay · 33 s](benchmarks/tutorial25.mp4){ .md-button }

## Follow construction

Select **Pause** to see the surface just before placement. Advance to **Lift 2 starts** to see how the second lift fits against it. The white lines show the ten vertical drains projected onto the front face.

<div class="ng-panel" id="ng-road">
<img id="ng-field" width="1320" height="836" src="benchmarks/tutorial25/56.webp" alt="Day 3. Two lifts on the settled foundation at 1× displacement. The section shows excess pore pressure in the upper soil layers and the ten projected drains.">
<div class="ng-road-top"><strong id="ng-day">Day 3.000 · Second lift</strong><button type="button" id="ng-play" hidden>Play</button></div>
<input id="ng-state" type="range" min="0" max="72" step="1" value="56" aria-label="Accepted numgeo state" hidden>
<div class="ng-stage" hidden><button data-frame="0">Initial</button><button data-frame="19">Lift 1 ends</button><button data-frame="32">Pause</button><button data-frame="33">Lift 2 starts</button><button data-frame="56">Lift 2 ends</button><button data-frame="72">Final</button></div>
<div class="ng-readouts"><span>A · Settlement<strong id="ng-settle">938.6 mm</strong></span><span>B · Toe movement<strong id="ng-toe">125.4 mm</strong></span><span>C · Probe excess<strong id="ng-probe">20.80 kPa</strong></span><span>Peak |excess|<strong id="ng-max">26.48 kPa</strong></span></div>
</div>

This section shows the first 28 m of the 60 m domain. The mesh follows the calculated corner and midside displacements. The colours interpolate the excess pressures at the corner nodes of each face. The maximum uses all **1,166 pressure nodes** in the ground.

At day 4.629 the probe already reads 0.87 kPa, while the maximum in the ground is still 1.28 kPa. The calculation continues to day 4.868, when the maximum reaches 0.85 kPa.

## Monitoring points

| Reported quantity | Location and sign |
|---|---|
| **A** · Centre settlement | −uᶻ at the original ground surface (0, 0, 0), positive down |
| **B** · Toe movement | uₓ at (20, 0, 0), positive outwards |
| **C** · Probe pressure | Water pressure at (0.7, 0, −3) minus the initial 20 kPa. The closest PLAXIS point is at x ≈ 0.682 m. |
| Stop | Maximum absolute excess over the ground falls to 1 kPa or less at an accepted increment |

## Comparison with PLAXIS 3D

The reference is [PLAXIS 3D Tutorial 06, construction of a road embankment](https://bentleysystems.service-now.com/community?id=kb_article&sysparm_article=KB0108018). The comparison uses the PLAXIS 3D 2026.1 export with ten drains and the same placement times. Each calculation stops when the maximum absolute excess pore pressure falls to 1 kPa or less.

<figure class="ng-system">
<a href="benchmarks/tutorial25-stages.svg" title="Open the construction sequence"><img src="benchmarks/tutorial25-stages.svg" alt="Each solver places the lifts on days one and three. The final consolidation stage ends at day 4.868 in numgeo and day 7.303 in PLAXIS."></a>
<figcaption>The first three days are identical in duration. The final hold lasts 1.87 days in numgeo and 4.30 days in PLAXIS.</figcaption>
</figure>

<figure class="ng-system">
<a href="benchmarks/tutorial25-plaxis.svg" title="Open the full plot"><img src="benchmarks/tutorial25-plaxis.svg" alt="Centre settlement, horizontal toe movement and excess pore pressure at the probe in numgeo Tutorial 25 and PLAXIS 3D."></a>
<figcaption>The line follows the 73 saved numgeo states. Diamonds sample the 70 PLAXIS states. Shading marks placement of the two lifts.</figcaption>
</figure>

**During construction**, the centre settles faster in numgeo. By day 3 it has moved down 939 mm in numgeo and 815 mm in PLAXIS. Excess pore pressure at the probe is 20.8 kPa in numgeo and 27.1 kPa in PLAXIS.

**At the respective stops**, centre settlement reaches 1,038 mm in numgeo and 1,025 mm in PLAXIS. Outward movement at the toe reaches 136 mm and 176 mm respectively. The **40 mm difference at the toe** remains unresolved. The [SoilTest comparisons](validation.md) isolate the constitutive response. In this application the soil models, hydraulic response, mesh and staged construction all influence the movements.

## Geometry and construction

<figure class="ng-system">
<a href="benchmarks/road-boundaries.svg" title="Open the full drawing"><img src="benchmarks/road-boundaries.svg" alt="Plan of a 2 m wide strip. Ten drains are at mid-width. The monitoring points are on the front face. The section shows the hydraulic boundaries, side rollers and fixed base."></a>
<figcaption>The plan separates the measurement plane from the drain row. The lower drawing shows the full 60 m domain.</figcaption>
</figure>

The model represents a **60 m × 2 m** strip of the symmetrical half-embankment. The ground contains 3,957 coupled quadratic tetrahedra. The first lift adds 267 solid tetrahedra and the second adds 150. The completed model has **4,374 tetrahedra and 7,937 nodes**.

| Region | Elevation (m) | Mechanical response |
|---|---|---|
| Fill | 0 to +4 | Hardening Soil with Mohr–Coulomb shear, activated in two lifts |
| Peat | 0 to −3 | Soft Soil, λ∗ = 0.15, κ∗ = 0.03 |
| Clay | −3 to −6 | Soft Soil, λ∗ = 0.05, κ∗ = 0.01 |
| Sand | −6 to −10 | Hardening Soil with Mohr–Coulomb shear |

The water table is 1 m below grade. The input specifies the initial cap pressure separately for each peat and crust region. Ground and fill share nodes. Each lift gains weight gradually during its placement.

The base is fixed in all directions. Each vertical side restrains normal displacement. Water pressure stays at its initial value at the original ground surface, the base and the far face. Ten ideal drains impose this same condition at x = 1, 3, …, 19 m and y = 1 m, between z = 0 and −6 m.

[Reproduce Tutorial 25](reproduce.md#embankment) · [Download the PLAXIS histories](benchmarks/data.zip) · [View the clay column](consolidation.md)
