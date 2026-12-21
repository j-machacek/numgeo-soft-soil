# CalculiX

The small-strain `ABAQUS` interface in CalculiX translates its strain convention and calls the Fortran UMAT. A solver build linked with this model is required. The examples passed in a local build of **CalculiX 2.24** with GNU Fortran.

See the [seven direct comparisons with native numgeo](verification.md) for stress and cap histories at each increment. Five of these paths also have PLAXIS SoilTest data.

<figure class="ng-system">
<a href="benchmarks/solver-meshes.svg" title="Open the full drawing"><img src="benchmarks/solver-meshes.svg" alt="A 1 m cube modelled with two C3D8 elements in CalculiX and one U8-SOLID-3D element in numgeo."></a>
<figcaption>The examples use the mesh at left. Inspect the <a href="verification.html#drained-triaxial-compression">drained loading</a> and <a href="verification.html#isotropic-compression-and-unloading">unloading cycle</a> before running them.</figcaption>
</figure>

## Link the UMAT

Start from a fresh [CalculiX 2.24 source tree](https://github.com/Dhondtguido/CalculiX/tree/v2.24/src) with the dependencies and Makefile configured for your system. Run the following in the CalculiX `src` directory, using the absolute path to this repository.

```sh
repo=/path/to/numgeo-soft-soil
gfortran -O2 -frecursive -fopenmp -c "$repo/src/ccx_umat.f90" -o umat.o
make
```

This provides `umat.o` in place of the stock `umat.f` stub. Use the same compiler, integer width and symbol conventions as the solver. If your build regenerates objects, replace the rule for `umat.o` with this compile command and rebuild the solver archive. Keep the [small-strain adapter](https://github.com/Dhondtguido/CalculiX/blob/v2.24/src/umat_abaqus.f) and [material dispatcher](https://github.com/Dhondtguido/CalculiX/blob/v2.24/src/umat_main.f). Only one object may define `umat` in a given executable.

## Run the examples

From the repository root, use the path to the executable you built. The suite runs the material-point checks and then checks the solver’s `.dat` output. It needs Python 3.9+ and GNU Fortran.

```sh
python tests/run.py --ccx /path/to/CalculiX
```

To retain the results, run the jobs directly. Here `ccx` denotes the linked executable on your path.

```sh
cd examples/calculix
ccx -i ss_isotropic
python ../../tests/check_results.py ss_isotropic.dat
ccx -i ss_triaxial
python ../../tests/check_results.py ss_triaxial.dat
```

## Material definition

The `ABAQUS` prefix selects the small-strain interface. CalculiX removes it before calling the UMAT. Use the full prefixed name in both `*Material` and `*Solid Section`.

```text
*Material,name=ABAQUSSOFT-SOIL
*Depvar
8
*User Material, constants=8
** Final field is the temperature in CalculiX. It is not a UMAT constant.
0.05, 0.01, 0.15, 0., 25., 0., 0., 1.
0.
```

CalculiX [reads a temperature field](https://github.com/Dhondtguido/CalculiX/blob/v2.24/src/usermaterials.f) after the constants. The final zero goes on a separate line when the count is a multiple of eight. Use the same eight UMAT constants as in Abaqus.

The stress input uses a separate record for every element and integration point. The examples provide all 16 records. In the 3D triaxial tests, constant pressure on the two outer radial faces balances the initial stresses and the axial displacement acts along direction 33. The interface symmetrizes the tangent and supplies six components. Soft Soil uses its numerical tangent during plastic loading. Keep geometric nonlinearity off. The `ABAQUSNL` interface is outside the tested scope.
