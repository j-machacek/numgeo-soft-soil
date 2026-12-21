# Road embankment on peat and clay

Construction takes three days, with one day for each 2 m lift and a one-day pause between lifts. Ten vertical drains penetrate the peat and clay. At the start of the second lift the centreline has settled 560 mm in numgeo. The second lift follows the settled surface using `*Model change, add, position=deformed`.

<figure class="ng-system">
<a href="benchmarks/road-section.svg" title="Open the full drawing"><img src="benchmarks/road-section.svg" alt="Two 2 m lifts over 3 m of peat, 3 m of clay and 4 m of sand. Ten 6 m drains at 2 m spacing. Locations A, B and C measure settlement, horizontal movement and pressure."></a>
<figcaption>Section through the centreline and right slope. Soft Soil describes the peat and clay. The fill and sand use Hardening Soil with Mohr–Coulomb shear.</figcaption>
</figure>

[Solver input](benchmarks/tutorial25.zip) · [692 numgeo states](benchmarks/tutorial25.csv) · [PLAXIS data](benchmarks/data.zip) · [Reproduction steps](reproduce.md#embankment)

## Comparison with PLAXIS 3D

Both numgeo and [PLAXIS 3D Tutorial 06](https://bentleysystems.service-now.com/community?id=kb_article&sysparm_article=KB0108018) run to **day 7.303**, after 4.303 days under the full load.

<figure class="ng-system">
<a href="benchmarks/tutorial25-settlement.svg" title="Open the settlement plot"><img src="benchmarks/tutorial25-settlement.svg" alt="At day 3, centre settlement reaches 816.8 mm in numgeo and 815.4 mm in PLAXIS 3D. At day 7.303, the respective values are 1,040.7 and 1,025.3 mm."></a>
<figcaption>Centre settlement at A, positive downwards. Shading marks placement of the two lifts. All four labelled values are recorded solver states.</figcaption>
</figure>

At the end of filling on day 3, centre settlement reaches **816.79 mm in numgeo** and **815.45 mm in PLAXIS 3D**. The difference is 1.34 mm (0.16%). During the final hold, the centre settles another 229.4 mm in numgeo and 209.9 mm in PLAXIS. At day 7.303, the settlements differ by 20.86 mm (2.03%).

<figure class="ng-system">
<a href="benchmarks/tutorial25-plaxis.svg" title="Open the full plot"><img src="benchmarks/tutorial25-plaxis.svg" alt="Horizontal toe movement at B and excess pore pressure at C in numgeo and PLAXIS 3D."></a>
<figcaption>The line follows all 692 saved numgeo states. Diamonds sample the 70 PLAXIS states. Shading marks placement of the two lifts.</figcaption>
</figure>

At the end of the one-day pause the toe has moved **78.0 mm** in numgeo and **66.8 mm** in PLAXIS. By day 7.303 the movements are **180.2 mm** and **175.8 mm**, respectively. These readings describe the ground surface. At a depth of 2 m below B, numgeo predicts 129.2 mm and PLAXIS predicts 111.7 mm.

The final excess pressure at C is 0.69 kPa in numgeo and 0.77 kPa in PLAXIS. The largest absolute excess pressure in the ground is 0.88 kPa and 0.97 kPa, respectively.

| Reported quantity | Location and sign |
|---|---|
| **A** · Centre settlement | −uᶻ at the original ground surface (0, 0, 0), positive down |
| **B** · Toe movement | uₓ at (20, 0, 0), positive outwards |
| **C** · Probe pressure | Water pressure at (0.7, 0, −3) minus the initial 20 kPa. The closest PLAXIS point is at x ≈ 0.682 m. |

## Tutorial 25 in numgeo-FreeCAD

<video controls playsinline muted preload="none" style="width:100%;height:auto" poster="benchmarks/tutorial25-mesh.png" aria-label="Tutorial 25. Two lifts placed on soft ground at true scale, followed by pore pressure dissipation.">
<source src="benchmarks/tutorial25.mp4" type="video/mp4">
<a href="benchmarks/tutorial25.mp4">Watch the 33-second animation</a>
</video>

The replay shows settlement and excess pore pressure at **1× displacement**. The section below covers the first 28 m. White lines show the projected drains.

<div class="ng-panel" id="ng-road">
<img id="ng-field" width="1320" height="836" src="benchmarks/tutorial25/61.webp" alt="Day 3. Two lifts on the settled foundation at 1× displacement. The section shows excess pore pressure in the upper soil layers and the ten projected drains.">
<div class="ng-road-top"><strong id="ng-day">Day 3.000 · Second lift</strong><button type="button" id="ng-play" hidden>Play</button></div>
<input id="ng-state" type="range" min="0" max="82" step="1" value="61" aria-label="Accepted numgeo state" hidden>
<div class="ng-stage" hidden><button data-frame="0">Initial</button><button data-frame="20">Lift 1 ends</button><button data-frame="40">Pause</button><button data-frame="41">Lift 2 starts</button><button data-frame="61">Lift 2 ends</button><button data-frame="82">Final</button></div>
<div class="ng-readouts"><span>A · numgeo<strong id="ng-settle">816.8 mm</strong></span><span>A · PLAXIS 3D<strong id="ng-road-ref">815.4 mm</strong></span><span>B · Toe movement<strong id="ng-toe">142.9 mm</strong></span><span>C · Probe excess<strong id="ng-probe">29.18 kPa</strong></span><span>Peak |excess|<strong id="ng-max">34.29 kPa</strong></span></div>
</div>

The slider shows 83 selected states, including both lift completions and the first increment of the second lift. The values at A compare settlement at the same time. The ≈ symbol marks linear interpolation between PLAXIS samples. Other readings are from numgeo. The maximum covers 7,240 pressure nodes.

## Model and boundary conditions

<figure class="ng-system">
<a href="benchmarks/road-boundaries.svg" title="Open the full drawing"><img src="benchmarks/road-boundaries.svg" alt="Plan of a 2 m wide strip. Ten drains are at mid-width. The monitoring points are on the front face. The section shows the hydraulic boundaries, side rollers and fixed base."></a>
<figcaption>The plan separates the measurement plane from the drain row. The lower drawing shows the full 60 m domain.</figcaption>
</figure>

The 60 m × 2 m strip contains 3,957 coupled ground tetrahedra and 417 fill tetrahedra with a total of 7,937 nodes.

| Region | Elevation (m) | Mechanical response |
|---|---|---|
| Fill | 0 to +4 | Hardening Soil with Mohr–Coulomb shear, activated in two lifts |
| Peat | 0 to −3 | Soft Soil, λ∗ = 0.15, κ∗ = 0.03 |
| Clay | −3 to −6 | Soft Soil, λ∗ = 0.05, κ∗ = 0.01 |
| Sand | −6 to −10 | Hardening Soil with Mohr–Coulomb shear |

The ground uses **U10P10-STAB** elements. Quadratic interpolation allows pressure to rise between neighbouring drains even when both ends of a tetrahedron edge have zero excess pressure. The ten drains constrain 130 pressure nodes. A Brooks–Corey retention curve with an air-entry pressure of 1,000 kPa keeps the calculation on the saturated branch. This is a numerical setting.

The first three days use 432 s increments (0.005 day). The last hold starts with 1,728 s and allows increments up to 4,320 s. The duration follows the last PLAXIS record.

The water table is 1 m below grade. Ground and fill share nodes. The self-weight of each lift increases linearly over one day.

The base is fixed in all directions. Each vertical side restrains normal displacement. Water pressure stays at its initial value at the original ground surface, the base and the far face. Ten ideal drains impose this same condition at x = 1, 3, …, 19 m and y = 1 m, between z = 0 and −6 m.

PLAXIS allows water to drain through the embankment. The numgeo model uses a single-phase fill and fixes the pressure increment at the original ground surface. Above the water table, numgeo represents the dry unit weight of the top metre with a separate crust material.

[Construction schedule](benchmarks/tutorial25-stages.svg) · [Download the replay](benchmarks/tutorial25.mp4)
