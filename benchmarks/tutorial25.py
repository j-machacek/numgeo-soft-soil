# Author: Jan Machacek, jan-machacek@outlook.com
"""Run Tutorial 25 or check an existing calculation and draw the accepted states."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import xml.etree.ElementTree as ET
import zipfile

import meshio
import numpy as np
from evaluate import PUBLIC, check, check_road_times, plaxis_road, save


def execute(executable, folder, case):
    binary = shutil.which(executable)
    if not binary:
        raise FileNotFoundError(executable)
    folder.mkdir(parents=True, exist_ok=False)
    with zipfile.ZipFile(PUBLIC/'tutorial25.zip') as archive:
        prefix = '' if case == 'Fast' else case+'/'
        for path in archive.namelist():
            if path.endswith('.inp') and path.rpartition('/')[0] == prefix.rstrip('/'):
                (folder/Path(path).name).write_bytes(archive.read(path))
    with (folder/'console.txt').open('wb') as stream:
        subprocess.run([str(Path(binary).resolve()), 'inp=run', 'out=run', 'ncpus=3'],
                       cwd=folder, stdout=stream, stderr=subprocess.STDOUT, check=True)


def section(mesh, excess, indices, destination):
    """Render the y=0 surface at true scale. The ten drains are projected from y=1 m."""
    import matplotlib
    matplotlib.use('Agg')
    from matplotlib import pyplot as plt
    from matplotlib.colors import LinearSegmentedColormap, Normalize
    from matplotlib.collections import LineCollection, PolyCollection
    from matplotlib.cm import ScalarMappable

    xyz = mesh.points
    moved = xyz + mesh.point_data['Displacement']
    plane = moved[:, [0, 2]]
    # Each quadratic tetrahedron has at most one triangular face on y=0.
    local = np.array([[0,1,2,4,5,6], [0,1,3,4,8,7], [1,2,3,5,9,8], [2,0,3,6,7,9]])
    faces = mesh.cells_dict['tetra10'][:, local].reshape(-1, 6)
    faces = faces[(abs(xyz[faces, 1]) < 1e-7).all(axis=1) & (xyz[faces, 0].min(axis=1) < 29)]
    z = xyz[faces[:, :3], 2].mean(axis=1)
    ground = faces[z < 0]
    # All six nodes on a quadratic face carry independent pressure degrees of freedom.
    pressure = excess
    tri = ground[:, [[0,3,5], [1,4,3], [2,5,4], [3,4,5]]].reshape(-1, 3)
    cm = LinearSegmentedColormap.from_list('pressure', [
        '#162d55', '#165789', '#178f9e', '#55bea8', '#c4de89', '#fce560'])
    norm = Normalize(0, 36, clip=True)
    fig, ax = plt.subplots(figsize=(12, 7.6), dpi=110)
    fig.patch.set_facecolor('#faf9f6')
    ax.set_facecolor('#faf9f6')
    ax.set_position([.065, .20, .92, .76])
    ax.set_aspect('equal')
    ax.set_xlim(0, 28)
    ax.set_ylim(-10, 4.65)
    ax.tripcolor(*plane.T, tri, pressure, shading='gouraud', cmap=cm, norm=norm)
    edge = [0,3,1,4,2,5,0]
    for mask, color in [(z > 0, '#ce884d'), (z > 2, '#e3a469')]:
        if mask.any():
            ax.add_collection(PolyCollection(plane[faces[mask][:, edge]], facecolors=color,
                                             edgecolors=color, linewidths=.6))
    ax.add_collection(LineCollection(plane[faces[:, edge]], colors='#182038', alpha=.28, linewidths=.55))
    for j in range(1, 21, 2):
        drain = np.flatnonzero(np.isclose(xyz[:, 0], j) & np.isclose(xyz[:, 1], 1)
                              & (xyz[:, 2] >= -6.00001) & (xyz[:, 2] <= .00001))
        drain = drain[np.argsort(xyz[drain, 2])]
        ax.plot(*plane[drain].T, lw=2.5, color='#163443', alpha=.7)
        ax.plot(*plane[drain].T, lw=1.3, color='white')
    for letter, idx, offset in zip('ABC', indices, [(29,15), (16,20), (31,-10)]):
        pos = plane[idx]
        ax.plot(*pos, 'o', ms=6, mfc='white', mec='#262837', zorder=5, clip_on=False)
        ax.annotate(letter, pos, xytext=offset, textcoords='offset points', ha='center',
                    va='center', color='#272a3b', fontsize=12, weight='bold',
                    bbox=dict(boxstyle='circle,pad=.23', fc='white', ec='#30364c'),
                    arrowprops=dict(arrowstyle='-', color='white', lw=1.7))
    ax.set_xticks(np.arange(0, 29, 4))
    ax.set_yticks([-10, -6, -3, 0, 2, 4])
    ax.tick_params(length=0, pad=6, labelsize=12, colors='#464960')
    ax.set_ylabel('Elevation (m)', color='#303448', fontsize=13)
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.text(27.5, 3.2, 'Displacement ×1', ha='right', color='#555b71', fontsize=13)
    ax.text(27.5, 2.0, '10 drains projected from y = 1 m', ha='right', color='#555b71', fontsize=12)
    ax.set_xlabel('Distance from centreline (m)', color='#303448', fontsize=13, labelpad=6)
    cax = fig.add_axes([.375, .077, .57, .025])
    cb = fig.colorbar(ScalarMappable(norm=norm, cmap=cm), cax=cax,
                      orientation='horizontal', ticks=range(0, 37, 6))
    cb.outline.set_visible(False)
    cb.ax.tick_params(length=0, pad=5, labelsize=12, colors='#464960')
    fig.text(.056, .079, 'Excess pore pressure (kPa)', color='#303448', fontsize=13, weight='bold')
    fig.savefig(destination, pil_kwargs={'quality': 92, 'method': 5})
    plt.close(fig)


def check_input(folder, case):
    deck = (folder/'run.inp').read_text().lower().replace(' ', '')
    check('*modelchange,add,position=deformed\nlift2' in deck, 'check placement of Lift2')
    check('*termination' not in deck, 'the final hold must run to the PLAXIS end time')
    check(deck.count('drains,pw') == (0 if case == 'Plain' else 4), 'drain conditions')
    model = 'road_embankment' if case == 'Fast' else case.lower()
    mesh_text = (folder/f't25_{model}-mesh.inp').read_text().lower().replace(' ', '')
    check('*element,type=u10p10-sat-stab' in mesh_text, 'quadratic pore pressure in the ground')
    material = (folder/'material-definitions.inp').read_text().lower().replace(' ', '')
    check(material.count('phases=2') == 4 and material.count('phases=1') == 1
          and '*hydraulic' not in material, 'four saturated ground materials and dry fill')


def check_slow_case(folder, case):
    """Compare every printed state and each recorded phase end of the slower cases."""
    with zipfile.ZipFile(PUBLIC/'tutorial25.zip') as archive:
        reference = np.loadtxt(archive.open(case+'/history.csv'), delimiter=',', skiprows=1)
        stages = np.genfromtxt(archive.open('reference/stage-comparison.csv'), names=True,
                               encoding='utf-8', dtype=None, delimiter=',')
    times = stages['plaxis_days'][stages['case'] == case.lower()]
    check(len(times) == 4, 'four PLAXIS stages')
    centre, toe, probe = [np.loadtxt(folder/'run-print-out'/name, skiprows=1) for name in
                          ('CENTRE_node_30.dat', 'TOE_node_28.dat', 'PROBE_node_13.dat')]
    check(np.array_equal(centre[:, 0], toe[:, 0]) and np.array_equal(centre[:, 0], probe[:, 0]),
          'print times differ')
    result = np.c_[(centre[:, 0]-1)/86400, -centre[:, 3], toe[:, 1], probe[:, 4]-20]
    check(result.shape == reference.shape, 'number of printed states')
    check((np.max(abs(result-reference), axis=0) <= [1.e-7, 5.e-5, 5.e-5, .005]).all(),
          'check the three monitors against '+case+'/history.csv')
    states = ET.parse(folder/'run-all-results.pvd').findall('.//DataSet')
    days = np.array([(float(frame.attrib['timestep'])-1)/86400 for frame in states])
    check(abs(days[-1]-times[-1]) < 1.e-8 and all(np.min(abs(days-t)) < 1.e-8 for t in times),
          'phase ends differ from PLAXIS')
    print(case, len(result), 'states checked. Final settlement', round(1000*result[-1, 1], 3), 'mm')


def extract(folder, viewer=None):
    with zipfile.ZipFile(PUBLIC/'data.zip') as archive:
        plaxis = plaxis_road(archive.open('ref3d.csv'))
    frames = ET.parse(folder/'run-all-results.pvd').findall('.//DataSet')
    arrays = [np.loadtxt(next((folder/'run-print-out').glob(name+'_node_*.dat')), skiprows=1)
              for name in ('CENTRE', 'TOE', 'PROBE')]
    check(all(len(a) == len(frames) for a in arrays), 'output frequency must be one')
    rows = []
    # Keep the web replay small. Retain every construction milestone and the first
    # state of the second lift. The CSV and the verification use every increment.
    selected = sorted(set(range(0, 601, 10)) | {401} | set(np.linspace(601, len(frames)-1, 21).round().astype(int)))
    if viewer:
        (viewer/'tutorial25').mkdir(parents=True, exist_ok=True)
    for i, frame in enumerate(frames):
        vtm = folder/frame.attrib['file']
        mesh = meshio.read(vtm.with_name(ET.parse(vtm).find('.//DataSet').attrib['file']))
        labels = mesh.point_data['NodeLabel'].astype(int).ravel()
        index = {label: n for n, label in enumerate(labels)}
        a, b, c = [index[label] for label in (30, 28, 13)]
        cells = mesh.cells_dict['tetra10']
        xyz = mesh.points
        ground = cells[xyz[cells, 2].max(axis=1) <= 1e-7]
        ground_nodes = np.unique(ground)
        x, y, z = xyz[ground_nodes].T
        pressure = mesh.point_data['Pore water pressure'].ravel()
        check(np.isfinite(pressure[ground_nodes]).all(), 'non-finite ground pressure')
        pw = pressure - 10*np.maximum(-1-xyz[:, 2], 0)
        drain = ((z >= -6.00001) & np.isclose(y, 1) & np.isclose(x % 2, 1) & (x <= 19.00001))
        check(len(ground_nodes) == 7240 and drain.sum() == 130 and np.max(abs(pw[ground_nodes[drain]])) < 1e-6,
              'drain or pressure node count')
        t = float(frame.attrib['timestep'])
        day = (t-1)/86400
        u = mesh.point_data['Displacement']
        check(all(np.isclose(arr[i, 0], t) for arr in arrays), 'field and print times')
        check(np.allclose([u[a, 2], u[b, 0], pw[c]],
                          [arrays[0][i, 3], arrays[1][i, 1], arrays[2][i, -1]-20],
                          rtol=1e-5, atol=6e-5), 'field and print monitors')
        check(len(cells) == (3957 if day == 0 else 4224 if day <= 2 else 4374), 'lift activation')
        if day > 2:
            thickness = (xyz+u)[index[38], 2] - (xyz+u)[index[34], 2]
            if i == 401:
                check(abs(thickness-2) < .005, 'second lift must start on the settled base')
            check(1.95 < thickness < 2.01, 'second lift thickness during compression')
        rows.append(dict(day=day, centre_settlement_mm=-1000*u[a, 2], toe_outward_mm=1000*u[b, 0],
                         probe_excess_kPa=pw[c], peak_abs_excess_kPa=np.max(abs(pw[ground_nodes]))))
        if viewer and i in selected:
            section(mesh, pw, (a, b, c), viewer/'tutorial25'/f'{selected.index(i)}.webp')
    saved = np.loadtxt(PUBLIC/'tutorial25.csv', delimiter=',', skiprows=1)
    values = np.array([list(r.values()) for r in rows])
    check(values.shape == saved.shape, 'unexpected sequence of accepted states')
    check_road_times(values, plaxis)
    check((np.max(abs(values-saved), axis=0) <= [.0001, .05, .05, .005, .005]).all(),
          'check results against tutorial25.csv')
    save(folder/'tutorial25.csv', rows)
    if viewer:
        # Match elapsed times within the PLAXIS record. Leave earlier readings blank.
        history = values[selected].round(8).tolist()
        for row, day in zip(history, values[selected, 0]):
            exact = np.flatnonzero(abs(plaxis[:, 0] - day) < 1e-8)
            if exact.size:
                row.extend([float(plaxis[exact[0], 1]), False])
            elif plaxis[0, 0] < day < plaxis[-1, 0]:
                row.extend([float(np.interp(day, plaxis[:, 0], plaxis[:, 1])), True])
            else:
                row.extend([None, False])
        payload = json.dumps(history, allow_nan=False, separators=(',', ':'))
        (viewer/'tutorial25.js').write_bytes(('window.numgeoRoad='+payload+';\n').encode())
    print(len(rows), 'accepted states checked. Final settlement', round(values[-1, 1], 3), 'mm')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path, help='new job folder, or an existing run to read')
    parser.add_argument('--numgeo', help='run the included Tutorial 25 deck with this numgeo executable')
    parser.add_argument('--viewer', type=Path, help='draw the pressure sections and write browser data here')
    parser.add_argument('--case', choices=('Fast', 'Matched', 'Plain'), default='Fast')
    args = parser.parse_args()
    if args.viewer and args.case != 'Fast':
        parser.error('the web replay uses the Fast case')
    if args.numgeo:
        execute(args.numgeo, args.directory, args.case)
    check_input(args.directory, args.case)
    if args.case == 'Fast':
        extract(args.directory, args.viewer)
    else:
        check_slow_case(args.directory, args.case)
