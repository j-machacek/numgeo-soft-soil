# Soft Soil comparison data

Jan Machaček · numgeo · 20 December 2026

The repository includes `docs/benchmarks/data.zip`, the seven CalculiX inputs in `examples/calculix` and `benchmarks/calculix` and two additional native inputs in `benchmarks/numgeo`. The archive is a subset of the numgeo Soft Soil manual data with new solver printouts. It contains no executable. The Tutorial 25 tetrahedral analysis is in a separate `tutorial25.zip`.

## Run from the repository root

```sh
python -m pip install numpy matplotlib
python benchmarks/evaluate.py --plots
python benchmarks/schematics.py
python benchmarks/evaluate.py --numgeo /path/to/numgeo --ccx /path/to/linked/ccx --plots
```

Each switch replaces that solver's stored output with a fresh run in temporary directories. Without switches the evaluator reads both archived outputs. Results and test summaries go to `runs/benchmarks`. Use `--plots --out docs/benchmarks` to regenerate the published SVG files and SoilTest explorer data. The field animation uses its own VTU run.

The plotting code reads the saved Tutorial 25 time history from `docs/benchmarks/tutorial25.csv` for the rapid embankment comparison. The schematic script uses only the Python standard library. It redraws the 16 benchmark diagrams, four index illustrations and the interactive specimen data from the archived histories. It also regenerates `docs/benchmarks/systems.zip`.

## Inside data.zip

| File | Meaning |
|---|---|
| paths.csv | 67 initial and 11 independent Soft Soil tests with increment and point counts |
| plaxis/*.json | PLAXIS SoilTest 2026.1 stress and strain paths, plus two 400-increment-per-stage hold controls. Entry zero is the initial state. |
| inp/*.inp | Native numgeo lab, hold, column and structured road decks. The first part of the test name denotes the material family. |
| numgeo/*/*.dat | Native print histories. The first column is the solver time. In the element tests every point has coordinates, stress, strain and the eight requested state variables. |
| calculix/*.dat | CalculiX 2.24 integration-point output, including stresses, strains and SDVs at all 16 points |
| ref2d.csv | PLAXIS 2D column. Phase 1 is the ramp, phase 2 the default hold, phase 3 an alternative hold to the end time of the 40-layer column. |
| histories.csv, ref3d.csv | numgeo structured brick and PLAXIS 3D monitoring histories. Cases plain, drained and matched mean no drains, rapid with drains and matched schedule with drains. |
| stage-comparison.csv | Paired phase endpoints and domain pressure maxima. Endpoints have solver-specific times. |

Stress is in kPa, nodal positions and displacements in m, strain dimensionless. Normal stresses in compression are negative. The SoilTest PExcess sign is reversed for a positive pressure rise. Column and road times in the CSV files are in days. Convert print time with `(seconds - 1) / 86400` after the geostatic initialisation.

## Field output

```sh
python -m pip install meshio
python benchmarks/road.py runs/rapid --numgeo /path/to/numgeo
```

The specified output directory must be new when solving. To evaluate an existing run, omit `--numgeo`. The script asks for field output at every increment. It checks all 900 ground pressure nodes, including 80 nodes along the ten ideal drains, and compares the 77 states against `docs/benchmarks/states.csv`. An alternative time grid requires a fresh time alignment.

Extract `docs/benchmarks/tutorial25.zip` separately for the **tetrahedral** FreeCAD case. Run `numgeo inp=run out=run ncpus=3` in that folder. This case has a different mesh and monitor node numbering. See its README for details.

## Provenance

The original numgeo documentation archive is `docs/benchmark/constitutive-models/assets/soft-soil-comparison.zip` in the numgeo manual, with SHA-256 `af38fc9a30e21da911b8c8f3535a52c20379f696898828d53dbf2af3f382552d`. It supplies the PLAXIS 2026.1 reference data and structured road histories. The new native output was calculated using the Windows CPU build of 20 December 2026, SHA-256 `7876eb47225c56d2fbb6bfb19ed1ea31f3fb9b6e51411cdc2d199b3b7170437c`. The linked CalculiX solver uses the Soft Soil UMAT in this repository. No new PLAXIS or Abaqus run is claimed.
