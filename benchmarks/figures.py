# Author: Jan Machacek, jan-machacek@outlook.com
"""Generate the benchmark figures from the verified histories."""
import tempfile
import zipfile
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
          PX: dict(c=PL, marker='D', ls='', mec=PL, mew=1.45, mfc='white', ms=6.0)}
styles['PLAXIS 3D'] = styles[PX]
styles['PLAXIS SoilTest'] = styles[PX]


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
    # Keep one static plot per deck in the download. The page shows selected tests.
    with tempfile.TemporaryDirectory() as tmp, zipfile.ZipFile(out/'soiltest-plots.zip', 'w') as archive:
        for key, (raw, pl, v, excess) in lab.items():
            n = len(pl)
            x = np.arange(1, n+1)*100/n
            shear = np.any(np.abs(raw['Gamxy']) > 1e-10)
            fig, axes = plt.subplots(1, 3, figsize=(12.4, 4.05))
            axes[0].set_title(key, loc='left')
            for i, (name, s) in enumerate([(NG, v[:, :, :6].mean(axis=1)), (PX, pl)]):
                p, q = pq(s)
                stress = s[:, 3] if shear else -s[:, 1]
                for ax, y in zip(axes, (p, q, excess[:, i] if excess is not None else stress)):
                    trace(ax, name, x, y)
            last = 'Shear stress' if shear else 'Axial pressure'
            for ax, label in zip(axes, ('Mean pressure p′', 'Deviator q',
                                        'Excess pore pressure' if excess is not None else last)):
                grid(ax, 4)
                ax.set(xlabel='Loading path completed (%)', ylabel=label+' (kPa)',
                       xlim=(-2.5, 102.5), xticks=range(0, 101, 20))
                # Avoid expanding round-off in a constant stress component to a full panel.
                low, high = ax.get_ylim()
                if high-low < .01:
                    mid = (low+high)/2
                    ax.set_ylim(mid-.005, mid+.005)
                marks = np.linspace(0, n-1, min(16, n), dtype=int)
                ax.lines[1].set_markevery(marks.tolist())
            finish(fig, Path(tmp), key, [NG, 'PLAXIS SoilTest'], top=.8, bottom=.16)
            name = key+'.svg'
            archive.writestr(zipfile.ZipInfo(name), (Path(tmp)/name).read_bytes(),
                             compress_type=zipfile.ZIP_DEFLATED)


def settlement(out, roads):
    """Compare the two readings at completion of filling and at the common end time."""
    fig, ax = plt.subplots(figsize=(8.6, 4.65))
    grid(ax)
    ax.set(xlim=(-.05, 7.55), ylim=(1110, -40), xticks=range(8),
           yticks=range(0, 1001, 250), xlabel='Elapsed time (days)',
           ylabel='Centre settlement (mm)')
    for day in (0, 2):
        ax.axvspan(day, day+1, color='#f8ede3')
    nt, ns = roads[NG][:, :2].T
    pt, ps = roads[PX][:, :2].T
    ax.plot(nt, ns, **styles[NG])
    ax.plot(pt, ps, color=PL, lw=1.35)
    marks = [i for i in range(0, len(pt), 4) if min(abs(pt[i]-k) for k in (1, 2, 3)) > .14]
    marks.extend(np.flatnonzero(np.isin(pt, (1, 2, 3))))
    ax.plot(pt, ps, markevery=sorted(set(marks)), **styles[PX])
    for day, left, title in [(3, 3.97, 'End of filling'), (pt[-1], 6.33, 'End of hold')]:
        # Both solvers saved these times. Use the actual samples for each annotation.
        n = ns[np.argmin(abs(nt-day))]
        p = ps[np.argmin(abs(pt-day))]
        ax.plot(day, p, **styles[PX])
        ax.plot(day, n, 'o', color=CLAY, ms=6)
        ax.plot([left, left, day, day], [453, 500, 582, p-48], color='#999eac', lw=1)
        ax.text(left, 105, title, ha='center', color=INK, fontsize=12, weight='bold')
        ax.text(left, 197, f'Day {day:.3f}' if day > 3 else 'Day 3',
                ha='center', color=GREY)
        for value, color, y in [(n, CLAY, 318), (p, PL, 413)]:
            ax.text(left+.12, y, f'{value:,.1f} mm', ha='center', color=color, weight='bold')
        ax.plot([left-.64, left-.46], [299, 299], **styles[NG])
        ax.plot(left-.55, 394, **styles[PX])
    finish(fig, out, 'tutorial25-settlement', [NG, 'PLAXIS 3D'], top=.87, bottom=.16)


def boundaryplots(out, col, roads):
    settlement(out, roads)
    fig, axes = plt.subplots(2, 1, figsize=(8.6, 5.85), sharex=True)
    monitors = [('B  ·  Outward toe movement', 'Movement (mm)', range(0, 201, 50)),
                ('C  ·  Excess pore pressure', 'Pressure (kPa)', range(0, 31, 10))]
    for j, (label, ylabel, ticks) in enumerate(monitors, 2):
        ax = axes[j-2]
        grid(ax, 4)
        ax.set_title(label, loc='left', fontsize=11.5, pad=5)
        ax.set_ylabel(ylabel)
        ax.set_yticks(ticks)
        ax.set_xlim(-.025, 7.5)
        ax.set_xticks(range(8))
        for start in [0, 2]:
            ax.axvspan(start, start+1, color='#f8ede3')
        for name in (NG, PX):
            h = roads[name]
            trace(ax, name, h[:, 0], h[:, j])
        # Include the phase endpoints even where automatic marker spacing would skip them.
        times = roads[PX][:, 0]
        marks = set(range(0, len(times), 3)) | {len(times)-1}
        marks.update(np.flatnonzero(np.isin(times, [1, 2, 3])))
        ax.lines[-1].set_markevery(sorted(marks))
    axes[-1].set_xlabel('Elapsed time (days)')
    finish(fig, out, 'tutorial25-plaxis', [NG, 'PLAXIS 3D'], top=.85, bottom=.11)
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


def toe_profiles(out):
    data = np.loadtxt(Path(__file__).resolve().parents[1]/'docs/benchmarks/tutorial25-toe.csv',
                      skiprows=1, delimiter=',')
    fig, axes = plt.subplots(1, 3, figsize=(10.7, 4.65), sharey=True)
    for ax, day in zip(axes, np.unique(data[:, 0])[[1, 2, 3]]):
        profile = data[data[:, 0] == day]
        ax.axhspan(0, 3, color='#f9f0e9')
        ax.axhline(3, color='#c0b8b1', lw=.9)
        ax.grid(axis='y', color='#e5e6eb', linewidth=.8)
        trace(ax, NG, profile[:, 2], profile[:, 1])
        trace(ax, PX, profile[:, 3], profile[:, 1], step=5)
        ax.set(xlim=(-10, 205), ylim=(6.2, -.2), xticks=[0, 50, 100, 150, 200],
               yticks=np.arange(7), title='Day '+format(day, '.4g'))
    axes[0].set_ylabel('Depth below toe (m)')
    axes[1].set_xlabel('Outward horizontal displacement (mm)')
    axes[0].text(100, 1.65, 'Peat', color=GREY)
    axes[0].text(100, 4.65, 'Clay', color=GREY)
    finish(fig, out, 'tutorial25-toe', [NG, 'PLAXIS 3D'], top=.795, bottom=.16)


def render(out, lab, pairs, col, roads):
    toe_profiles(out)
    pairplots(out, pairs)
    soilplots(out, lab)
    boundaryplots(out, col, roads)
