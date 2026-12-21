# Consolidation and creep

A 20 kPa surcharge acts on a **2 m saturated clay layer**. Water can leave only through the top. How much does the surface move while the pressure at the base falls?

<figure class="ng-system">
<a href="benchmarks/column-system.svg" title="Open the full drawing"><img src="benchmarks/column-system.svg" alt="One metre wide and two metres high. The saturated clay drains at the top only. Side rollers prevent lateral strain. Pressure profiles and surcharge ramp are shown at right."></a>
<figcaption>A measures surface settlement. B measures the rise in pore water pressure above the initial 20 kPa at the base.</figcaption>
</figure>

## Two metres of saturated clay

The surcharge reaches its full value in 0.1 day. At **day 17.795**, numgeo predicts **142.16 mm** of settlement and PLAXIS 2D predicts **139.90 mm**. The following curves compare the whole drainage process.

![Settlement increases as pressure at the base declines during consolidation of the two-metre column.](benchmarks/column.svg)

The line uses the 40-layer numgeo solution. Markers sample PLAXIS 2D 2026.1 at its accepted times. Compare the surface settlement and the excess pressure at the base together. An apparent agreement in the final displacement can conceal a difference in drainage rate.

<details class="ng-details" markdown="1">
<summary>Initial conditions, conductivity and water properties</summary>

The column starts from a geostatic effective vertical pressure of 16 kPa and a water pressure of 20 kPa at the base. Both decrease linearly to zero at the surface. The initial void ratio is 1. Horizontal movement is prevented throughout the column. Its base is fixed vertically and impermeable. Only the top drains.

Use the [clay parameters](validation.md#material-sets). Ramp a 20 kPa surcharge over the first 0.1 day. Maintain the load while the excess pore pressure dissipates. The conductivity follows **k(e) = 0.04752 × 10<sup>(e−1)/0.2</sup> m/day** over the range sampled in the test. The numgeo input expresses time in seconds. Water has specific weight 10 kN/m³ and bulk modulus 2.2 × 10⁶ kPa.

</details>

## Mesh and stopping time

Increasing the numgeo mesh from 10 to 40 layers changes the final settlement by **0.008 mm** and the stopping time by **0.26 day**. Comparing the finest mesh with PLAXIS at the same time gives **2.26 mm** more settlement in numgeo, or 1.62%. The base excess pressures agree within 0.001 kPa.

The threshold is 1 kPa maximum absolute excess pressure. Adaptive time increments can overshoot it. The PLAXIS export contains two alternative holds that start from the same loaded state. The figure uses `Phase_1` followed by `Phase_3` in `ref2d.csv` for the matched-time comparison. `Phase_2` records the default stopping run. Concatenating the two holds would count the consolidation stage twice.

## Drained hold at fixed stress

Would the same clay keep compressing if there were no excess water pressure to dissipate? This separate element test holds the effective stress constant after day one.

<figure class="ng-system">
<a href="benchmarks/hold-system.svg" title="Open the full drawing"><img src="benchmarks/hold-system.svg" alt="Confined clay at zero excess pressure. Load from 100 to 120 kPa during day one. Hold to day 100 and check for additional strain."></a>
<figcaption>The last 90 days isolate creep at constant effective stress. The three stages have different durations.</figcaption>
</figure>

Start with vertical effective compression 100 kPa, lateral effective compression 57.73817 kPa and zero excess pressure. Hold lateral strain at zero. Raise the vertical pressure to 120 kPa during day 1 and keep it there until day 100. The y axis is vertical and each of the three stages uses 400 increments. The static numgeo time coordinate here is in days.

![Drained axial strain of numgeo Soft Soil and PLAXIS Soft Soil stays constant after the first days. A separate PLAXIS Soft Soil Creep simulation continues to compress.](benchmarks/hold.svg)

From day 10 to day 100, both Soft Soil calculations stay at approximately **0.91% compression**. The separate PLAXIS **Soft Soil Creep** calculation, with an illustrative modified creep index of 0.002, adds **4.76 mm per metre** over those 90 days. The present UMAT has no creep parameter.

[Download the inputs and reference histories](benchmarks/data.zip) · [Reproduce the column and hold](reproduce.md) · [Continue to the road embankment](embankment.md)
