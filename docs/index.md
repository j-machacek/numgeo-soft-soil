---
hide:
  - navigation
  - toc
---

<div class="ng-intro">
<div>
<div class="eyebrow">numgeo · Constitutive models</div>
<h1>Soft Soil</h1>
<p class="lead">How much will a road settle after the last lift of fill? In this example the ground settles another <strong>99 mm</strong> as water drains from the peat and clay.</p>
<p>Explore the numgeo model or use the open-source UMAT in Abaqus/Standard and CalculiX.</p>
<div class="links">
<a class="md-button md-button--primary" href="embankment.html">Explore the embankment</a>
<a class="md-button" href="material.html">Set up the UMAT</a>
</div>
</div>
<figure class="ng-hero">
<a href="benchmarks/soft-soil.mp4" aria-label="Watch the 23-second Soft Soil announcement"><img src="benchmarks/tutorial25-mesh.png" width="1520" height="666" alt="The full Tutorial 25 mesh. Two lifts of fill over peat, clay and sand in a 60 m by 2 m strip."></a>
<figcaption><a class="ng-film" href="benchmarks/soft-soil.mp4">▶ Watch the 23-second film</a> · <a href="embankment.html#tutorial-25-in-numgeo-freecad">Tutorial 25 in numgeo-FreeCAD</a></figcaption>
</figure>
</div>

## Which comparison do you want to see?

<div class="ng-cards">
<a href="validation.html"><img src="benchmarks/thumb-soiltest.svg" alt="Triaxial specimen under pressure"><span>PLAXIS SoilTest</span><strong>78 simulations</strong>Change the loading path and watch the specimen deform alongside the stress history.</a>
<a href="consolidation.html"><img src="benchmarks/thumb-column.svg" alt="A loaded clay layer with surface drainage"><span>PLAXIS 2D</span><strong>Clay column</strong>Follow settlement at the surface and excess water pressure at the sealed base.</a>
<a href="embankment.html"><img src="benchmarks/thumb-road.svg" alt="Two lifts and ten drains over peat and clay"><span>PLAXIS 3D</span><strong>Road embankment</strong>Compare construction with and without drains and see where the toe movements differ.</a>
<a href="verification.html"><img src="benchmarks/thumb-solvers.svg" alt="Two stacked elements and one full brick"><span>CalculiX and numgeo</span><strong>7 UMAT tests</strong>Compare stress and cap pressure in the two finite-element meshes.</a>
</div>

[Download the 16 setup drawings](benchmarks/systems.zip){ .md-button } [Check the result files](reproduce.md){ .md-button }

## Where do the calculations agree?

The largest stress-component difference between **CalculiX and native numgeo** was **0.00703 kPa**. Across the 78 native numgeo comparisons with PLAXIS SoilTest, the largest scaled stress difference was **1.488%**.

The two boundary-value problems test different aspects of the coupled response. At day 17.795, surface settlements in the column differ by **2.26 mm**. In the rapid embankment case the Tutorial 25 and PLAXIS centre settlements differ by **13 mm** at their respective stops. The horizontal movements at the toe differ by **40 mm**. See the [time histories and mesh comparison](embankment.md#tutorial-25-in-numgeo-freecad) before using the settlement result to judge lateral movement.

## Use the model

1. Read the [numgeo theory](theory.md) and enter the [eight constants and eight state variables](material.md).
2. Choose [Abaqus/Standard](abaqus.md) or [CalculiX](calculix.md). The Abaqus tests await a licensed solver run.
3. [Reproduce the benchmarks](reproduce.md) or [download the archived data](benchmarks/data.zip).

The UMAT updates effective stress in small strain. The host solver handles water flow and construction stages. Soft Soil is rate independent. The [drained hold](consolidation.md#drained-hold-at-fixed-stress) separates primary consolidation from creep. These comparisons test the software. Site predictions require calibrated parameters and observations.

The software, examples and documentation are provided “as is” without warranty. Independently verify all inputs and results before engineering use.

[Jan Machaček](mailto:jan-machacek@outlook.com) · [numgeo](https://www.numgeo.de/) · [BSD 3-Clause license](https://github.com/j-machacek/numgeo-soft-soil/blob/main/LICENSE) · [Related Hardening Soil model](https://j-machacek.github.io/numgeo-hardening-soil-bricks/)
