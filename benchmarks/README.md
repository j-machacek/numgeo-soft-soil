# Soft Soil comparison data

Jan Machaček · numgeo · 21 December 2026

The repository includes `docs/benchmarks/data.zip`, the seven CalculiX inputs in `examples/calculix` and `benchmarks/calculix` and two additional native inputs in `benchmarks/numgeo`. The archive is a subset of the numgeo Soft Soil manual data with new solver printouts. It contains no executable. The Tutorial 25 tetrahedral analysis is in a separate `tutorial25.zip`.

## Run from the repository root

```sh
python -m pip install numpy matplotlib
python benchmarks/evaluate.py --plots
python benchmarks/schematics.py
python benchmarks/evaluate.py --numgeo /path/to/numgeo --ccx /path/to/linked/ccx --plots
```

Each switch replaces that solver's stored output with a fresh run in temporary directories. Without switches the evaluator reads both archived outputs. Results and test summaries go to `runs/benchmarks`. Use `--plots --out docs/benchmarks` to regenerate the published SVG files and the 78 static figures in `soiltest-plots.zip`. The field animation uses its own VTU run.

The plotting code reads the saved Tutorial 25 time history from `docs/benchmarks/tutorial25.csv` for the rapid embankment comparison. The schematic script uses only the Python standard library. It redraws the 15 benchmark diagrams and four index illustrations from the archived histories. It also regenerates `docs/benchmarks/systems.zip`.

## Inside data.zip

| File | Meaning |
|---|---|
| paths.csv | 67 initial and 11 independent Soft Soil tests with increment and point counts |
| plaxis/*.json | PLAXIS SoilTest 2026.1 stress and strain paths. Entry zero is the initial state. |
| inp/*.inp | Native numgeo laboratory and column decks. The first part of the test name denotes the material family. |
| numgeo/*/*.dat | Native print histories. The first column is the solver time. In the element tests every point has coordinates, stress, strain and the eight requested state variables. |
| calculix/*.dat | CalculiX 2.24 integration-point output, including stresses, strains and SDVs at all 16 points |
| ref2d.csv | PLAXIS 2D column. Phase 1 is the ramp, phase 2 the default hold, phase 3 an alternative hold to the end time of the 40-layer column. |
| ref3d.csv | PLAXIS 3D results for the two lifts with ten drains. The ground surface and toe displacements are in metres. The probe and maximum excess pressures are in kPa. |

Stress is in kPa, nodal positions and displacements in m, strain dimensionless. Normal stresses in compression are negative. The SoilTest PExcess sign is reversed for a positive pressure rise. Column and road times in the CSV files are in days. Convert print time with `(seconds - 1) / 86400` after the geostatic initialisation.

## Tutorial 25

The U10P10-STAB ground elements carry displacement and pressure at ten nodes. This lets pressure vary between adjacent drains. The numgeo input uses a Brooks–Corey air-entry pressure of 1,000 kPa to keep the ground saturated. The checker bounds the suction throughout each quadratic tetrahedron at every saved state. The largest bound is below 0.004 kPa.

PLAXIS 3D Tutorial 06 assigns the USDA Clay class to peat and clay and enables *Ignore suction*. Effective saturation is 1 throughout the ground at each of the four phase ends. The 1,000 kPa setting belongs to numgeo. PLAXIS allows flow through the fill. The numgeo example fixes excess pressure at zero on the original ground surface and uses dry fill. At day 3 the largest absolute PLAXIS pressure increment on that surface is 0.235 kPa.

`tutorial25-times.csv` pairs each PLAXIS time with the numgeo response. The sample column identifies linear interpolation between recorded states. All four phase ends use recorded values in both programs. `tutorial25-toe.csv` gives outward movement along x = 20 m, y = 0 m at the same four phase ends. Both fields use quadratic tetrahedral shape functions at the original coordinates.

The embankment replay, section and numgeo curve use the same 692-state calculation. The second lift follows the settled first lift through `*Model change, add, position=deformed`. The three input files, reference printouts and time history are in `docs/benchmarks/tutorial25.zip`.

The last of the 70 PLAXIS 3D records in `ref3d.csv` sets the common end time of 7.30315039766138 days. The two lifts and the pause take three days. The final numgeo step therefore runs for (7.30315039766138 − 3) × 86,400 = 371,792.194358 seconds. The last step runs to this time irrespective of pressure. The first three days use 432 s increments. The final hold starts with 1,728 s and allows up to 4,320 s per increment.

The day 1, 2, 3 and final comparisons use recorded states from both solvers. Percentages use the PLAXIS reading as the denominator. The viewer marks interpolated PLAXIS settlements with ≈ and leaves times before the first reading unreported.

```sh
python -m pip install meshio matplotlib
python benchmarks/tutorial25.py runs/tutorial25 --numgeo /path/to/numgeo
python benchmarks/tutorial25.py runs/tutorial25 --viewer runs/viewer
```

The first command after installation solves in a new directory. Omit `--numgeo` to check an existing calculation named `run`. The script checks the activated elements, second lift thickness, three monitoring points and maximum excess pressure across all 7,240 pressure nodes in the ground. It verifies that the final time matches the PLAXIS record within 10⁻⁸ day. The optional viewer export writes `tutorial25.js` and 83 selected images in a `tutorial25` subdirectory. To regenerate the site assets, use `--viewer docs/benchmarks`.

## Provenance

The original numgeo documentation archive is `docs/benchmark/constitutive-models/assets/soft-soil-comparison.zip` in the numgeo manual, with SHA-256 `af38fc9a30e21da911b8c8f3535a52c20379f696898828d53dbf2af3f382552d`. It supplies the PLAXIS 2026.1 reference data. The road comparison uses only the drained construction sequence with one day per lift and a one-day pause. The new native output was calculated using the Windows CPU build of 20 December 2026, SHA-256 `7876eb47225c56d2fbb6bfb19ed1ea31f3fb9b6e51411cdc2d199b3b7170437c`. The linked CalculiX solver uses the Soft Soil UMAT in this repository. No new PLAXIS or Abaqus run is claimed.
