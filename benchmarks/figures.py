# Author: Jan Machacek, jan-machacek@outlook.com
"""Generate the public figures and Explorer data from the verified histories."""
import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import MaxNLocator

INK, CLAY, WATER, PL, GREY = '#25283b', '#a04d23', '#006f78', '#5556a9', '#586073'
NG, CC, PX = 'numgeo', 'CalculiX UMAT', 'PLAXIS'
plt.rcParams.update({'font.size': 11.5, 'font.family': 'DejaVu Sans',
                     'svg.fonttype': 'path', 'svg.hashsalt': 'numgeo-ss',
                     'axes.labelcolor': INK, 'text.color': INK, 'axes.spines.top': False,
                     'axes.spines.right': False, 'axes.spines.left': False,
                     'axes.edgecolor': '#ced2d9', 'axes.labelpad': 7, 'axes.titlepad': 10,
                     'xtick.color': GREY, 'ytick.color': GREY, 'xtick.major.size': 0,
                     'ytick.major.size': 0, 'xtick.major.pad': 7, 'ytick.major.pad': 6,
                     'axes.axisbelow': True, 'axes.titleweight': 'bold', 'axes.titlesize': 12})
styles = {NG: dict(c=CLAY, lw=2.65),
          CC: dict(c=WATER, marker='o', ls='', mec=WATER, mew=1.6, mfc='white', ms=6.9),
          PX: dict(c=PL, marker='D', ls='', mec=PL, mew=1.45, mfc='white', ms=6.0),
          'PLAXIS Creep': dict(c=GREY, lw=2, ls='--')}


def grid(ax, n=5):
    ax.yaxis.set_major_locator(MaxNLocator(n, min_n_ticks=3))
    ax.grid(axis='y', color='#e5e6eb', linewidth=.9)
    ax.margins(x=.025, y=.1)


def trace(ax, name, x, y, offset=0, step=None):
    st = styles[name].copy()
    if 'marker' in st:
        st['markevery'] = (offset, step or max(len(x)//14, 1))
    ax.plot(x, y, label=name, **st)


def finish(fig, out, file, labels, top=.86, bottom=.14):
    if labels:
        handles = [Line2D([0], [0], **styles[label], label=label) for label in labels]
        fig.legend(handles=handles, loc='upper center', ncol=len(labels), frameon=False,
                   bbox_to_anchor=(.5, 1.005), columnspacing=2, fontsize=11.5)
    fig.subplots_adjust(left=.095, bottom=bottom, right=.972, top=top, wspace=.45 if len(fig.axes) == 3 else .29, hspace=.31)
    destination = out/(file+'.svg')
    fig.savefig(destination, bbox_inches='tight', pad_inches=.18,
                metadata={'Date': None, 'Creator': 'Jan Machacek · numgeo'})
    xml = destination.read_text(encoding='utf-8')
    destination.write_bytes(('\n'.join(line.rstrip() for line in xml.splitlines())+'\n').encode())
    plt.close(fig)


def pairplots(out, pairs):
    xdef = {
        'ss_isotropic': ('Isotropic load and unload', 'Increment', 'Mean pressure p′ (kPa)', 13, 1),
        'ss_triaxial': ('Drained compression', 'Axial compression (%)', 'Deviatoric stress q (kPa)', 14, 1),
        'clay_oed': ('Confined clay', 'Axial compression (%)', 'Vertical pressure (kPa)', 1, -1),
        'clay_dss': ('Sheared clay', 'Engineering shear strain (%)', 'Shear stress (kPa)', 3, 1),
        'clay_mixed': ('Mixed loading of clay', 'Path completed (%)', 'Shear stress (kPa)', 3, 1),
        'peat_iso': ('Isotropic peat', 'Volumetric compression (%)', 'Mean pressure p′ (kPa)', 0, -1),
        'independent_dss': ('Held-out material', 'Engineering shear strain (%)', 'Shear stress (kPa)', 3, 1)}
    endpoints = [120, 2, 4, 5, 100, 3, 4]
    for k, key in enumerate(xdef):
        title, xlabel, ylabel, j, sign = xdef[key]
        a, b, ref = pairs[key]
        x = np.arange(1, len(a)+1)/len(a)*endpoints[k]
        fig, ax = plt.subplots(figsize=(7.1, 4.65))
        grid(ax, 5)
        if k == 0:
            ax.axvline(100, color=GREY, lw=1, ls='--')
        trace(ax, NG, x, sign*a[:, j])
        trace(ax, CC, x, sign*b[:, j], step=10)
        if ref is not None:
            trace(ax, PX, x, sign*ref[:, j], 5, 10)
        ax.set_ylabel(ylabel)
        ax.set_xlabel(xlabel)
        ax.xaxis.set_major_locator(MaxNLocator(6))
        finish(fig, out, key, [NG, CC] + ([PX] if ref is not None else []), top=.89, bottom=.13)
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.1))
    a, b = pairs['ss_isotropic'][:2]
    for ax, arrays, j, label in [(axes[0], (a, b), 12, 'Cap pressure (kPa)'),
                                  (axes[1], pairs['ss_triaxial'][:2], 12, 'Cap pressure (kPa)')]:
        grid(ax)
        iso = ax is axes[0]
        if iso:
            ax.axvspan(100, 120, color='#f7ede5')
        for vals, name in zip(arrays, [NG, CC]):
            trace(ax, name, np.arange(1, len(vals)+1), vals[:, j])
        ax.set_title('Isotropic unloading' if iso else 'Triaxial hardening', loc='left')
        ax.set(xlabel='Increment', ylabel=label)
    finish(fig, out, 'cap', [NG, CC], top=.78)


def soilplots(out, lab):
    def pq(stress):
        p = -stress[:, :3].mean(axis=1)
        return p, np.sqrt(1.5*(((stress[:, :3]+p[:, None])**2).sum(axis=1)
                               + 2*(stress[:, 3:6]**2).sum(axis=1)))
    # Compare identical starting pressures and imposed axial strains. Use
    # strain from the experiment and the effective stresses from each code.
    fig, axes = plt.subplots(1, 2, figsize=(10.2, 4.35))
    for ax, title in zip(axes, ['Deviatoric stress q (kPa)', 'Mean effective pressure p′ (kPa)']):
        grid(ax, 4)
        ax.set_title(title, loc='left')
        ax.set_xlabel('Axial compression (%)')
        ax.set_xticks(range(0, 11, 2))
    handles = []
    for key, color, label in [('clay_cd', CLAY, 'Drained'), ('clay_cu', WATER, 'Undrained')]:
        raw, pl, v, _ = lab[key]
        x = -100*np.asarray(raw['Epsyy'][1:])
        native = pq(v[:, :, :6].mean(axis=1))
        target = pq(pl)
        handles.append(Line2D([], [], lw=2.7, color=color, label=label+' · numgeo'))
        for ax, index in zip(axes, (1, 0)):
            ax.plot(x, native[index], color=color, lw=2.7)
            trace(ax, PX, x, target[index])
            ax.lines[-1].set_markevery([0, 3, 7, 12, 19, 28, 42, 60, 85, 110, 135, 160, 185, 199])
    handles.append(Line2D([], [], label='PLAXIS SoilTest', **styles[PX]))
    fig.legend(handles=handles, loc='upper center', ncol=3, frameon=False, bbox_to_anchor=(.5, 1.01))
    finish(fig, out, 'drainage-comparison', [], top=.79)
    for key in ['clay_cu', 'independent_cu', 'clay_cd', 'dilatant_ocd']:
        raw, pl, v, excess = lab[key]
        a = v[:, :, :6].mean(axis=1)
        x = -100*np.asarray(raw['Epsyy'][1:])
        fig, axes = plt.subplots(1, 3, figsize=(12.4, 4.05))
        for ax in axes.flat:
            grid(ax, 4)
        for i, (name, s) in enumerate([(NG, a), (PX, pl)]):
            p, q = pq(s)
            trace(axes[0], name, x, q)
            trace(axes[1], name, p, q)
            y = excess[:, i] if excess is not None else -s[:, 1]
            trace(axes[2], name, x, y)
        # Sample the steep initial response as well as the plateau.
        for ax in axes:
            ax.lines[1].set_markevery([0, 2, 4, 6, 8, 10, 12, 16, 20, *range(30, 200, 15), 199])
        axes[0].set(xlabel='Axial compression (%)', ylabel='Deviator q (kPa)')
        axes[1].set(xlabel='Mean pressure p′ (kPa)', ylabel='Deviator q (kPa)')
        axes[2].set(xlabel='Axial compression (%)',
                       ylabel='Excess pressure (kPa)' if excess is not None else 'Axial pressure (kPa)')
        finish(fig, out, key, [NG, PX], top=.83, bottom=.16)
    # Store only the screen quantities here. All points remain in data.zip.
    data = {}
    for key, (raw, pl, v, excess) in lab.items():
        a = v[:, :, :6].mean(axis=1)
        arr = [*pq(a), *pq(pl), -a[:,1], -pl[:,1], a[:,3], pl[:,3]]
        if excess is not None:
            arr.extend(excess.T)
        data[key] = np.round(arr, 7).tolist()
    (out/'paths.js').write_text('window.numgeoPaths='+json.dumps(data, separators=(',', ':'))+';\n',
                                encoding='utf-8')


def boundaryplots(out, col, hold, roads):
    tutorial = Path(__file__).resolve().parents[1]/'docs'/'benchmarks'/'tutorial25.csv'
    tet = np.genfromtxt(tutorial, delimiter=',', names=True)
    brick = roads['drained', NG]
    plaxis = roads['drained', PX]
    fig, axes = plt.subplots(1, 2, figsize=(10.2, 4.4))
    for ax, title, field, field3d, sign in [
            (axes[0], 'A  ·  Centre settlement (mm)', 'centre_settlement_mm', 'centre_uz_m', -1),
            (axes[1], 'B  ·  Toe movement (mm)', 'toe_outward_mm', 'toe_ux_m', 1)]:
        grid(ax, 4)
        ax.set_ylabel(title)
        ax.set_xlabel('Elapsed time (days)')
        ax.set_xticks(range(8))
        ax.set_xlim(-.12, 7.55)
        for start in [0, 2]:
            ax.axvspan(start, start+1, color='#f8ede3')
        ax.plot(tet['day'], tet[field], c=CLAY, lw=2.6, label='numgeo · Tutorial 25')
        ax.plot(brick['days'], sign*1000*brick[field3d], c=WATER, ls='--', lw=2.3, label='numgeo · bricks')
        trace(ax, PX, plaxis['days'], sign*1000*plaxis[field3d])
        ax.lines[-1].set_markevery(sorted(set(range(0, len(plaxis), 3)) | {len(plaxis)-1}))
    fig.legend(handles=axes[0].lines, loc='upper center', ncol=3, frameon=False, bbox_to_anchor=(.5, 1.01))
    finish(fig, out, 'road-mesh-comparison', [], top=.85)
    fig, axes = plt.subplots(1, 2, figsize=(10.2, 4.3))
    for j, ax in enumerate(axes):
        grid(ax)
        for name, a in [(NG, col[40]), (PX, col[PX])]:
            trace(ax, name, a[:,0], a[:,j+1], step=7 if name==PX else None)
        ax.set_xlabel('Elapsed time (days)')
        ax.set_ylabel(['Surface settlement (mm)', 'Base excess pressure (kPa)'][j])
        ax.set_xlim(-.35, 18.4)
        ax.set_xticks([0, 3, 6, 9, 12, 15, 18])
    finish(fig, out, 'column', [NG, PX], top=.85)
    fig, ax = plt.subplots(figsize=(8, 3.9))
    grid(ax)
    for k, label in zip((NG, 'SS', 'SSC'), (NG, PX, 'PLAXIS Creep')):
        t, y = hold[k]
        trace(ax, label, t[399:], y[399:])
    ax.set_xscale('log')
    ax.set_xticks([1, 2, 5, 10, 20, 50, 100], ['1','2','5','10','20','50','100'])
    ax.set(xlabel='Elapsed time (days)   ·   log scale', ylabel='Axial compression (%)')
    finish(fig, out, 'hold', [NG, PX, 'PLAXIS Creep'], top=.85)
    for case in ('plain', 'drained', 'matched'):
        fig, axes = plt.subplots(3, 1, figsize=(8.25, 7.7), sharex=True)
        for j, label in enumerate(['Settlement (mm)', 'Toe motion (mm)', 'Excess (kPa)']):
            ax = axes[j]
            grid(ax, 3)
            for x1, x2 in ([(0, 1), (2, 3)] if case=='drained' else [(0, 2), (32, 33)]):
                ax.axvspan(x1, x2, color='#f8ede3')
            for name in (NG, PX):
                h = roads[case, name]
                y = [-h['centre_uz_m']*1000, h['toe_ux_m']*1000, h['probe_kPa']][j]
                trace(ax, name, h['days'], y, step=3)
            ax.set_ylabel(label)
        axes[-1].set_xlabel('Elapsed time (days)')
        finish(fig, out, case, [NG, PX], top=.92, bottom=.08)


def render(out, lab, pairs, col, hold, roads):
    pairplots(out, pairs)
    soilplots(out, lab)
    boundaryplots(out, col, hold, roads)
