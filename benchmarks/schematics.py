# Author: Jan Machacek, jan-machacek@outlook.com
"""Draw the benchmark boundary conditions and loading paths in SVG.

All source coordinates in the road diagrams are in metres. Only the examples
of imposed cube deformation exaggerate the movement. No external dependencies.
"""
import csv
import json
import math
import zipfile
from pathlib import Path
from html import escape

OUT = Path(__file__).resolve().parents[1] / 'docs' / 'benchmarks'
INK, MUTED, COPPER = '#2e2d43', '#57586b', '#a05023'
WATER, TINT = '#00748a', '#d2e7e9'
SAND, PEAT, CLAY = '#e8cc94', '#b69b76', '#5c697d'
PAPER, DIV, LIGHT = '#faf9f6', '#d7d4ce', '#ece7df'
FILL, UPPER = '#d2925b', '#e7af7d'
WHITE = '#ffffff'
W = 1040


def pt(q):
    return ' '.join(f'{x:.2f},{y:.2f}' for x, y in q)


class Diagram:
    def __init__(self, title, description, height, width=W):
        self.items = [
            '<!-- Author: Jan Machacek -->',
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
            f'viewBox="0 0 {width} {height}" role="img" aria-labelledby="name description">',
            f'<title id="name">{escape(title)}</title><desc id="description">{escape(description)}</desc>',
            '<g stroke-linecap="round" stroke-linejoin="round" font-family="Segoe UI, Arial, sans-serif">']
        self.rect(0, 0, width, height, PAPER)

    def save(self, stem):
        self.items.extend(['</g>', '</svg>'])
        (OUT / (stem + '.svg')).write_bytes(('\n'.join(self.items) + '\n').encode())

    def text(self, x, y, msg, n=23, color=INK, bold=False, align='start', turn=0):
        rotation = f' transform="rotate({turn} {x} {y})"' if turn else ''
        weight = 700 if bold else 400
        self.items.append(f'<text x="{x}" y="{y}" text-anchor="{align}" font-size="{n}" '
                          f'font-weight="{weight}" fill="{color}"{rotation}>{escape(msg)}</text>')

    def center(self, x, y, msg, n=23, color=INK, bold=False):
        self.text(x, y, msg, n, color, bold, 'middle')

    def rect(self, x, y, w, h, fill, border='none', lw=1.6, r=0):
        self.items.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" '
                          f'fill="{fill}" stroke="{border}" stroke-width="{lw}"/>')

    def circle(self, x, y, r, color, stroke='none', lw=2):
        self.items.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}" '
                          f'stroke="{stroke}" stroke-width="{lw}"/>')

    def poly(self, coords, fill, stroke=INK, lw=2):
        self.items.append(f'<polygon points="{pt(coords)}" fill="{fill}" stroke="{stroke}" stroke-width="{lw}"/>')

    def trace(self, coords, color=INK, lw=2, dash=''):
        extra = f' stroke-dasharray="{dash}"' if dash else ''
        self.items.append(f'<polyline points="{pt(coords)}" fill="none" stroke="{color}" stroke-width="{lw}"{extra}/>')

    def line(self, x, y, u, v, color=INK, lw=2, dash=''):
        self.trace([(x, y), (u, v)], color, lw, dash)

    def arrow(self, x, y, u, v, color=COPPER, lw=3, size=12):
        a = math.atan2(v-y, u-x)
        dx, dy = size*math.cos(a), size*math.sin(a)
        self.line(x, y, u-.45*dx, v-.45*dy, color, lw)
        self.poly([(u, v), (u-dx+.42*dy, v-dy-.42*dx), (u-dx-.42*dy, v-dy+.42*dx)], color, color, 1)

    def dim(self, x, u, y, msg, n=21):
        self.line(x, y, u, y, MUTED, 1.5)
        for a in (x, u):
            self.line(a, y-7, a, y+7, MUTED, 1.8)
        self.center((x+u)/2, y-11, msg, n, MUTED, True)

    def vdim(self, x, y, v, msg):
        self.line(x, y, x, v, MUTED, 1.5)
        for a in (y, v):
            self.line(x-6, a, x+6, a, MUTED, 1.8)
        self.text(x-12, (y+v)/2+7, msg, 21, MUTED, True, 'end')

    def fixed(self, x, u, y):
        self.line(x, y, u, y, INK, 3)
        for j in range(int((u-x)/11)):
            a = x+11*j
            self.line(a+9, y+1, a, y+11, INK, 1.45)

    def rollers(self, x, y, v, side=1, count=5):
        self.line(x+side*15, y, x+side*15, v, INK, 2)
        for j in range(count):
            self.circle(x+side*7.5, y+(j+.5)*(v-y)/count, 6, PAPER, INK, 1.8)

    def pin(self, x, y, letter, col=INK, radius=15):
        self.circle(x, y, radius, col, WHITE, 2.5)
        self.center(x, y+6.6, letter, 18, WHITE, True)

    def kicker(self, x, y, msg):
        self.text(x, y, msg.upper(), 19, COPPER, True)


def road_section():
    f = Diagram('Road embankment with vertical drains', 'Dimensioned section of the first 28 m. '
                'Two lifts over peat, clay and sand. A is centre settlement, B outward toe movement '
                'and C pore pressure. The ten projected drains end at the top of the sand.', 687)
    X = lambda x: 97+32*x
    Z = lambda z: 238-32*z
    f.kicker(33, 36, 'Road section   /   first 28 m')
    f.text(995, 36, 'Undeformed geometry  ·  metres', 20, MUTED, False, 'end')
    f.dim(X(0), X(8), 85, '8 m crest')
    f.dim(X(8), X(20), 85, '12 m slope run')
    for x, z in [(0, 4), (8, 4), (20, 0)]:
        f.line(X(x), 93, X(x), Z(z), MUTED, 1.5, '4 5')
    for base, top, color in [(0, 2, FILL), (2, 4, UPPER)]:
        f.poly([(X(0), Z(base)), (X(20-3*base), Z(base)),
                (X(20-3*top), Z(top)), (X(0), Z(top))], color)
        f.text(121, Z(base+1)+7, f'Lift {1+base//2}   ·   2 m', 22, INK, True)
    f.text(514, 139, '1 vertical / 3 horizontal', 21, MUTED)
    f.line(592, 149, 565, Z(1.8), MUTED, 1.7)
    f.text(X(20)+34, 196, 'Toe at 20 m', 22, INK, True)
    f.line(X(20)+28, 202, X(20)+4, 223, INK, 1.8)
    for z, h, name, fill in [(0, 3, 'Peat', PEAT), (-3, 3, 'Clay', CLAY), (-6, 4, 'Sand', SAND)]:
        f.rect(X(0), Z(z), 896, 32*h, fill, INK)
        f.text(951, Z(z-h/2)+17, f'{name}   {h} m', 24, WHITE if z == -3 else INK, True, 'end')
    f.line(X(0), Z(-1), X(28), Z(-1), '#165268', 2.6, '12 6')
    f.rect(748, 252, 235, 31, PAPER, r=4)
    f.center(865, 274, 'Water table  −1 m', 20, WATER, True)
    for x in range(1, 21, 2):
        f.line(X(x), Z(0), X(x), Z(-6), WHITE, 6.4)
        f.line(X(x), Z(0), X(x), Z(-6), WATER, 2.9)
        f.circle(X(x), Z(0), 4, WATER, WHITE, 1.6)
    f.text(138, 493, '10 drains  ·  6 m deep  ·  2 m spacing', 22, INK, True)
    f.arrow(X(7), 465, X(7), Z(-6)+4, WATER, 2.4, 10)
    f.text(961, 540, 'Domain extends to 60 m  →', 21, INK, False, 'end')
    f.fixed(X(0), X(28), Z(-10))
    f.text(50, 79, 'z', 20, INK, True, 'middle')
    for z in [4, 2, 0, -3, -6, -10]:
        f.line(85, Z(z), 95, Z(z), INK, 1.7)
        f.text(75, Z(z)+7, str(z).replace('-', '−'), 21, INK, False, 'end')
    for tag, x, z, col in [('A', 0, 0, COPPER), ('B', 20, 0, COPPER), ('C', .7, -3, WATER)]:
        f.pin(X(x), Z(z), tag, col)
    f.arrow(X(0), Z(0)+18, X(0), Z(0)+61, INK, 3, 13)
    f.arrow(X(20)+20, Z(0), X(20)+81, Z(0), INK, 3, 13)
    for x, tag, label, col in [(49,'A','Centre settlement',COPPER),(396,'B','Toe movement',COPPER),(715,'C','Pore pressure',WATER)]:
        f.pin(x, 615, tag, col)
        f.text(x+26, 623, label, 22, INK, True)
    f.text(34, 663, 'Monitors at y = 0 m. Drains projected from the plane at y = 1 m.', 20, MUTED)
    f.save('road-section')


def road_boundaries():
    f = Diagram('Drain layout and boundary conditions', 'Plan of the ten drains and front-edge monitors. '
                'Full 60 m domain with horizontal restraints, fixed base and prescribed pore pressure.', 690)
    f.kicker(35, 38, 'Plan   /   first 22 m')
    f.text(1005, 38, 'Drain row at mid-width', 21, MUTED, False, 'end')
    x = lambda v: 91+40*v
    f.rect(x(0), 114, 880, 80, LIGHT, INK, 2)
    f.rect(x(0), 114, 800, 80, '#e6c6a9', INK, 1.6)
    f.rect(x(0), 114, 320, 80, UPPER, INK, 1.6)
    f.line(x(0), 154, x(20), 154, WATER, 1.7, '5 5')
    for v in range(1, 21, 2):
        f.circle(x(v), 154, 7, WATER, WHITE, 2)
    f.dim(x(1), x(3), 91, '2 m')
    f.dim(x(3), x(19), 91, 'Ten ideal drains at x = 1, 3, …, 19 m')
    f.vdim(76, 114, 194, '2 m')
    f.circle(x(0), 194, 7, COPPER, WHITE, 2)
    f.circle(x(.7), 194, 7, WATER, WHITE, 2)
    f.circle(x(20), 194, 7, COPPER, WHITE, 2)
    for label, x1, x2, y1, col in [('A',x(0),79,231,COPPER),('C',x(.7),143,231,WATER),('B',x(20),891,231,COPPER)]:
        f.line(x1, 202, x2, y1, col, 1.7)
        f.pin(x2, y1, label, col)
    f.text(193, 239, 'Measurements on the front face  ·  y = 0 m', 21, MUTED)
    f.line(34, 275, 1006, 275, DIV, 2)
    f.kicker(35, 312, 'Full domain   /   boundary conditions')
    X = lambda z: 80+14.7*z
    Z = lambda z: 427-14.7*z
    f.poly([(X(0), Z(0)), (X(0), Z(4)), (X(8), Z(4)), (X(20), Z(0))], UPPER)
    for z, h, color in [(0,3,PEAT),(-3,3,CLAY),(-6,4,SAND)]:
        f.rect(X(0), Z(z), 882, 14.7*h, color, INK, 1.5)
    f.dim(X(0), X(60), 347, '60 m')
    f.rollers(X(0), Z(4), Z(-10), -1, 8)
    f.rollers(X(60), Z(0), Z(-10), 1, 6)
    f.fixed(X(0), X(60), Z(-10))
    f.trace([(X(0), Z(0)), (X(60), Z(0)), (X(60), Z(-10)), (X(0), Z(-10))], WATER, 5)
    for v in range(1,21,2):
        f.line(X(v), Z(0), X(v), Z(-6), '#bce6ed', 3)
    f.text(407, 411, 'Ground surface, base and far face', 22, WATER, True)
    f.center(601, 501, 'Normal displacement fixed on vertical sides', 21, WHITE, True)
    f.center(601, 552, 'Base fixed in all directions', 21, INK, True)
    f.line(47, 624, 109, 624, WATER, 5)
    f.text(130, 632, 'Water pressure held at its initial value', 22, INK, True)
    f.text(46, 668, 'The same hydraulic constraint applies to the drain lines in the two drained cases.', 20, MUTED)
    f.save('road-boundaries')


def schedule():
    f = Diagram('Construction and consolidation schedules', 'Numbers on the left are days for lift one, '
                'pause and lift two. The bars use elapsed days. Circle and diamond show the respective stops.', 517)
    f.kicker(34, 40, 'Three schedules   /   structured mesh')
    f.rect(37, 69, 25, 18, COPPER)
    f.text(75, 86, 'Placing fill', 20)
    f.rect(211, 69, 25, 18, '#e5c992')
    f.text(248, 86, 'Pause', 20)
    f.rect(349, 69, 25, 18, TINT)
    f.text(386, 86, 'Final hold', 20)
    f.circle(590, 79, 7, INK)
    f.text(608, 86, 'numgeo stop', 20)
    f.poly([(817,69),(826,78),(817,87),(808,78)], WHITE, WATER, 3)
    f.text(836, 86, 'PLAXIS stop', 20)
    X = lambda v: 267+v*12.1
    for v in range(0,61,10):
        f.line(X(v), 123, X(v), 425, DIV, 1.5)
        f.center(X(v), 455, str(v), 20, MUTED)
    with zipfile.ZipFile(OUT/'data.zip') as archive:
        stream = archive.read('stage-comparison.csv').decode('utf-8').splitlines()
        stops = {row['case']: row for row in csv.DictReader(stream) if row['phase']=='4'}
    for j,(key,label,times) in enumerate([('drained','Rapid · drains',[1,1,1]), ('plain','No drains',[2,30,1]), ('matched','Matched · drains',[2,30,1])]):
        y=165+104*j
        f.text(35,y-3,label,23,INK,True)
        f.text(35,y+25,' / '.join(map(str,times))+' days',20,MUTED)
        t=0
        for duration,color in zip(times,[COPPER,'#e5c992',COPPER]):
            f.rect(X(t),y-13,duration*12.1,26,color)
            t+=duration
        g,p = [float(stops[key][prefix+'_days']) for prefix in ('numgeo','plaxis')]
        f.rect(X(t),y-13,X(p)-X(t),26,TINT)
        f.circle(X(g), y-12, 7, INK)
        v=X(p)
        f.poly([(v,y+2),(v+9,y+11),(v,y+20),(v-9,y+11)], WHITE, WATER, 3)
        left=p<40
        f.text(X(p)+24 if left else X(p)-8,y+7 if left else y-29,
               f'{g:.2f} / {p:.2f} d',20,INK,True,'start' if left else 'end')
    f.text(990,494,'Elapsed time (days)',21,MUTED,False,'end')
    f.save('road-schedules')


def column():
    f=Diagram('Confined consolidation of a clay column', 'A 20 kPa load acts on 2 m of saturated clay. '
              'Drainage only through the top. Measure settlement at the top and excess pressure at the base.', 686)
    f.kicker(33,38,'Column   /   plane strain')
    f.kicker(534,38,'Initial state')
    f.line(495,28,495,660,DIV,1.8)
    f.center(214,88,'20 kPa surcharge',24,COPPER,True)
    f.line(116,109,312,109,COPPER,3)
    for x in range(120,316,32):f.arrow(x,109,x,155,COPPER,3)
    f.rect(117,166,194,388,CLAY,INK,2.4)
    for i in range(1,40):
        y=166+i*9.7
        f.line(118,y,310,y,'#8190a3',.9)
    f.vdim(77,166,554,'2 m')
    f.rollers(117,166,554,-1,10)
    f.rollers(311,166,554,1,10)
    f.fixed(117,311,554)
    f.line(117,166,311,166,WATER,5)
    for x in (167,231,295):
        f.arrow(x,226,x,131,'#90e3e5',4,13)
        f.arrow(x,166,x,131,WATER,3.8,13)
    f.center(214,302,'Saturated',25,WHITE,True)
    f.center(214,334,'clay',25,WHITE,True)
    f.center(214,415,'40 layers',21,WHITE)
    f.center(214,447,'e₀ = 1',21,WHITE)
    f.pin(117,166,'A',COPPER)
    f.pin(117,554,'B',WATER)
    f.text(342,163,'Drained',20,WATER,True)
    f.text(342,189,'Δu = 0',21,WATER)
    f.text(349,319,'Lateral',21,MUTED)
    f.text(349,346,'strain = 0',21,MUTED)
    f.line(335,361,316,378,MUTED,1.8)
    f.text(342,520,'Sealed',21,INK,True)
    f.text(342,548,'Fixed base',20,MUTED)
    f.dim(117,311,604,'1 m')
    f.pin(55,648,'A',COPPER)
    f.text(80,656,'Settlement',20,INK,True)
    f.pin(242,648,'B',WATER)
    f.text(267,656,'Base pressure',20,INK,True)
    f.text(536,84,'Pressure (kPa)',21,MUTED)
    f.trace([(613,325),(613,118),(964,118)],INK,2)
    for x,num in [(613,0),(788,10),(964,20)]:
        f.line(x,111,x,125,INK,1.8)
        f.center(x,102,str(num),19,MUTED)
    f.line(613,325,964,325,DIV,2,'5 5')
    f.text(599,140,'0 m',20,MUTED,False,'end')
    f.text(599,332,'2 m',20,MUTED,False,'end')
    for x,col,val in [(894,COPPER,'16'),(964,WATER,'20')]:
        f.line(613,118,x,325,col,4)
        f.circle(x,325,6,col)
        f.center(x,358,val,21,col,True)
    f.line(543,391,580,391,COPPER,4)
    f.text(595,399,'Vertical effective pressure',21,INK)
    f.line(543,427,580,427,WATER,4)
    f.text(595,435,'Pore water pressure',21,INK)
    f.kicker(534,495,'Surcharge history')
    f.trace([(590,531),(590,615),(993,615)],INK)
    f.trace([(590,615),(718,543),(978,543)],COPPER,4.2)
    f.line(718,547,718,614,MUTED,1.5,'5 6')
    f.text(577,552,'20',20,COPPER,True,'end')
    f.text(585,646,'0',20,MUTED)
    f.center(718,646,'0.1 d',20,MUTED,True)
    f.center(859,585,'Hold at 20 kPa',21,INK,True)
    f.save('column-system')


def hold():
    f=Diagram('Drained oedometer hold', 'One brick with fixed transverse strains. Increase vertical '
              'effective compression over one day. Observe the response on days 1, 10 and 100.', 455)
    f.kicker(34,40,'Drained hold   /   zero lateral strain')
    f.center(214,94,'100 → 120 kPa',26,COPPER,True)
    f.line(112,114,316,114,COPPER,2.8)
    for x in (114,164,214,264,314):f.arrow(x,114,x,150)
    f.rect(105,157,218,191,CLAY,INK)
    f.rollers(105,157,348,-1)
    f.rollers(323,157,348)
    f.fixed(105,323,348)
    f.center(214,231,'Clay',27,WHITE,True)
    f.center(214,270,'Δu = 0',24,WHITE)
    f.center(214,398,'Measure axial strain',22,INK,True)
    f.line(411,75,411,416,DIV,1.8)
    f.text(458,96,'Vertical effective pressure (kPa)',25,INK,True)
    f.trace([(534,142),(534,325),(993,325)],INK,2)
    f.text(516,170,'120',20,MUTED,False,'end')
    f.text(516,279,'100',20,MUTED,False,'end')
    f.rect(822,134,155,190,TINT)
    f.trace([(534,272),(678,162),(977,162)],COPPER,4)
    for x,t in [(534,0),(678,1),(822,10),(977,100)]:
        y=272 if t==0 else 162
        f.circle(x,y,6,COPPER)
        f.line(x,y+8,x,323,MUTED,1.5,'4 5')
        f.center(x,354,str(t),20,MUTED)
    f.center(900,241,'Creep',21,WATER,True)
    f.center(900,269,'check',21,WATER,True)
    f.text(991,398,'Day  ·  stage lengths drawn equally',21,MUTED,False,'end')
    f.save('hold-system')


def cube(f,x,y,layers=1,axis='z',dots=True,L=200,depth=64):
    # Oblique parallel projection. Front plane at zero transverse coordinate.
    def p(i,j,k):
        return x+L*i+depth*j,y-L*k-depth*.56*j
    def face(indices,color):
        f.poly([p(*idx) for idx in indices],color)
    face([(0,0,1),(1,0,1),(1,1,1),(0,1,1)],'#eee0ca')
    face([(1,0,1),(1,1,1),(1,1,0),(1,0,0)],'#bc9c78')
    face([(0,0,0),(1,0,0),(1,0,1),(0,0,1)],'#e4c69a')
    if layers==2:
        f.trace([p(0,0,.5),p(1,0,.5),p(1,1,.5)],INK,2.4)
        f.trace([p(0,0,.5),p(0,1,.5),p(1,1,.5)],MUTED,1.5,'4 4')
    if dots:
        a=(1-1/math.sqrt(3))/2
        for ip in range(layers):
            for i in [a,1-a]:
                for j in [a,1-a]:
                    for k in [a,1-a]:
                        f.circle(*p(i,j,(ip+k)/layers),5.6,INK if j<.5 else '#7e6351',WHITE,1.2)
    for k in range(layers+1):
        for i,j in [(0,0),(1,0),(1,1),(0,1)]:
            if k==0 and (i,j)==(0,1):continue
            f.circle(*p(i,j,k/layers),5,WHITE if k*2!=layers else COPPER,INK,1.7)
    return p


def pair():
    f=Diagram('Equivalent meshes for the solver comparison', 'Two stacked C3D8 elements compared with a '
              'single U8 solid brick under identical end displacements or tractions.', 509)
    f.kicker(35,38,'CalculiX   /   UMAT')
    f.kicker(556,38,'Native numgeo')
    f.text(35,82,'2 × C3D8',30,INK,True)
    f.text(556,82,'1 × U8-SOLID-3D',30,INK,True)
    f.line(521,27,521,478,DIV,1.8)
    for x,layers in [(116,2),(635,1)]:
        p=cube(f,x,363,layers=layers)
        f.vdim(x-24,163,363,'1 m')
        f.dim(x,x+200,411,'1 m')
        f.text(x+299,318,'1 m',20,MUTED,False,'middle')
        f.line(x+279,322,x+244,341,MUTED,1.5)
        f.circle(x-55,453,6,INK)
        f.text(x-36,461,f'{layers*8} integration points',23,INK,True)
    f.trace([(380,227),(403,205),(481,205)],COPPER,2)
    f.text(400,190,'Free in z',20,COPPER,True)
    f.save('solver-meshes')


def control(tests=True):
    label='drained and undrained triaxial tests' if tests else 'the drained solver comparison'
    f=Diagram('Triaxial compression', 'Boundary conditions for '+label+'. Axial displacement with '
              'constant pressure on the two free transverse faces. The opposite faces are symmetry planes.',539)
    f.kicker(34,38,'SoilTest specimen' if tests else 'UMAT specimen')
    f.kicker(541,38,'Drainage conditions' if tests else 'Two finite-element runs')
    f.line(506,28,506,508,DIV,1.8)
    f.center(238,91,'Prescribed axial shortening',23,COPPER,True)
    p=cube(f,123,413,1 if tests else 2,dots=False,L=205,depth=63)
    for i in range(4):
        x,y=p(.12+i*.25,.45,1)
        f.arrow(x,y-69,x,y-5,COPPER,3.7,14)
    for k in [.18,.49,.80]:
        x,y=p(1,.50,k)
        f.arrow(x+107,y,x+14,y,COPPER,3.6,14)
    f.text(470,195,'100 kPa',20,COPPER,True,'end')
    f.rollers(123,208,413,-1)
    f.fixed(123,328,413)
    f.text(116,466,'Symmetry on three faces',21,INK,True)
    f.text(116,500,'Unit cube  ·  small strain',20,MUTED)
    f.arrow(58,406,58,327,INK,2.6,11)
    f.arrow(58,406,93,406,INK,2.6,11)
    f.center(58,314,'y' if tests else 'z',22,INK,True)
    f.center(89,434,'x',21,INK,True)
    f.center(226,303 if tests else 348,'100 kPa',24,INK,True)
    f.center(226,335 if tests else 379,'initial pressure',19)
    if tests:
        f.text(545,100,'Drained  ·  CD',29,INK,True)
        f.text(545,140,'Lateral effective stress stays at 100 kPa.',22)
        f.text(545,177,'One solid brick  ·  eight points',21,MUTED)
        f.line(547,213,995,213,DIV)
        f.text(545,266,'Undrained  ·  CU',29,INK,True)
        f.text(545,306,'Lateral total stress stays at 100 kPa.',22)
        f.text(545,343,'Water cannot leave the specimen.',22)
        f.text(545,380,'One coupled brick  ·  one point',21,MUTED)
        f.rect(542,415,456,81,TINT,r=6)
        f.text(562,448,'Track excess pressure at node 1',22,WATER,True)
        f.text(562,477,'and effective stress in the element.',21)
        f.pin(123,413,'1',WATER)
    else:
        f.text(542,97,'2% compression in z',29,INK,True)
        f.text(542,139,'200 increments at fixed confinement',21,MUTED)
        f.text(542,203,'CalculiX',24,COPPER,True)
        f.text(542,239,'Apply 100 kPa on the x and y faces.',21)
        f.text(542,298,'numgeo',24,COPPER,True)
        f.text(542,334,'Apply 25 kN at each of four corners',21)
        f.text(542,364,'per loaded face of the 1 m cube.',21)
        f.rect(541,414,457,81,LIGHT,r=6)
        f.text(562,447,'Compare q and cap pressure',22,INK,True)
        f.text(562,477,'at the same axial strain.',21)
    f.save('soiltest-system' if tests else 'triaxial-system')


def glyph(f,x,y,l,kind):
    dx,dy,shift={'iso':(.14,.14,0),'oed':(0,.19,0),'mixed':(.07,.17,.22),
                 'dss':(0,0,.24),'comp':(-.075,.18,0),'ext':(.09,-.14,0)}[kind]
    # The dashed line marks the starting profile. Horizontal and vertical
    # components are illustrative, not the numerical strain magnitudes.
    f.trace([(x,y),(x+l,y),(x+l,y+l),(x,y+l),(x,y)],MUTED,1.9,'5 5')
    left=x+l*dx
    right=x+l*(1-dx)
    top=y+l*dy
    f.poly([(left,y+l),(right,y+l),(right+shift*l,top),(left+shift*l,top)],'#dbcbad',INK,2.1)
    if kind=='oed':
        f.rollers(x,y,y+l,-1,4)
        f.rollers(x+l,y,y+l,1,4)
    if kind in ('oed','iso','mixed','comp','ext'):
        for q in [.26,.54,.82]:
            a=x+q*l
            if kind=='ext':
                f.arrow(a,y+9,a,top-11,COPPER,3,11)
            else:
                f.arrow(a,y-24,a,top-5,COPPER,3,11)
    if kind in ('dss','mixed'):
        t = y-32 if kind=='mixed' else top-14
        f.arrow(x+.05*l,t,x+(1+shift)*l+10,t,COPPER,3.8,14)
    if kind in ('iso','comp','ext'):
        for z in [.40,.71]:
            f.arrow(x-28,y+z*l,left-4,y+z*l,COPPER)
            f.arrow(x+l+28,y+z*l,right+4,y+z*l,COPPER)
    f.fixed(left,right,y+l)


def paths():
    f=Diagram('Examples of imposed loading', 'Six idealised load diagrams. Dashed outlines indicate the '
              'initial profiles. The numerical displacement amplitudes differ between materials.',625)
    f.kicker(33,38,'Loading modes   /   schematic deformations')
    for j,(kind,tag,msg) in enumerate([('iso','Isotropic','All three axes shorten'),('oed','Confined','No lateral strain'),
                 ('dss','Simple shear','Constant volume'),('comp','Compression','Axial shortening'),
                 ('ext','Extension','Axial elongation'),('mixed','Mixed','Compression and shear')]):
        x=175+j%3*346
        y=104+j//3*270
        glyph(f,x-60,y,120,kind)
        f.center(x,y+172,tag,25,INK,True)
        f.center(x,y+205,msg,20,MUTED)
    f.line(41,333,998,333,DIV,1.5)
    f.line(340,76,340,306,DIV,1.5)
    f.line(693,76,693,306,DIV,1.5)
    f.line(340,351,340,570,DIV,1.5)
    f.line(693,351,693,570,DIV,1.5)
    f.line(50,602,112,602,MUTED,2,'5 5')
    f.text(127,609,'Initial outline',19,MUTED)
    f.text(330,609,'Displacements exaggerated for clarity',19,MUTED)
    f.save('loading-modes')


def cycle():
    f=Diagram('Isotropic compression and unloading', 'Three equal normal strains reach 0.20 percent '
              'at increment 100 and fall to 0.19 percent at increment 120. Engineering shear is zero.',445)
    f.kicker(35,38,'Equal compression along x, y and z')
    p=cube(f,102,344,L=173,depth=56,dots=False)
    for t in [.18,.52,.86]:
        x,y=p(t,.45,1)
        f.arrow(x,y-54,x,y-6)
        x,y=p(1,.5,t)
        f.arrow(x+76,y,x+12,y)
        x,y=p(t,0,.47)
        f.arrow(x-35,y+39,x,y)
    f.center(215,402,'γ = 0 on all three planes',21,INK,True)
    f.line(443,82,443,407,DIV,2)
    f.text(477,100,'Compression per axis (%)',24,INK,True)
    f.rect(892,159,78,185,'#ede2d3')
    f.trace([(552,151),(552,344),(988,344)],INK,2)
    f.trace([(552,344),(892,161),(970,170.15)],COPPER,4)
    for x,y,label in [(552,344,'0'),(892,161,'100'),(970,170.15,'120')]:
        f.circle(x,y,6,COPPER)
        f.center(x,377,label,20)
    f.text(534,168,'0.20',20,MUTED,False,'end')
    f.line(553,161,884,161,MUTED,1.6,'6 7')
    f.text(827,248,'0.19%',21,COPPER,True)
    f.trace([(895,240),(933,240),(970,178)],COPPER,1.7)
    f.text(971,416,'Increment',20,MUTED,False,'end')
    f.text(691,324,'Loading',20,INK,True)
    f.center(932,139,'Unload',20,INK,True)
    f.save('cycle-system')


def cases():
    cases=[
        ('clay_oed','oed','Clay   /   confined compression','Shorten the y direction by 4%.','Prevent both lateral strains.','Vertical pressure'),
        ('clay_dss','dss','Clay   /   simple shear','Move the top 50 mm in x.','Keep all normal strains at zero.','Shear stress'),
        ('clay_mixed','mixed','Clay   /   mixed loading','Shorten x by 0.3% and y by 1%.','Extend z by 0.2%. Apply 1% xy shear.','Shear stress'),
        ('peat_iso','iso','Peat   /   isotropic loading','Shorten all three axes by 1%.','Volumetric compression reaches 3%.','Mean pressure'),
        ('independent_dss','dss','Held-out material   /   shear','Start at 85 kPa. Move the top','40 mm in x at fixed volume.','Shear stress')]
    for file,kind,title,a,b,m in cases:
        f=Diagram(title,a+' '+b+' Deformation exaggerated.',335,470)
        f.center(235,37,title,22,INK,True)
        glyph(f,163,88,127,kind)
        f.center(235,269,a,21,INK)
        f.center(235,300,b,21,MUTED)
        f.save(file+'-system')


def path_shapes():
    """Export the four in-plane/normal strain histories for the moving unit cube."""
    geometry = {}
    with zipfile.ZipFile(OUT/'data.zip') as archive:
        stream = archive.read('paths.csv').decode('utf-8').splitlines()
        for record in csv.DictReader(stream):
            key = record['series']+'_'+record['path']
            ref = json.loads(archive.read('plaxis/'+key+'.json'))
            axes = ('Epsxx', 'Epsyy', 'Epszz', 'Gamxy')
            n = int(record['increments'])
            assert all(len(ref[axis]) == n+1 for axis in axes)
            # Extension positive. Engineering shear drawn as horizontal
            # displacement of the top relative to the bottom.
            strains = [[round(100*ref[axis][i], 7) for axis in axes] for i in range(1, n+1)]
            p0 = -sum(ref[name][0] for name in ('SigxxE','SigyyE','SigzzE'))/3
            geometry[key] = [round(p0, 5), strains]
    assert len(geometry) == 78 and sum(len(g[1]) for g in geometry.values()) == 13900
    payload = json.dumps(geometry, allow_nan=False, separators=(',', ':'))
    (OUT/'deformation.js').write_bytes(('window.numgeoDeformation='+payload+';\n').encode())


def thumbnails():
    # Text-free previews for the visual index. Detailed drawings are linked.
    for key in ('soiltest', 'column', 'road', 'solvers'):
        f = Diagram(key.title(), 'Illustration for the benchmark index.', 215, 460)
        if key == 'soiltest':
            p=cube(f,147,189,dots=False,L=133,depth=47)
            for i in (.15,.5,.85):
                x,y=p(i,.44,1)
                f.arrow(x,10,x,y-1,COPPER,3.8,11)
                x,y=p(1,.5,i)
                f.arrow(x+77,y,x+12,y,COPPER,3.8,11)
            f.fixed(147,280,189)
            f.rollers(147,56,189,-1)
        elif key == 'column':
            f.rect(138,53,80,150,CLAY,INK)
            for j in range(1,20):
                f.line(138,53+7.5*j,218,53+7.5*j,'#92a0b3',1)
            f.fixed(138,218,203)
            f.rollers(138,53,203,-1)
            f.rollers(218,53,203,1)
            f.line(138,53,218,53,WATER,4)
            for x in (143,178,213):
                f.arrow(x,10,x,48,COPPER,3,11)
            for x in (160,196):
                f.arrow(x,92,x,29,'#86e0e5',4,10)
                f.arrow(x,53,x,29,WATER,3,10)
            f.trace([(266,203),(266,53),(372,53)],INK,2)
            f.line(266,53,372,203,WATER,4)
            f.line(266,53,350.8,203,COPPER,4)
            for x,color in ((372,WATER),(350.8,COPPER)):
                f.circle(x,203,5,color)
        elif key == 'road':
            X=lambda x: 43+13.2*x
            Z=lambda z: 68-13.2*z
            for z,h,col in [(0,3,PEAT),(-3,3,CLAY),(-6,4,SAND)]:
                f.rect(X(0),Z(z),28*13.2,h*13.2,col,INK)
            for z,col in [(0,FILL),(2,UPPER)]:
                f.poly([(X(0),Z(z)),(X(20-3*z),Z(z)),(X(14-3*z),Z(z+2)),(X(0),Z(z+2))],col)
            f.line(X(0),Z(-1),X(28),Z(-1),WATER,2,'10 5')
            for j in range(1,21,2):
                f.line(X(j),Z(0),X(j),Z(-6),WHITE,4)
                f.line(X(j),Z(0),X(j),Z(-6),WATER,2)
            f.fixed(X(0),X(28),Z(-10))
        else:
            cube(f,49,178,2,L=116,depth=41)
            cube(f,257,178,1,L=116,depth=41)
        f.save('thumb-'+key)


def abaqus():
    f = Diagram('Two Abaqus/Standard test decks', 'Isotropic cycle in two bricks, and triaxial '
                'compression of a single axisymmetric element with a pressure on its outer face.', 565)
    f.kicker(34,39,'Isotropic cycle   /   2 × C3D8')
    f.kicker(550,39,'Triaxial   /   1 × CAX4')
    f.line(519,24,519,535,DIV,1.8)
    f.text(34,82,'Equal strain in x, y and z',25,INK,True)
    f.text(550,82,'Axisymmetric section',25,INK,True)
    p=cube(f,118,365,layers=2,L=182,depth=65)
    for t in (.15,.5,.85):
        x,y=p(t,.45,1)
        f.arrow(x,y-48,x,y-5)
        x,y=p(1,.5,t)
        f.arrow(x+97,y,x+19,y)
    f.vdim(91,183,365,'1 m')
    f.dim(118,300,402,'1 m')
    f.text(35,454,'Compress all axes to 0.20%.',22,INK,True)
    f.text(35,490,'Unload to 0.19%. Compare cap',21,MUTED)
    f.text(35,519,'and mean effective pressure.',21,MUTED)
    f.rect(658,171,194,194,'#e4c69a',INK,2)
    f.line(658,119,658,384,INK,2,'8 5 2 5')
    f.center(631,133,'Axis',20,MUTED,True)
    f.vdim(628,171,365,'1 m')
    f.dim(658,852,419,'Radius 1 m')
    f.center(777,116,'20 mm',20,COPPER,True)
    for x in (677,729,781,833):
        f.arrow(x,128,x,164,COPPER,3.4)
    f.text(872,192,'100 kPa',21,COPPER,True)
    for y in (213,260,307,354):
        f.arrow(975,y,857,y,COPPER,3.4)
    for a in ((1-1/math.sqrt(3))/2,(1+1/math.sqrt(3))/2):
        for b in ((1-1/math.sqrt(3))/2,(1+1/math.sqrt(3))/2):
            f.circle(658+a*194,171+b*194,6,INK,WHITE,1.4)
    for x in (680,730,780,830):
        f.circle(x,372,5.3,PAPER,INK,1.6)
    f.line(658,379,852,379,INK,2)
    f.text(550,454,'Hold radial pressure at 100 kPa.',22,INK,True)
    f.text(550,490,'Lower the top by 2% of the height.',21,MUTED)
    f.text(550,519,'Prevent vertical motion at the base.',21,MUTED)
    f.save('abaqus-system')


def downloads():
    names = ['soiltest-system','loading-modes','column-system','hold-system',
             'road-section','road-boundaries','road-schedules','solver-meshes',
             'triaxial-system','cycle-system','clay_oed-system','clay_dss-system',
             'clay_mixed-system','peat_iso-system','independent_dss-system','abaqus-system']
    with zipfile.ZipFile(OUT/'systems.zip', 'w', compression=zipfile.ZIP_DEFLATED) as z:
        for i,name in enumerate(names,1):
            # Stable timestamps for reproducible archives.
            z.writestr(zipfile.ZipInfo(f'{i:02}-{name}.svg'), (OUT/(name+'.svg')).read_bytes(),
                       compress_type=zipfile.ZIP_DEFLATED)
        z.writestr(zipfile.ZipInfo('README.txt'), (
            'Soft Soil in numgeo  |  Jan Machaček\n\n'
            '01–02  PLAXIS SoilTest specimen and loading modes\n'
            '03–04  2D coupled column and separate drained hold\n'
            '05–07  3D embankment, drains and schedules\n'
            '08–10  CalculiX UMAT and native numgeo specimens\n'
            '11–15  Three-solver comparisons\n'
            '16     Abaqus/Standard input decks\n\n'
            'Open the SVGs in a browser or a vector editor.\n'
            'https://j-machacek.github.io/numgeo-soft-soil/\n').encode('utf-8'))


def render():
    OUT.mkdir(exist_ok=True,parents=True)
    road_section()
    road_boundaries()
    schedule()
    column()
    hold()
    pair()
    control()
    control(False)
    cycle()
    paths()
    cases()
    abaqus()
    thumbnails()
    path_shapes()
    downloads()


if __name__ == '__main__':
    render()
