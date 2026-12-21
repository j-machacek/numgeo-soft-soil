# Abaqus/Standard

The Windows batch runs two tests with the same initial isotropic pressure of 100 kPa. The triaxial job uses a single axisymmetric element. Both jobs await a licensed Abaqus run.

<figure class="ng-system">
<a href="benchmarks/abaqus-system.svg" title="Open the full drawing"><img src="benchmarks/abaqus-system.svg" alt="Abaqus isotropic compression and unloading of two C3D8 elements beside the CAX4 triaxial specimen. Radius and height are both 1 m."></a>
<figcaption>Left · 16 points in two stacked elements. Right · 4 points in the radial section of the cylinder.</figcaption>
</figure>

## Run both tests

Use a Windows Abaqus command prompt configured with a supported Intel Fortran compiler. If necessary, check the compiler setup with `abaqus verify -user_std`. Run the batch file from the extracted repository.

```bat
run_abaqus_tests.bat
```

To choose a versioned launcher, use `run_abaqus_tests.bat abq2024` or supply the quoted path to the Abaqus command file.

## What to expect

The batch file uses Abaqus Python to combine the sources into `user.for`. It submits the jobs one at a time and keeps all results in a new directory under `runs`. Each run has its own files, so an old ODB cannot pass a new check.

- [ss_isotropic.inp](https://github.com/j-machacek/numgeo-soft-soil/blob/main/examples/abaqus/ss_isotropic.inp)
- [ss_triaxial.inp](https://github.com/j-machacek/numgeo-soft-soil/blob/main/examples/abaqus/ss_triaxial.inp)

Look for **PASS** beside each job and `Failed jobs: 0` at the end. The exit code counts failed jobs. If setup fails, the script returns 1. Check `*-launch.log` for compiler or solver problems, `.msg` and `.dat` for analysis errors and `*-check.log` for numerical discrepancies.

The batch script checks the completion message in the status file. The Python checker then verifies the output database and the expected integration points. It checks stresses, axial strain, mean pressure, deviatoric stress and cap pressure at each step end. [Reference results and tolerances](verification.md) come from the numgeo kernels.

!!! note "Verification status"
    The Fortran entry point has passed material-point tests with Intel and GNU Fortran. The input files and ODB checks still need a run in Abaqus/Standard.

## Run one job

Use a clean working directory. From the repository root in Windows Command Prompt, the following commands prepare one job.

```bat
mkdir work
abaqus python tools\bundle.py work\user.for
copy examples\abaqus\ss_isotropic.inp work
cd work
abaqus job=ss_isotropic user=user.for interactive
abaqus python ..\tests\check_results.py ss_isotropic.odb
```

You can also select the generated `user.for` in Abaqus/CAE. It begins with the Intel `!DIR$ FREEFORM` directive. For compilers that ignore the directive, use free-form compilation (`/free` on Windows or `-free` with Intel Fortran on Linux). The bundle has no external source includes. It uses Abaqus `XIT` for input errors. Keep the standalone test stub out of the Abaqus build.

## Use your own specimen

1. Copy the [material card](material.md) and reference its exact name in `*Solid Section`. Use conventional solid elements with three normal stress components. Plane stress, shells and finite-strain updates are outside the model scope.
2. Start from equilibrated effective stresses. The examples use −100 kPa isotropic compression. In the axisymmetric triaxial test a constant pressure balances the outer radial face while the top moves down.
3. Use `NLGEOM=NO` and allow automatic time incrementation. Keep `UNSYMM` on the material and `UNSYMM=YES` on the step for the numerical tangent. A failed trial preserves stress and state and requests a reduction to at most one quarter of the increment.
4. Request `S, E, SDV` at the integration points. Shear strain increments use the engineering convention. The UMAT leaves the energy counters unchanged and supplies no heat generation.

[SIMULIA UMAT interface](https://docs.software.vt.edu/abaqusv2026/English/SIMACAESUBRefMap/simasub-c-umat.htm) · [Element output](https://docs.software.vt.edu/abaqusv2025/English/SIMACAEKEYRefMap/simakey-r-elementoutput.htm)
