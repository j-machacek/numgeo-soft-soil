#> author: Jan Machacek, jan-machacek@outlook.com
#>* 20.12.2026, J. Machacek - Check solver output at the integration points
"""Run with Abaqus Python on JOB.odb or ordinary Python on CalculiX JOB.dat."""
from __future__ import print_function
import math
import os
import re
import sys

# Native numgeo material-point calculations, 20 December 2026.
# Magnitudes in kPa and unit strain. Each row gives the two equal lateral
# pressures, axial pressure, axial compression and cap at a step end.
REFERENCE = {
    'ss_isotropic': [(112.748061, 112.748061, 0.002, 112.748061),
                     (109.413388, 109.413388, 0.0019, 112.748061)],
    'ss_triaxial': [(100., 188.865801, 0.02, 162.454029)],
}
CAP, P, Q = 1, 2, 3


def close(label, value, target, tol):
    if math.isnan(value) or math.isinf(value) or abs(value - target) > tol:
        raise ValueError('%s = %.9g, expected %.9g +/- %.4g' % (label, value, target, tol))


def validate(job, step, data, axisymmetric=False):
    lateral, axial, eps, cap = REFERENCE[job][step]
    triaxial = job.endswith('_triaxial')
    ax = 1 if axisymmetric else 2
    expected = ([(1, i) for i in range(1, 5)] if axisymmetric else
                [(e, i) for e in (1, 2) for i in range(1, 9)])
    for field in ('S', 'E', 'SDV%d' % CAP, 'SDV%d' % P, 'SDV%d' % Q):
        if sorted(data[field]) != expected:
            raise ValueError('%s missing or unexpected integration points' % field)
    # Allow small differences in equilibrium tolerance and automatic incrementation.
    tol = 0.003 if triaxial else 0.001
    for key in expected:
        desc = '%s step %d element %d point %d ' % (job, step + 1, key[0], key[1])
        stress = data['S'][key]
        strain = data['E'][key]
        for j in range(3):
            target = axial if j == ax else lateral
            close(desc + 'S%d%d' % (j + 1, j + 1), stress[j], -target, tol * target)
        for shear in stress[3:]:
            close(desc + 'shear stress', shear, 0., 0.05)
        close(desc + 'axial strain', strain[ax], -eps, 2.e-6)
        mean = -sum(stress[:3]) / 3.
        q = math.sqrt(1.5 * (sum((x + mean)**2 for x in stress[:3]) + 2 * sum(x*x for x in stress[3:])))
        close(desc + 'cap', data['SDV%d' % CAP][key], cap, tol * cap)
        close(desc + 'mean pressure', data['SDV%d' % P][key], mean, 0.002)
        close(desc + 'deviatoric stress', data['SDV%d' % Q][key], q, 0.002)
    print('%s step %d: %d points, axial compression %.6g, axial stress %.6g kPa' %
          (job, step + 1, len(expected), -data['E'][expected[0]][ax], data['S'][expected[0]][ax]))


def check_odb(path, job):
    from odbAccess import openOdb
    odb = openOdb(path=os.path.abspath(path), readOnly=True)
    try:
        steps = list(odb.steps.values())
        if len(steps) != len(REFERENCE[job]):
            raise ValueError('Wrong number of completed steps')
        for index, step in enumerate(steps):
            frame = step.frames[-1]
            close('step time', frame.frameValue, 1., 1.e-6)
            data = {}
            for field in ('S', 'E', 'SDV%d' % CAP, 'SDV%d' % P, 'SDV%d' % Q):
                data[field] = {}
                for item in frame.fieldOutputs[field].values:
                    key = (item.elementLabel, item.integrationPoint)
                    if key in data[field]:
                        raise ValueError('Duplicate integration point')
                    value = item.dataDouble if str(getattr(item, 'precision', 'SINGLE_PRECISION')) == 'DOUBLE_PRECISION' else item.data
                    if field.startswith('SDV'):
                        # Some ODB releases expose scalars as single-item sequences.
                        value = float(value[0] if hasattr(value, '__len__') else value)
                    data[field][key] = value
            validate(job, index, data, axisymmetric=job.endswith("_triaxial"))
    finally:
        odb.close()


def check_dat(path, job):
    frames = [{} for _ in REFERENCE[job]]
    section = None
    with open(path) as stream:
        for line in stream:
            heading = re.match(r'^\s*(stresses|strains|internal state variables) .* for set SOIL and time\s+(\S+)', line)
            if heading:
                section = None
                time = float(heading.group(2))
                for i, frame in enumerate(frames):
                    if abs(time - (i + 1)) < 1.e-7:
                        section = heading.group(1)
                        data = frame
                continue
            if section and re.match(r'^\s*\d+\s+\d+\s+', line):
                row = line.split()
                key = (int(row[0]), int(row[1]))
                vals = [float(x.replace('D', 'E')) for x in row[2:]]
                if section == 'internal state variables':
                    for n in (CAP, P, Q):
                        data.setdefault('SDV%d' % n, {})[key] = vals[n-1]
                else:
                    data.setdefault('S' if section == 'stresses' else 'E', {})[key] = vals
    for i, frame in enumerate(frames):
        validate(job, i, frame)


def main(path):
    name, ext = os.path.splitext(os.path.basename(path))
    if name not in REFERENCE:
        raise ValueError('Use the job name from the supplied deck')
    if ext.lower() == '.odb':
        check_odb(path, name)
    elif ext.lower() == '.dat':
        check_dat(path, name)
    else:
        raise ValueError('Expected an Abaqus .odb or CalculiX .dat')
    print('PASS ' + name)


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit('Usage: check_results.py JOB.odb | JOB.dat')
    main(sys.argv[1])
