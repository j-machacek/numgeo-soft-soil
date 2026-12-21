# Road embankment on peat and clay

Two lifts of fill raise a **4 m embankment**. Compare the movement at the centreline and toe, then see how ten vertical drains change the time needed for consolidation.

<figure class="ng-system">
<a href="benchmarks/road-section.svg" title="Open the full drawing"><img src="benchmarks/road-section.svg" alt="Two 2 m lifts over 3 m of peat, 3 m of clay and 4 m of sand. Ten 6 m drains at 2 m spacing. Locations A, B and C measure settlement, horizontal movement and pressure."></a>
<figcaption>Section through the centreline and right slope. Soft Soil describes the peat and clay. The fill and sand use Hardening Soil with Mohr–Coulomb shear.</figcaption>
</figure>

[Watch the 23-second film](benchmarks/soft-soil.mp4) · [Tutorial 25 results](#tutorial-25-in-numgeo-freecad) · [Inspect the 77 states](#follow-the-structured-brick-calculation) · [Compare the schedules](#construction-schedules)

## Monitoring points

| Reported quantity | Location and sign |
|---|---|
| **A** · Centre settlement | −uᶻ at the original ground surface (0, 0, 0), positive down |
| **B** · Toe movement | uₓ at (20, 0, 0), positive outwards |
| **C** · Probe pressure | Water pressure at (0.7, 0, −3) minus the initial 20 kPa. The closest PLAXIS point is at x ≈ 0.682 m. |
| Stop | Maximum absolute excess over the ground falls to 1 kPa or less at an accepted increment |

## Geometry and construction

<figure class="ng-system">
<a href="benchmarks/road-boundaries.svg" title="Open the full drawing"><img src="benchmarks/road-boundaries.svg" alt="Plan of a 2 m wide strip. Ten drains are at mid-width. The monitoring points are on the front face. The section shows the hydraulic boundaries, side rollers and fixed base."></a>
<figcaption>The plan separates the measurement plane from the drain row. The lower drawing shows the full 60 m domain.</figcaption>
</figure>

On each vertical face the displacement normal to the face is fixed. The base is fixed in all directions. Water pressure stays at its initial value at the original ground surface, the base and the far face. In the two cases with drains this also holds on each drain.

<details class="ng-details" markdown="1">
<summary>Layer parameters, elements and drain coordinates</summary>

The reference is [PLAXIS 3D Tutorial 06, construction of a road embankment](https://bentleysystems.service-now.com/community?id=kb_article&sysparm_article=KB0108018), with archived PLAXIS 3D 2026.1 results and an additional matched schedule. The structured numgeo model covers a 60 m × 2 m strip of the symmetrical half-embankment.

| Region | Elevation (m) | Mechanical response |
|---|---|---|
| Fill | 0 to +4 | Hardening Soil with Mohr–Coulomb shear, activated in two lifts |
| Peat | 0 to −3 | Soft Soil, λ∗ = 0.15, κ∗ = 0.03, pre-overburden pressure 5 kPa |
| Clay | −3 to −6 | Soft Soil, λ∗ = 0.05, κ∗ = 0.01 |
| Sand | −6 to −10 | Hardening Soil with Mohr–Coulomb shear |

The water table is 1 m below grade. The crust above it approximates the excess-pressure response without unsaturated retention. The ground uses 522 coupled U20P8-SAT bricks. The two lifts add 84 U20-SOLID-RED bricks each. Each lift is activated and its self-weight increases during construction. Ground and fill share nodes without an interface slip law. Vertical side faces restrain normal displacement. The base fixes all translations.

Ideal drains maintain initial water pressure at x = 1, 3, …, 19 m and y = 1 m, between z = 0 and −6 m. They remain open during all four stages of a drained schedule.

</details>

## Tutorial 25 in numgeo-FreeCAD

In the **rapid case** each lift takes one day, with a one-day break between lifts. By day 3 the centre has settled **939 mm**. A further **99 mm** follows while the excess pore pressure dissipates.

<video controls playsinline muted preload="none" style="width:100%;height:auto" poster="benchmarks/tutorial25-mesh.png" aria-label="Tutorial 25. Mesh, settlement during staged construction and excess pore pressure during the final hold.">
<source src="benchmarks/tutorial25.mp4" type="video/mp4">
<a href="benchmarks/tutorial25.mp4">Download the 33-second animation</a>
</video>

The rapid schedule adds 267 tetrahedra in the first lift and 150 in the second to 3,957 ground elements. The completed mesh has **4,374 quadratic tetrahedra and 7,937 nodes**. The detailed replay above interpolates between the 73 saved numgeo states. The first sequence shows settlement and the second shows excess pore pressure during the final hold.

The [announcement film](benchmarks/soft-soil.mp4) shows the section at **1× displacement**. At the start of the second lift, its shared nodes have already settled with the first lift. The new nodes start at their design positions. This placement produces the bend visible at the join.

<figure class="ng-system">
<a href="benchmarks/road-mesh-comparison.svg" title="Open the full plot"><img src="benchmarks/road-mesh-comparison.svg" alt="Settlement at A and horizontal movement at B in Tutorial 25, the structured mesh and PLAXIS 3D during rapid construction."></a>
<figcaption>Same two lifts, different meshes. The shaded intervals show when fill is placed. Each history ends at its own pressure stop.</figcaption>
</figure>

At their respective stopping times, centre settlement reaches **1,038 mm** in Tutorial 25, **1,044 mm** with structured bricks and **1,025 mm** in PLAXIS 3D. The two numgeo meshes predict toe movements on opposite sides of the PLAXIS result. The meshes, initial stresses and representation of the crust differ. Agreement in end settlement alone is insufficient to establish mesh convergence.

[Download the Tutorial 25 solver model](benchmarks/tutorial25.zip){ .md-button } [73-state history](benchmarks/tutorial25.csv){ .md-button } [Detailed replay · 33 s](benchmarks/tutorial25.mp4){ .md-button }

## Follow the structured brick calculation

This separate case uses one day per lift and a one-day break. Move the slider to inspect any of the 77 accepted numgeo states. The white lines are the ten drains. Red and yellow locate excess pressure between them. The fill is brown. The mesh follows the calculated displacement at true scale.

<div class="ng-panel" id="ng-road">
<img id="ng-field" width="1080" height="715" src="benchmarks/states/55.webp" alt="Deformed ground through the drain plane after the second lift. Ten drains cross peat and clay above the sand.">
<div class="ng-road-top"><strong id="ng-day">Day 3.000 · Second lift</strong><button type="button" id="ng-play" hidden>Play</button></div>
<input id="ng-state" type="range" min="0" max="76" step="1" value="55" aria-label="Accepted numgeo state" hidden>
<div class="ng-stage" hidden><button data-frame="0">Initial</button><button data-frame="19">Lift 1</button><button data-frame="31">Pause</button><button data-frame="55">Lift 2</button><button data-frame="76">Final</button></div>
<div class="ng-readouts"><span>A · Settlement<strong id="ng-settle">877.6 mm</strong></span><span>B · Toe movement<strong id="ng-toe">171.5 mm</strong></span><span>C · Probe excess<strong id="ng-probe">25.73 kPa</strong></span><span>Peak |excess|<strong id="ng-max">33.47 kPa</strong></span></div>
</div>

[Download the 77 states as CSV](benchmarks/states.csv) · [Input decks and solver histories](benchmarks/data.zip)

The cut is through the drain plane at y = 1 m and shows the first 24 m of the 60 m domain. The mesh uses corner displacements and corner pore pressures with interpolation across each visible face. Readouts use points A, B and C on the front face. The peak considers the entire ground. At day 6.003 the probe already reads 0.922 kPa while the domain still reaches 1.316 kPa. The calculation correctly continues.

## Construction schedules

<figure class="ng-system">
<a href="benchmarks/road-schedules.svg" title="Open the full drawing"><img src="benchmarks/road-schedules.svg" alt="Three schedules. The two slow cases share construction times. The filled circle marks the numgeo stop and the open diamond the PLAXIS stop."></a>
<figcaption>The numbers at left are the duration of lift 1, the pause and lift 2 in days. Each bar starts on day zero.</figcaption>
</figure>

For the **same 2 / 30 / 1 day schedule**, the waiting time after the last lift falls from **23.28 to 3.38 days** in numgeo when the drains are added. PLAXIS 3D gives **23.67 and 4.54 days**. Each solver stops when the maximum absolute excess pressure in the ground first falls to 1 kPa or less.

The brown curves below show the structured numgeo solution. Diamonds mark PLAXIS results at their own times. Shading indicates the two self-weight ramps.

## Rapid construction with drains

![One-day lifts with a one-day pause. Settlement, toe movement and excess pore pressure for both solvers.](benchmarks/drained.svg)

At the end of filling on day 3, centre settlement is **878 mm** in the structured numgeo model and **815 mm** in PLAXIS. The gap narrows from **62 mm** to **19 mm** as the ground consolidates. The two runs reach the pressure threshold at different times.

## Without drains

![Two days for the first lift, a 30-day pause and a one-day second lift without drains.](benchmarks/plain.svg)

The pause allows most of the first pressure increase to dissipate. The second lift raises the numgeo probe pressure to 32.65 kPa. Without the drains, reaching the 1 kPa domain limit then takes a further 23.28 days.

## With drains on the same schedule

![Matched 2, 30 and 1 day schedule with ten drains.](benchmarks/matched.svg)

Holding the construction times fixed isolates the effect of the ideal drains within each model. In numgeo the stop moves from day 56.276 to day 36.375. The stop in PLAXIS moves from day 56.667 to day 37.537. These times depend on the assumed drain efficiency, permeability, mesh and step size.

## Where do the predictions differ?

Across the three schedules the structured numgeo model predicts **1.8–2.3%** more settlement and **12–33%** more outward toe movement than PLAXIS at the respective pressure stops.

**The horizontal displacement discrepancy remains unresolved.** A user checking movement next to an existing structure should inspect the toe histories directly. These runs combine Soft Soil in the foundation with Hardening Soil, hydraulic flow, different meshes and staged activation. They cannot isolate the cause of the toe offset. The two [mesh solutions](embankment.md#tutorial-25-in-numgeo-freecad) illustrate the sensitivity of the toe response. The [SoilTest suite](validation.md) isolates the constitutive law.

The schedule plots use the archived structured histories. The interactive section uses a fresh brick calculation with field output at every increment. Its final toe displacement is 197.526 mm versus 197.529 mm in the archive. Both print 1,044.07 mm centre settlement. The announcement uses the separate tetrahedral calculation above. [Reproduction details](reproduce.md#embankment).
