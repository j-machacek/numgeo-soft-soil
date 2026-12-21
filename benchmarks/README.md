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

Each switch replaces that solver's stored output with a fresh run in temporary directories. Without switches the evaluator reads both archived outputs. Results and test summaries go to `runs/benchmarks`. Use `--plots --out docs/benchmarks` to regenerate the published SVG files and SoilTest explorer data. The field animation uses its own VTU run.

The plotting code reads the saved Tutorial 25 time history from `docs/benchmarks/tutorial25.csv` for the rapid embankment comparison. The schematic script uses only the Python standard library. It redraws the 16 benchmark diagrams, four index illustrations and the interactive specimen data from the archived histories. It also regenerates `docs/benchmarks/systems.zip`.

## Inside data.zip

| File | Meaning |
|---|---|
| paths.csv | 67 initial and 11 independent Soft Soil tests with increment and point counts |
| plaxis/*.json | PLAXIS SoilTest 2026.1 stress and strain paths, plus two 400-increment-per-stage hold controls. Entry zero is the initial state. |
| inp/*.inp | Native numgeo laboratory, hold and column decks. The first part of the test name denotes the material family. |
| numgeo/*/*.dat | Native print histories. The first column is the solver time. In the element tests every point has coordinates, stress, strain and the eight requested state variables. |
| calculix/*.dat | CalculiX 2.24 integration-point output, including stresses, strains and SDVs at all 16 points |
| ref2d.csv | PLAXIS 2D column. Phase 1 is the ramp, phase 2 the default hold, phase 3 an alternative hold to the end time of the 40-layer column. |
| ref3d.csv | PLAXIS 3D results for the two lifts with ten drains. The ground surface and toe displacements are in metres. The probe and maximum excess pressures are in kPa. |

Stress is in kPa, nodal positions and displacements in m, strain dimensionless. Normal stresses in compression are negative. The SoilTest PExcess sign is reversed for a positive pressure rise. Column and road times in the CSV files are in days. Convert print time with `(seconds - 1) / 86400` after the geostatic initialisation.

## Tutorial 25

The films, interactive section and numgeo curve use the same 73 states. The second lift follows the settled first lift through `*Model change, add, position=deformed`. The three input files, reference printouts and time history are in `docs/benchmarks/tutorial25.zip`.

```sh
python -m pip install meshio matplotlib
python benchmarks/tutorial25.py runs/tutorial25 --numgeo /path/to/numgeo
python benchmarks/tutorial25.py runs/tutorial25 --viewer runs/viewer
```

The first command after installation solves in a new directory. Omit `--numgeo` to check an existing calculation named `run`. The script checks the activated elements, the second lift thickness and the three monitoring points. It checks the pressure stop using all 1,166 pressure nodes in the ground. The optional viewer export writes `tutorial25.js` and 73 images in a `tutorial25` subdirectory. To regenerate the site assets, use `--viewer docs/benchmarks`.

## Provenance

The original numgeo documentation archive is `docs/benchmark/constitutive-models/assets/soft-soil-comparison.zip` in the numgeo manual, with SHA-256 `af38fc9a30e21da911b8c8f3535a52c20379f696898828d53dbf2af3f382552d`. It supplies the PLAXIS 2026.1 reference data. The road comparison uses only the drained construction sequence with one day per lift and a one-day pause. The new native output was calculated using the Windows CPU build of 20 December 2026, SHA-256 `7876eb47225c56d2fbb6bfb19ed1ea31f3fb9b6e51411cdc2d199b3b7170437c`. The linked CalculiX solver uses the Soft Soil UMAT in this repository. No new PLAXIS or Abaqus run is claimed.
