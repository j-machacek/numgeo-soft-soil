# Author: Jan Machacek, jan-machacek@outlook.com
"""Read or rerun the rapid construction case. Compare all accepted VTU states."""
import argparse
from pathlib import Path
import subprocess
import shutil
import xml.etree.ElementTree as ET
import zipfile

import meshio
import numpy as np
from evaluate import PUBLIC, check, save


def execute(executable, folder):
    binary = shutil.which(executable)
    if not binary:
        raise FileNotFoundError(executable)
    folder.mkdir(parents=True, exist_ok=False)
    with zipfile.ZipFile(PUBLIC/'data.zip') as archive:
        data = archive.read('inp/drained.inp').decode('ascii')
    # Only the frequency of the field output changes.
    (folder/'road.inp').write_text(data.replace('*Frequency=10', '*Frequency=1'),
                                   encoding='ascii')
    with (folder/'console.txt').open('wb') as stream:
        subprocess.run([str(Path(binary).resolve()), 'inp=road', 'out=road', 'ncpus=3'],
                       cwd=folder, stdout=stream, stderr=subprocess.STDOUT, check=True)


def extract(folder):
    log = (folder/'road.log').read_text(errors='replace')
    check('Termination PEX: WET' in log, 'missing pressure termination')
    frames = ET.parse(folder/'road-all-results.pvd').findall('.//DataSet')
    arrays = [np.loadtxt(next((folder/'road-print-out').glob(name+'_node_*.dat')), skiprows=1)
              for name in ['CENTRE', 'TOE', 'PROBE']]
    check(all(len(x) == len(frames) for x in arrays), 'output frequency must be one')
    rows = []
    for i, frame in enumerate(frames):
        vtm = folder/frame.attrib['file']
        mesh = meshio.read(vtm.with_name(ET.parse(vtm).find('.//DataSet').attrib['file']))
        cells = mesh.cells_dict['hexahedron20'][:, :8]
        idx = np.unique(cells[mesh.points[cells, 2].max(axis=1) <= 0])
        x, y, z = mesh.points[idx].T
        pw = mesh.point_data['Pore water pressure'].ravel()[idx] - 10*np.maximum(-1-z, 0)
        drain = (z >= -6) & (y == 1) & (x % 2 == 1) & (x <= 19)
        check(len(idx) == 900 and drain.sum() == 80 and np.max(abs(pw[drain])) < 1e-6,
              'drain or node check failed')
        t = float(frame.attrib['timestep'])
        check(all(np.isclose(a[i, 0], t) for a in arrays), 'inconsistent field and print times')
        rows.append(dict(state=i, days=(t-1)/86400, centre_mm=-1000*arrays[0][i, 3],
                         toe_mm=1000*arrays[1][i, 1], probe_kPa=arrays[2][i, -1]-20,
                         max_abs_excess_kPa=np.max(abs(pw))))
    check(rows[-1]['max_abs_excess_kPa'] <= 1, 'pressure termination')
    save(folder/'states.csv', rows)
    saved = np.loadtxt(PUBLIC/'states.csv', delimiter=',', skiprows=1)
    results = np.array([list(r.values()) for r in rows])
    check(results.shape == saved.shape, 'different accepted step sequence, inspect states.csv')
    delta = np.max(abs(results-saved), axis=0)
    print('Maximum changes from the published states', dict(zip(rows[0], delta.tolist())))
    check((delta <= [0, .0001, .05, .05, .005, .005]).all(), 'review states.csv')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path, help='new job folder, or an existing run to read')
    parser.add_argument('--numgeo', help='run the rapid case with this numgeo executable')
    args = parser.parse_args()
    if args.numgeo:
        execute(args.numgeo, args.directory)
    extract(args.directory)
