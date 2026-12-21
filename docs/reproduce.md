# Reproduce the benchmarks

[Source code](https://github.com/j-machacek/numgeo-soft-soil/archive/refs/heads/main.zip) · [Solver data](benchmarks/data.zip) · [Setup drawings](benchmarks/systems.zip) · [Tutorial 25](benchmarks/tutorial25.zip)

## Archived results

Run from the repository root with Python 3.12.

```sh
python -m pip install numpy matplotlib
python benchmarks/evaluate.py --plots
```

The evaluator checks the archived numgeo, CalculiX and PLAXIS results and writes the figures to `runs/benchmarks`. Each SVG in `soiltest-plots.zip` has the same name as its input deck. The horizontal axis gives the fraction of the prescribed path completed.

## Solver runs

```sh
python tests/run.py
python benchmarks/evaluate.py --ccx /path/to/ccx --numgeo /path/to/numgeo --plots
```

Use a [CalculiX build linked with the UMAT](calculix.md) and a numgeo executable with Soft Soil. The two switches rerun seven CalculiX tests, their native counterparts, all 78 SoilTest paths and the clay column with 10, 20 and 40 layers. Five of the seven native counterparts are also SoilTest paths. The PLAXIS histories come from the 2026.1 export.

For [Abaqus/Standard](abaqus.md), run `run_abaqus_tests.bat` in an Abaqus command prompt. These two jobs await a licensed solver run.

## Embankment

```sh
python -m pip install meshio
python benchmarks/tutorial25.py runs/tutorial25 --numgeo /path/to/numgeo
python benchmarks/tutorial25.py runs/tutorial25 --viewer runs/viewer
```

The first command after installation runs the [Tutorial 25 input](benchmarks/tutorial25.zip) in a new directory. The second reads the results, checks the second lift thickness and the three [monitoring histories](benchmarks/tutorial25.csv), verifies all 692 saved states and draws 83 representative sections. For manual postprocessing, open `run-all-results.pvd` in ParaView and apply `Displacement` at scale 1.

The final step lasts **371,792.194358 seconds**, calculated from the last time in `ref3d.csv` minus the three construction days. Elapsed time excludes the one-second initialisation. The checker requires both solvers to end within 10⁻⁸ day of each other and verifies peak excess pressure across all 7,240 pressure nodes.

[Compare both programs at the same 70 times](benchmarks/tutorial25-times.csv). The four phase ends are recorded in both programs. Intermediate numgeo values are linearly interpolated where needed.

Use a numgeo build with **U10P10-SAT-STAB**. Both displacement and water pressure are quadratic. The four ground materials use two phases, with no retention law. PLAXIS uses *Ignore suction* with effective saturation equal to one. Its fill transmits water, while the numgeo example holds the original ground surface at zero excess pressure.

[Data dictionary, solver versions and source files](https://github.com/j-machacek/numgeo-soft-soil/tree/main/benchmarks)

### Slower construction

```sh
python benchmarks/tutorial25.py runs/matched --case Matched --numgeo /path/to/numgeo
python benchmarks/tutorial25.py runs/plain --case Plain --numgeo /path/to/numgeo
```

Both cases use a 30-day pause. Matched has ten drains. Plain uses the same mesh without prescribed drain pressures. The checker compares each printed settlement, toe movement and probe pressure with its corresponding history. It verifies all four phase times against the [PLAXIS records](benchmarks/tutorial25-stages.csv).
