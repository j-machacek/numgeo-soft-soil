# Reproduce the benchmarks

The published figures compare solver output at accepted increments. All reference stresses, comparison histories, material inputs and the analysis scripts are available for inspection. You can check the numbers without an Abaqus or PLAXIS installation.

[Get the repository](https://github.com/j-machacek/numgeo-soft-soil/archive/refs/heads/main.zip){ .md-button .md-button--primary } [Raw data](benchmarks/data.zip){ .md-button } [Tutorial 25 model](benchmarks/tutorial25.zip){ .md-button }

## Check the archived runs

From the repository root with Python 3.12, run

```sh
python -m pip install numpy matplotlib
python benchmarks/evaluate.py --plots
```

The evaluator writes test summaries and figures to `runs/benchmarks`. Omit `--plots` to check the data using NumPy alone. The plots overlay the physical quantities from each solver.

The solver-independent checks reject missing increments, unexpected point counts, non-finite element output and unmatched loading increments. The test compares each stored integration point, then computes means for plotting. The code checks that the returned native stresses remain within the cap and the Mohr–Coulomb and tension limits, allowing 0.002 kPa for printed precision.

| Check | Regression limit used here |
|---|---|
| Six prescribed-deformation cases | Peak absolute stress component and cap difference below 0.001 kPa |
| Triaxial test with pressure on the sides | Same quantities below 0.01 kPa |
| PLAXIS SoilTest | Scaled peak below 2% on each path |
| Undrained SoilTest | Peak pressure difference below 1 kPa and lateral total-pressure residual below 0.2 kPa |
| Drained hold | Less than 10⁻⁶ percentage points of additional compression between days 10 and 100 |
| 2D column | Pressure at the base at most 1 kPa at the stop and 142–143 mm surface settlement in the three native runs |
| Road | Monitor data agree with the archived stage table. Each reported stop satisfies the 1 kPa domain limit. |

These thresholds serve as regression checks on the supplied data. Use the actual discrepancy appropriate to the engineering quantity of interest. For example, inspect horizontal displacement separately when assessing an embankment next to an existing foundation.

## System drawings and specimen deformation

[Download the 16 vector drawings](benchmarks/systems.zip) or regenerate them and the [interactive specimen](validation.md#explore-every-path) using Python’s standard library.

```sh
python benchmarks/schematics.py
```

The geometry follows the input decks. The schedule diagram reads the stopping times from `stage-comparison.csv` in `data.zip`. For each of the 78 SoilTest paths the specimen uses the exported normal strains and engineering shear from `plaxis/*.json` in the same archive. The display applies γₓᵧ as horizontal sliding of the top face. The magnification is constant along each path. The checkbox restores physical scale. The displayed percentages are always unscaled.

## Solve the material and column problems

Supply one or both executables. The [CalculiX build](calculix.md) must include the UMAT. A native numgeo build with Soft Soil is required for the native tests.

```sh
python benchmarks/evaluate.py --ccx /path/to/linked/ccx --numgeo /path/to/numgeo --plots
```

With both switches this launches seven CalculiX jobs, 78 native SoilTest replays, two native companions for the original UMAT examples, one drained hold and three column meshes. The program stages the decks in temporary directories and reads the new solver output. The PLAXIS reference and three road histories remain fixed. Keep the default output folder for comparisons. Developers can add `--out docs/benchmarks` to refresh the published numerical figures after review.

The [source and data dictionary](https://github.com/j-machacek/numgeo-soft-soil/tree/main/benchmarks) explain the files. To run a particular native element case manually, copy its `inp/*.inp` file to a fresh directory as `a.inp` and run `numgeo inp=a out=a ncpus=1`. The output under `a-print-out` contains the stress and state history.

## Embankment

### Structured mesh and drain-plane viewer

```sh
python -m pip install meshio
python benchmarks/road.py runs/rapid --numgeo /path/to/numgeo
```

The script takes the rapid brick case, changes field output frequency from ten to one and checks every accepted state against the [77 saved states](benchmarks/states.csv). It reads the 900 active corner pressure nodes, including 80 nodes along the drains. The single probe near the centreline cannot replace this maximum. Omit the executable switch when reading an existing calculation in the specified folder.

To solve another schedule, extract `data.zip`, copy `inp/plain.inp` or `inp/matched.inp` to a fresh directory as `road.inp` and run `numgeo inp=road out=road ncpus=3`. Keep the adjacent `road-out` folder when opening `road-all-results.pvd` in ParaView.

### FreeCAD mesh used in the film

Extract [Tutorial 25](benchmarks/tutorial25.zip) in its own directory. Keep both included material and mesh files beside `run.inp`. Execute `numgeo inp=run out=run ncpus=3` and open `run-all-results.pvd`. In the 73 saved states the centre is node 30, the toe node 28 and the pressure probe node 13. Compare against [tutorial25.csv](benchmarks/tutorial25.csv). This model uses tetrahedra and has a different stop time from the structured mesh.

## Compiler and Abaqus checks

```sh
python tests/run.py
python tests/run.py --ccx /path/to/linked/ccx
```

The standalone GNU Fortran tests check both entry points, engineering shear, a prescribed cap, tangent-only calls, plane strain against 3D, rollback and rejected inputs. The optional switch adds the two original solver decks. To run the separate [Abaqus tests](abaqus.md), use `run_abaqus_tests.bat` in an Abaqus command prompt. These are pending a licensed solver run.

## Provenance and scope

The reference export comes from the Soft Soil chapter of the numgeo manual dated 20 December 2026. A [copy of the numerical data](benchmarks/data.zip) accompanies this site. It records PLAXIS SoilTest, PLAXIS 2D and PLAXIS 3D 2026.1. The input archive and Windows CPU solver hashes are recorded in the data README. The comparisons use CalculiX 2.24 with GNU Fortran and numgeo2026-v2 with the Soft Soil update of 20 December 2026.

The counts refer to **78 distinct Soft Soil stress paths and two boundary-value problems**. The two problems are the 2D clay column and the 3D road embankment. The three construction schedules, mesh variants and creep control are reported separately. Hardening Soil checks in the larger numgeo archive are excluded from the count.
