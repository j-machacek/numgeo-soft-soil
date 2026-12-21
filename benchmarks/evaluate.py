# Author: Jan Machacek, jan-machacek@outlook.com
"""Check all archived results. Optional solver switches repeat the finite-element jobs."""
import argparse
import csv
import json
import re
import shutil
import subprocess
import tempfile
import zipfile
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PUBLIC = HERE.parent / 'docs' / 'benchmarks'
CASES = ['ss_isotropic', 'ss_triaxial', 'clay_oed', 'clay_dss',
         'clay_mixed', 'peat_iso', 'independent_dss']
STRESS = ['xx', 'yy', 'zz', 'xy', 'xz', 'yz']


def check(ok, label):
    if not ok:
        raise ValueError(label)


def save(path, rows):
    # Keep numerical regression summaries in the local results directory.
    if path.parent.resolve() == PUBLIC.resolve():
        return
    with path.open('w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def solve(executable, deck, directory, ccx=False):
    """Run in a new directory so stale output cannot pass a check."""
    binary = shutil.which(str(executable))
    if not binary:
        raise FileNotFoundError(executable)
    directory.mkdir(parents=True)
    shutil.copyfile(deck, directory / 'a.inp')
    args = ['-i', 'a'] if ccx else ['inp=a', 'out=a', 'ncpus=1']
    p = subprocess.run([str(Path(binary).resolve()), *args], cwd=directory,
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=300)
    log = p.stdout.decode(errors='replace')
    check(p.returncode == 0, f'{deck}\n{log[-1000:]}')
    if ccx:
        check('Job finished' in log, str(deck))
        return directory / 'a.dat'
    status = (directory / 'a.sta').read_text(errors='replace')
    check(re.search('suc+essfully terminated', status, re.I), str(deck))
    return directory / 'a-print-out'


def read_ccx(path):
    # Some CalculiX versions wrap the eighth state variable onto a new line.
    text = path.read_text(errors='replace')
    pattern = r'(?m)^ *(stresses|strains|internal state variables) \(elem,.*?and time\s+(\S+) *$'
    blocks = list(re.finditer(pattern, text))
    data, times = {}, {}
    for i, block in enumerate(blocks):
        name, time = block.groups()
        end = blocks[i+1].start() if i+1 < len(blocks) else len(text)
        fields = 10 if name.startswith('internal') else 8
        words = text[block.end():end].split()
        a = np.array(words[:16*fields], dtype=float).reshape(16, fields)
        check(np.array_equal(a[:, :2], [[e, g] for e in [1, 2] for g in range(1, 9)]),
              f'{path} missing element or integration point')
        data.setdefault(name, []).append(a[:, 2:])
        times.setdefault(name, []).append(float(time))
    check(len(times) == 3 and all(t == times['stresses'] for t in times.values()), str(path))
    v = np.concatenate([data[n] for n in ('stresses', 'strains', 'internal state variables')], axis=2)
    check(np.isfinite(v).all(), str(path))
    return np.array(times['stresses']), v


def read_native(folder, n, points):
    a = np.loadtxt(folder / 'SOIL_ip_1.dat', skiprows=2)
    check(a.shape == (n, 1 + points*23) and np.isfinite(a).all() and
          (np.diff(a[:, 0]) > 0).all(), str(folder))
    return a[:, 0], a[:, 1:].reshape(n, points, 23)[:, :, 3:]


def nodal(folder, name):
    return np.loadtxt(next(folder.glob(name + '_node_*.dat')), skiprows=1)


def reference(path):
    raw = json.loads(path.read_text())
    values = np.array([raw[c][1:] for c in ('SigxxE', 'SigyyE', 'SigzzE', 'Sigxy')]).T
    return raw, np.pad(values, ((0, 0), (0, 2)))


def admissibility(deck, a):
    """Check tensile, shear and cap bounds on the printed native states."""
    header = deck.read_text().lower().replace(' ', '')
    parameters = header.split('*mechanical=soft-soil\n')[1].splitlines()[0]
    cohesion, phi = map(float, parameters.split(',')[3:5])
    angle = np.deg2rad(phi)
    m = a[:, :, [0, 3, 4, 3, 1, 5, 4, 5, 2]].reshape(-1, 3, 3)
    principal = -np.linalg.eigvalsh(m)
    shear = ((1-np.sin(angle))*principal[:, 0] - (1+np.sin(angle))*principal[:, 2]
             - 2*cohesion*np.cos(angle))
    check(principal.min() > -.002 and shear.max() < .002 and
          np.max(a[:, :, 15] - a[:, :, 12]) <= .002, f'yield bounds: {deck}')


def laboratory(root, ng, out):
    metrics, curves = [], {}
    for row in csv.DictReader((root/'paths.csv').open()):
        key = row['series'] + '_' + row['path']
        n, g = int(row['increments']), int(row['points'])
        raw, pl = reference(root/'plaxis'/f'{key}.json')
        t, a = read_native(ng[key], n, g)
        check(pl.shape == (n, 6) and np.allclose(t/t[-1], np.arange(1, n+1)/n), key)
        diff = a[:, :, :6] - pl[:, None, :]
        peak = np.max(abs(diff))
        pct = 100 * peak / np.max(abs(pl))
        worst = np.unravel_index(abs(diff).argmax(), diff.shape)
        pressure = ''
        excess = None
        if row['path'] == 'cu':
            node = nodal(ng[key], 'N1')
            check(np.allclose(node[:, 0], t), key)
            excess = np.column_stack([node[:, 1], -np.asarray(raw['PExcess'][1:])])
            pressure = np.max(abs(excess[:, 0] - excess[:, 1]))
            check(pressure < 1 and np.max(abs(node[:, 1] - a[:, 0, 0] - 100)) < .2, key)
        check(pct < 2, key)
        admissibility(root/'inp'/f'{key}.inp', a)
        metrics.append(dict(row, peak_kPa=peak, rms_kPa=np.sqrt(np.mean(diff**2)),
                            last_peak_kPa=np.max(abs(diff[-1])), scaled_percent=pct,
                            peak_step=worst[0]+1, peak_ip=worst[1]+1,
                            peak_component=STRESS[worst[2]], pw_peak_kPa=pressure))
        curves[key] = (raw, pl, a, excess)
    check(len(metrics) == 78 and len(curves) == 78, 'path count')
    save(out/'soiltest.csv', metrics)
    for suite in ['soiltest', 'holdout']:
        group = [m for m in metrics if m['suite'] == suite]
        top = max(group, key=lambda x: x['scaled_percent'])
        print(suite, len(group), 'paths,', sum(int(m['increments']) for m in group),
              'increments, largest scaled stress error', round(top['scaled_percent'], 6),
              '%', top['series'], top['path'])
    return curves


def paired(root, ng, cc, out):
    metrics, curves = [], {}
    for key in CASES:
        iso = key == 'ss_isotropic'
        n = 120 if iso else 200
        t, a = read_native(ng[key], n, 8)
        tc, b = read_ccx(cc[key])
        target = np.arange(1, n+1)
        check(np.allclose(t, target if iso else target/n), key)
        check(np.allclose(tc, np.where(target <= 100, target/100, 1+(target-100)/20)
                          if iso else target/n), key)
        # Homogeneous boundary data. Compare every CCX point with every native
        # point, without assuming matching Gauss point numbering or mesh size.
        delta = b[:, :, None, :] - a[:, None, :, :]
        err = np.max(abs(delta[:, :, :, :6]), axis=(1, 2, 3))
        cap = np.max(abs(delta[:, :, :, 12]))
        rms = np.sqrt(np.mean(delta[:, :, :, :6]**2))
        ref = None
        pl_err = ''
        if not key.startswith('ss_'):
            _, ref = reference(root/'plaxis'/f'{key}.json')
            pl_err = np.max(abs(b[:, :, :6] - ref[:, None, :]))
        metrics.append(dict(path=key, increments=n, peak_stress_kPa=err.max(),
                            peak_step=err.argmax()+1, rms_stress_kPa=rms,
                            peak_cap_kPa=cap, peak_p_kPa=np.max(abs(delta[:, :, :, 13])),
                            peak_q_kPa=np.max(abs(delta[:, :, :, 14])),
                            peak_ccx_plaxis_kPa=pl_err))
        print(key, f"peak {err.max():.7g} kPa, RMS {rms:.7g} kPa, cap {cap:.7g} kPa")
        curves[key] = (a.mean(axis=1), b.mean(axis=1), ref)
    save(out/'paired.csv', metrics)
    return curves, metrics


def plaxis_road(source):
    """Read the drained 3D history in days, mm and kPa, with settlement positive down."""
    ref = np.genfromtxt(source, names=True, delimiter=',', dtype=None, encoding='utf-8')
    check(len(ref) == 70 and (ref['case'] == 'drained').all(), 'PLAXIS 3D history')
    return np.c_[ref['days'], -1000*ref['centre_uz_m'], 1000*ref['toe_ux_m'],
                 ref['probe_kPa'], ref['peak_kPa']]


def check_road_times(native, plaxis):
    """Require the same placement times and the same final time in both analyses."""
    for name, response in [('numgeo', native), ('PLAXIS', plaxis)]:
        check(np.isfinite(response).all() and (np.diff(response[:, 0]) > 0).all(), name)
        check(all(np.any(abs(response[:, 0] - d) < 1e-8) for d in (1, 2, 3)),
              name+' construction stages')
        check(0 <= response[-1, 4] <= 1, name+' final maximum excess pressure')
    check(plaxis[-2, 4] > 1, 'PLAXIS pressure stop')
    check(abs(native[-1, 0] - plaxis[-1, 0]) < 1e-8, 'embankment end times differ')


def coupled(root, ng, out):
    col = {}
    for n in (10, 20, 40):
        key = 'layer' + str(n)
        u, p = (nodal(ng[key], label) for label in ('SURFACE', 'PROBE'))
        check(np.array_equal(u[:, 0], p[:, 0]), key)
        col[n] = np.c_[(u[:, 0]-1)/86400, -u[:, 2]*1000, p[:, 1]-20]
        check(0 < col[n][-1, 2] <= 1 and 142 < col[n][-1, 1] < 143, key)
        print(key, col[n][-1])
    ref = np.genfromtxt(root/'ref2d.csv', names=True, delimiter=',', dtype=None, encoding='utf-8')
    match = ref[ref['phase'] != 'Phase_2']
    col['PLAXIS'] = np.c_[match['day'], -1000*match['uy_m'], match['base_excess_kPa']]
    check(abs(col[40][-1, 0] - match['day'][-1]) < 1e-4, 'column end time')
    # Tutorial 25 uses the deformed surface of the first lift when adding Lift2.
    with zipfile.ZipFile(PUBLIC/'tutorial25.zip') as archive:
        deck = archive.read('run.inp').decode().lower().replace(' ', '').replace('\r', '')
        check('*modelchange,add,position=deformed\nlift2' in deck, 'second lift placement')
        check(deck.count('432.0,86400.0,0.01,432.0') == 3, '432 s time steps through day 3')
        ground = archive.read('t25_road_embankment-mesh.inp').decode().lower().replace(' ', '')
        check('*element,type=u10p10-sat-stab' in ground, 'quadratic ground pressures')
        material = archive.read('material-definitions.inp').decode().lower().replace(' ', '')
        check(material.count('phases=2') == 4 and material.count('phases=1') == 1
              and '*hydraulic' not in material, 'four saturated ground materials and dry fill')
        check('*termination' not in deck, 'use a fixed duration for the final hold')
        check(archive.read('reference/tutorial25.csv').splitlines() ==
              (PUBLIC/'tutorial25.csv').read_bytes().splitlines(), 'settlement history')
        native = np.loadtxt(PUBLIC/'tutorial25.csv', delimiter=',', skiprows=1)
        check(native.shape == (692, 5), 'Tutorial 25 states')
        check(np.allclose(native[:601, 0], np.arange(601)/200., atol=1e-10, rtol=0),
              'construction output times')
        for path, column, scale, offset, target in [
                ('CENTRE_node_30.dat', 3, -1000, 0, 1),
                ('TOE_node_28.dat', 1, 1000, 0, 2),
                ('PROBE_node_13.dat', 4, 1, -20, 3)]:
            data = np.loadtxt(archive.open('reference/'+path), skiprows=1)
            check(np.allclose((data[:, 0]-1)/86400, native[:, 0]), path)
            check(np.allclose(data[:, column]*scale+offset, native[:, target],
                              atol=.006 if target < 3 else .0001), path)
    plaxis = plaxis_road(root/'ref3d.csv')
    check_road_times(native, plaxis)
    duration = float(deck.rsplit('*transient\n', 1)[1].splitlines()[0].split(',')[1])
    check(abs(duration/86400 + 3 - plaxis[-1, 0]) < 1e-8,
          'final hold duration in run.inp')
    for day in (1, 2, 3, plaxis[-1, 0]):
        a, b = [h[np.argmin(abs(h[:, 0] - day)), 1] for h in (native, plaxis)]
        print(f'Day {day:.6f}  centre settlement  numgeo {a:.3f} mm  PLAXIS {b:.3f} mm'
              f'  relative to PLAXIS {100*(a/b-1):+.2f}%')
    return col, {'numgeo': native, 'PLAXIS': plaxis}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--numgeo', help='rerun native element and column jobs')
    parser.add_argument('--ccx', help='rerun seven jobs with the linked CalculiX executable')
    parser.add_argument('--plots', action='store_true', help='also rebuild plots with Matplotlib')
    parser.add_argument('--out', type=Path, default=HERE.parent/'runs'/'benchmarks')
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as work:
        root = Path(work)
        with zipfile.ZipFile(PUBLIC/'data.zip') as archive:
            archive.extractall(root)
        ng = {p.name: p for p in (root/'numgeo').iterdir()}
        cc = {p.stem: p for p in (root/'calculix').glob('*.dat')}
        if args.numgeo:
            for k in ng:
                inp = (HERE/'numgeo' if k.startswith('ss_') else root/'inp') / (k+'.inp')
                ng[k] = solve(args.numgeo, inp, root/'native'/k)
        if args.ccx:
            for k in CASES:
                directory = HERE.parent/'examples' if k.startswith('ss_') else HERE
                cc[k] = solve(args.ccx, directory/'calculix'/(k+'.inp'), root/'linked'/k, True)
        lab = laboratory(root, ng, args.out)
        pairs, pair_rows = paired(root, ng, cc, args.out)
        column, roads = coupled(root, ng, args.out)
        if args.plots:
            from figures import render
            render(args.out, lab, pairs, column, roads)
        for row in pair_rows:
            # Traction control permits a residual in the lateral pressure.
            threshold = .01 if row['path'] == 'ss_triaxial' else .001
            check(row['peak_stress_kPa'] < threshold and row['peak_cap_kPa'] < threshold, row['path'])
    print('Checks passed. Results in', args.out)


if __name__ == '__main__':
    main()
