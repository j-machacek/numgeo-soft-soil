# Consolidation of a clay column

A 20 kPa surcharge acts on a 2 m layer of saturated clay. The load increases linearly over 0.1 day and then remains constant. Only the top surface drains.

<figure class="ng-system">
<a href="benchmarks/column-system.svg" title="Open the full drawing"><img src="benchmarks/column-system.svg" alt="One metre wide and two metres high. The saturated clay drains at the top only. Side rollers prevent lateral strain. Pressure profiles and surcharge ramp are shown at right."></a>
<figcaption>A measures surface settlement. B measures the rise in pore water pressure above the initial 20 kPa at the base.</figcaption>
</figure>

## Settlement and excess pore pressure

At day **17.795** surface settlement reaches **142.16 mm** in numgeo and **139.90 mm** in PLAXIS 2D. The difference is 2.26 mm (1.62%). Excess pore pressures at the base agree within 0.001 kPa.

[![Settlement at A and excess pressure at B for the 40-layer numgeo mesh and PLAXIS 2D.](benchmarks/column.svg)](benchmarks/column.svg)

Refining the numgeo mesh from 10 to 40 layers changes the settlement at the 1 kPa pressure limit by 0.008 mm and the time to reach that limit by 0.26 day.

<details class="ng-details" markdown="1">
<summary>Initial conditions, conductivity and water properties</summary>

The column starts from a geostatic effective vertical pressure of 16 kPa and a water pressure of 20 kPa at the base. Both decrease linearly to zero at the surface. The initial void ratio is 1. Horizontal movement is prevented throughout the column. Its base is fixed vertically and impermeable. Only the top drains.

Use the [clay parameters](validation.md#material-sets). The conductivity follows **k(e) = 0.04752 × 10<sup>(e−1)/0.2</sup> m/day** over the range sampled in the test. The numgeo input expresses time in seconds. Water has specific weight 10 kN/m³ and bulk modulus 2.2 × 10⁶ kPa.

</details>

[Solver data](benchmarks/data.zip) · [Reproduction steps](reproduce.md)
