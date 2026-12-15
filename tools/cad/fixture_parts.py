"""Nominal jig, fixture and machine tooling layouts. Run fixture_parts.py [slug ...]."""
import re
import sys

from component import build
from configure_pairs import read
from enclosure_parts import box, drill, lengths, round_bar
from motion import CHROME, ROOT, STEEL, Part, run

CNC = ROOT.parent / 'cnc'
GROUPS = {
    'locating': ('Workpiece locators', 'Position a part from its holes, faces or outside diameter.'),
    'drill-jigs': ('Drilling & tapping jigs', 'Set out drill guides, depth stops and checking tools.'),
    'workholding': ('Clamps & vise accessories', 'Lay out a clamp stack or adapt a vise to a workpiece.'),
    'tooling': ('Machine tooling', 'Set up fixture plates, work supports and tool holders.'),
}
FAMILIES = {}


def family(group, slug, name, fields, rows, description, application, principle, tags, option=None):
    def register(make):
        keys = fields.split()
        FAMILIES[slug] = (group, name, make, [dict(zip(keys, values, strict=True)) for values in rows],
                          description, application, principle, tags.split(', '), option or keys[0])
        return make
    return register


def section(p, body, points, *, turn=False, cut=False):
    """World (X,Z) outline extruded symmetrically in Y or turned around Z."""
    offset = 0 if turn else '-Width/2'
    p.add('sketch.create', plane='XZ', offset=offset, name=body+' section')
    p.add('sketch.line', closed=True, infer=False,
          points=[[x, f'-({z})' if isinstance(z, str) else -z] for x, z in points])
    p.add('sketch.finish')
    if turn:
        target = dict(operation='cut', targets=[body]) if cut else dict(body_name=body)
        p.add('solid.revolve', axis='Z', name='Turn profile', **target)
    else:
        p.add('solid.extrude', distance='Width', name='Mill profile', body_name=body)


def steel(p, body, color=STEEL):
    p.finish(body, color)
    return p


def counterbore(p, body, x, y, height, label):
    drill(p, body, [x, y, -1], 'Hole', height+'+2 mm', label+' clearance')
    drill(p, body, [x, y, height+'-SeatDepth'], 'Seat', 'SeatDepth+1 mm', label+' screw seat')


def tapped_side(p, body, x, y, z, diameter, depth, axis, point, name):
    drill(p, body, [x, y, z], diameter, depth, name+' bore', axis)
    p.add('solid.thread', name=name+' thread', face=point, modeled=False, tip='both')


PIN_FIELDS = 'Diameter Pilot Projection Shank Shoulder'
PIN_ROWS = [(6, 8, 8, 12, 3), (8, 10, 10, 15, 4), (10, 12, 12, 18, 5), (12, 16, 15, 22, 6)]


def pin_blank(d, nose):
    p = Part(**d, R='Diameter/2', Collar='Pilot*.8', End='Shoulder+Projection', Bevel='Diameter*.08')
    section(p, 'Locator', [(0, '-Shank'), ('Pilot/2-Bevel', '-Shank'), ('Pilot/2', 'Bevel-Shank'),
                           ('Pilot/2', 0), ('Collar', 0), ('Collar', 'Shoulder'),
                           ('R', 'Shoulder'), *nose], turn=True)
    return p


SHORT_NOSE = [('R', 'End-Bevel'), ('R-Bevel', 'End'), (0, 'End')]


@family('locating', 'round-locating-pin', 'Round locating pin', PIN_FIELDS, PIN_ROWS,
        'Shouldered primary locator with a short lead chamfer and a ground cylindrical land.',
        'Set the first datum hole of a pallet or removable nest.',
        'Diameter fits the workpiece. Pilot fits the base. Projection starts above the shoulder.',
        'fixture pin, datum pin, установчий палець, базувальний палець')
def round_locator(d):
    return steel(pin_blank(d, SHORT_NOSE), 'Locator', CHROME)


@family('locating', 'diamond-locating-pin', 'Diamond locating pin', PIN_FIELDS+' Land',
        [(*r, r[0]*.3) for r in PIN_ROWS],
        'Secondary locator relieved on opposite sides to accommodate variation in hole spacing.',
        'Pair with a round locator on a two-hole fixture.',
        'The full locating diameter spans Y. Put the line between hole centers along X. Land sets the width left between flats.',
        'relieved locator, diamond pin, зрізаний палець, ромбічний палець')
def diamond(d):
    p = pin_blank(d, SHORT_NOSE)
    for x, side in [('Land/2', 'Right'), ('-Land/2-Diameter', 'Left')]:
        box(p, 'Locator', [x, '-R', 'Shoulder'], 'Diameter', 'Diameter', 'Projection+1 mm', side+' relief', 'cut')
    return steel(p, 'Locator', CHROME)


@family('locating', 'bullet-locating-pin', 'Bullet nose locating pin', PIN_FIELDS+' Lead',
        [(*r, r[0]*.8) for r in PIN_ROWS],
        'Long pilot nose with a two-stage taper and a full-diameter locating band.',
        'Guide a removable plate onto a nest before the datum faces meet.',
        'Lead consumes part of Projection. Keep a cylindrical length below the nose for final location.',
        'long lead pin, jig pin, напрямний палець, палець із заходом')
def bullet(d):
    p = pin_blank(d, [('R', 'End-Lead'), ('R*.78', 'End-Lead*.46'), ('R*.35', 'End-Lead*.1'),
                      ('R*.13', 'End'), (0, 'End')])
    return steel(p, 'Locator', CHROME)


@family('locating', 'conical-locator', 'Conical centering button', 'Diameter Tip Height Hole Seat SeatDepth',
        [(16, 10, 8, 3.4, 6, 3.3), (24, 14, 12, 4.5, 8, 4.5), (32, 18, 16, 6.6, 11, 6.5)],
        'Bolt-down center with a 90 degree included cone and a recessed fixing.',
        'Center an annular blank on its internal edge while laying out a fixture.',
        'Choose a blank bore between Tip and Diameter. Changing the diameters shifts the start of the cone.',
        'centering cone, tapered locator, центрувальний конус, конічна опора')
def cone(d):
    p = Part(**d)
    section(p, 'Cone', [(0, 0), ('Diameter/2', 0), ('Diameter/2', 'Height-(Diameter-Tip)/2'),
                        ('Tip/2', 'Height'), (0, 'Height')], turn=True)
    counterbore(p, 'Cone', 0, 0, 'Height', 'Center')
    return steel(p, 'Cone', CHROME)


@family('locating', 'rest-button', 'Press-in rest button', 'Height Diameter Pilot Shank',
        [(4, 12, 6, 10), (6, 16, 8, 12), (8, 20, 10, 15), (10, 25, 12, 18)],
        'Flat bearing pad with a locating shank and an undercut at the seating face.',
        'Set three support points under an uneven casting or a machined plate.',
        'Height sets the work plane above the fixture. Pilot is the nominal shank diameter before fit allowances.',
        'support pad, work rest, опорна кнопка, опорний палець')
def rest(d):
    p = Part(**d, R='Pilot/2', Relief='Pilot/10')
    section(p, 'Button', [(0, '-Shank'), ('R-Relief', '-Shank'), ('R', 'Relief-Shank'), ('R', '-Relief'),
                          ('R-Relief/2', '-Relief'), ('R-Relief/2', 0), ('Diameter/2', 0),
                          ('Diameter/2', 'Height-Relief'), ('Diameter/2-Relief', 'Height'), (0, 'Height')], turn=True)
    return steel(p, 'Button')


@family('locating', 'vee-block', 'Grooved V-block', 'Length Width Height Groove',
        [(32, 40, 25, 10), (50, 63, 40, 16), (63, 80, 50, 22), (80, 100, 63, 28)],
        'Prismatic support with a 90 degree V, root relief and clamp channels.',
        'Center round stock on a flat table for inspection or cross drilling.',
        'Groove sets the depth to the theoretical apex. Width follows the bar axis.',
        'v block, v-block, vee locator, призма, установча призма')
def vee(d):
    p = Part(**d, R='Length/2', H='Height', Root='Groove*.1', Lip='Length*.1')
    section(p, 'Prism', [('-R', 0), ('R', 0), ('R', 'H*.32'), ('R-Lip', 'H*.32'), ('R-Lip', 'H*.53'),
                         ('R', 'H*.53'), ('R', 'H'), ('Groove', 'H'), ('Root', 'H-Groove+Root'),
                         ('Root', 'H-Groove-Root'), ('-Root', 'H-Groove-Root'), ('-Root', 'H-Groove+Root'),
                         ('-Groove', 'H'), ('-R', 'H'), ('-R', 'H*.53'), ('Lip-R', 'H*.53'),
                         ('Lip-R', 'H*.32'), ('-R', 'H*.32')])
    return steel(p, 'Prism')


@family('locating', 'fixture-key', 'Stepped fixture key', 'Slot Tongue Length Height Hole Seat SeatDepth',
        [(10, 8, 20, 10, 4.5, 8, 4.5), (14, 12, 28, 14, 5.5, 9.5, 5.5), (18, 14, 36, 18, 6.6, 11, 6.5)],
        'Stepped alignment key with a recessed center fixing.',
        'Register a vise base or fixture against a machine table slot.',
        'Slot is the width entering the table. Tongue fits the keyway under the vise. The screw enters from the table side.',
        'vise key, tenon, напрямна шпонка, шпонка лещат')
def key(d):
    p = Part(**d)
    box(p, 'Key', ['-Length/2', '-Tongue/2', 0], 'Length', 'Tongue', 'Height/2')
    box(p, 'Key', ['-Length/2', '-Slot/2', 'Height/2'], 'Length', 'Slot', 'Height/2', 'Table land')
    counterbore(p, 'Key', 0, 0, 'Height', 'Center')
    return steel(p, 'Key')


BUSHING_ROWS = [(3, 6, 8), (4, 8, 10), (5, 10, 12), (6, 10, 12), (8, 12, 16), (10, 16, 20)]
HEAD_ROWS = [(*r, r[1]+6, 3) for r in BUSHING_ROWS]


def guide_bush(d):
    p = Part(**d, R='Outside/2', Guide='Bore/2', Chamfer='(Outside-Bore)*.09')
    outline = [('Guide', 0), ('R-Chamfer', 0), ('R', 'Chamfer')]
    top = 'Length'
    if 'Head' in d:
        lengths(p, Top='Length+Lip')
        top = 'Top'
        outline += [('R', 'Length'), ('Head/2', 'Length'), ('Head/2', 'Top-Chamfer'), ('Head/2-Chamfer', 'Top')]
    else:
        outline += [('R', 'Length-Chamfer'), ('R-Chamfer', 'Length')]
    section(p, 'Guide', [*outline, ('Guide+Chamfer', top), ('Guide', top+'-Chamfer')], turn=True)
    return p


@family('drill-jigs', 'press-fit-drill-bushing', 'Headless drill bushing', 'Bore Outside Length', BUSHING_ROWS,
        'Flush drill guide with an entry funnel and a chamfer on the insertion end.',
        'Place a replaceable wear surface in a shallow drill plate without a projecting head.',
        'Bore is the nominal drill diameter. Adjust Outside to the fixture seat and choose the actual running clearance.',
        'press fit drill bush, drill jig, кондукторна втулка, свердлильна втулка')
def plain_bush(d):
    return steel(guide_bush(d), 'Guide', CHROME)


@family('drill-jigs', 'headed-drill-bushing', 'Headed drill bushing', 'Bore Outside Length Head Lip', HEAD_ROWS,
        'Shouldered drill guide with a wide stop flange and a tapered bore entry.',
        'Seat the guide against the top face of a drill jig to control insertion depth.',
        'Length runs below the head. Head sets flange diameter and Lip adds to the overall height.',
        'flanged drill guide, drill jig, кондукторна втулка з буртиком, напрямна свердла')
def headed_bush(d):
    return steel(guide_bush(d), 'Guide', CHROME)


@family('drill-jigs', 'slip-renewable-bushing', 'Slip renewable drill bushing',
        'Bore Outside Length Head Lip Notch',
        [(3, 8, 10, 18, 5, 6), (5, 10, 12, 20, 5, 6), (6, 12, 16, 22, 5, 6), (8, 16, 20, 28, 6, 8)],
        'Removable guide with a screw-head pass notch and a recessed locking ledge.',
        'Swap a drill guide for a reaming guide in the same liner.',
        'Match Outside to the liner. The open notch passes the retainer and the ledge rotates below its head. The screw and liner are separate.',
        'renewable jig bush, quick change guide, швидкозмінна втулка, змінна кондукторна втулка')
def renewable(d):
    p = guide_bush(d)
    drill(p, 'Guide', ['Head/2', 0, 'Length-.2 mm'], 'Notch', 'Lip+1 mm', 'Retainer entry')
    box(p, 'Guide', ['Head/2-Notch/2', '-Notch/3', 'Length+Lip*.45'], 'Notch', 'Head/2',
        'Lip', 'Retainer ledge', 'cut')
    return steel(p, 'Guide', CHROME)


@family('drill-jigs', 'drill-depth-stop', 'Drill depth stop collar', 'Bore Diameter Height Screw',
        [(3, 10, 7, 3), (4, 12, 8, 3), (5, 14, 9, 4), (6, 16, 10, 4), (8, 18, 12, 5), (10, 20, 12, 5)],
        'Short drill stop with a recessed contact boss and a radial tapped hole.',
        'Check the available drill projection above a jig face.',
        'Height includes the narrow lower contact face. Screw sets the nominal radial thread. The thread is cosmetic and the set screw is omitted.',
        'stop ring, depth collar, обмежувач глибини, стопор свердла')
def depth_stop(d):
    p = Part(**d, R='Diameter/2', Foot='(R+Bore/2)/2', Bevel='Height*.08')
    section(p, 'Stop', [('Bore/2', 0), ('Foot', 0), ('Foot', 'Height*.14'), ('R', 'Height*.14'),
                        ('R', 'Height-Bevel'), ('R-Bevel', 'Height'), ('Bore/2', 'Height')], turn=True)
    tapped_side(p, 'Stop', 0, 0, 'Height*.55', 'Screw', 'R+1 mm', 'X',
                [(d['Diameter']+d['Bore'])/4, d['Screw']/2, d['Height']*.55], 'Set screw')
    return steel(p, 'Stop', '#526178')


@family('drill-jigs', 'drill-gauge-plate', 'Drill size gauge plate', 'First Increment Pitch Width Thickness',
        [(1, .5, 7, 15, 2), (4, .5, 10, 18, 2), (7, .5, 13, 22, 2.5), (10, 1, 20, 28, 3)],
        'Slim gauge with six graduated through holes and a hanging eye.',
        'Organize unmarked drill shanks by diameter on the bench.',
        'Start beside the hanging eye. Each hole adds Increment to the preceding diameter. Allow clearance before making a physical gauge.',
        'drill index, diameter checker, калібр для свердел, шаблон свердла')
def gauge(d):
    p = Part(**d, Radius='Width/2')
    box(p, 'Gauge', [0, '-Radius', 0], 'Pitch*6', 'Width', 'Thickness')
    for x, end in [(0, 'Eye'), ('Pitch*6', 'Large')]:
        round_bar(p, 'Gauge', [x, 0, 0], 'Width', 'Thickness', end+' end')
    drill(p, 'Gauge', [0, 0, -1], 'Width*.33', 'Thickness+2 mm', 'Hang hole')
    for i in range(6):
        drill(p, 'Gauge', [f'Pitch*{i+1}', 0, -1], f'First+Increment*{i}', 'Thickness+2 mm', f'Shank {i+1}')
    return steel(p, 'Gauge', CHROME)


@family('drill-jigs', 'tapping-guide', 'Hand tapping guide', 'Bore Diameter Height Relief',
        [(3, 20, 12, 7), (4, 22, 14, 8), (5, 24, 16, 10), (6, 26, 18, 12), (8, 32, 22, 15)],
        'Freestanding tap guide with a bell mouth, chip cavity and side viewing ports.',
        'Lay out a perpendicular tap entry on the face of a flat workpiece.',
        'Bore follows the guided diameter of the tap. Relief opens the underside for chips. Check the actual tap profile.',
        'tap guide, threading jig, кондуктор мітчика, напрямна мітчика')
def tap_guide(d):
    p = Part(**d, Guide='Bore/2', R='Diameter/2', Rim='R*.1')
    section(p, 'Tap guide', [('Relief/2', 0), ('R', 0), ('R', 'Height*.25'),
                             ('R*.72', 'Height*.53'), ('R*.72', 'Height-Rim'), ('R*.72-Rim', 'Height'),
                             ('Guide+Rim', 'Height'), ('Guide', 'Height-Rim'), ('Guide', 'Height*.45'),
                             ('Relief/2', 'Height*.45')], turn=True)
    drill(p, 'Tap guide', ['-R-1 mm', 0, 'Height*.24'], 'Height*.32', 'Diameter+2 mm', 'Window', 'X')
    return steel(p, 'Tap guide')


@family('drill-jigs', 'cross-drill-jig', 'Cross-drilling jig', 'Stock Bore Length Width Height',
        [(6, 2, 28, 16, 18), (8, 3, 36, 20, 24), (10, 4, 40, 24, 28), (12, 5, 48, 28, 32), (16, 6, 56, 34, 40)],
        'Guide block with a longitudinal stock bore, perpendicular drill hole and relieved exit.',
        'Locate a transverse hole through the center of a round rod.',
        'The stock runs along X. Bore is the guide hole diameter. Both axes intersect at the middle of the block.',
        'shaft jig, cross hole guide, кондуктор для вала, поперечне свердління')
def cross_jig(d):
    p = Part(**d)
    box(p, 'Block', ['-Length/2', '-Width/2', 0], 'Length', 'Width', 'Height')
    drill(p, 'Block', ['-Length/2-1 mm', 0, 'Height/2'], 'Stock', 'Length+2 mm', 'Rod passage', 'X')
    drill(p, 'Block', [0, 0, 'Height/2'], 'Bore', 'Height', 'Drill guide')
    drill(p, 'Block', [0, 0, -1], 'Bore*1.5', 'Height/2+1 mm', 'Chip discharge')
    return steel(p, 'Block')


def slot(p, body, left, right, depth, width='Slot', y='0 mm', label='Stud', fork=False):
    """Rounded slot, optionally open at the right edge of the part."""
    for x, end in [(left, ' start'), (right, ' end')]:
        if fork and end == ' end':
            continue
        drill(p, body, [x, y, -1], width, depth, label+end)
    box(p, body, [left, f'({y})-{width}/2', -1], f'({right})-({left})', width, depth, label+' slot', 'cut')


@family('workholding', 'step-block', 'Fixture step block', 'Width Base Rise Run',
        [(16, 8, 2, 3), (20, 10, 3, 4), (25, 14, 4, 5), (32, 16, 5, 6)],
        'Stepped support with eight flat seats on a rising face.',
        'Set the heel height of a matching stepped strap clamp.',
        'The first seat sits at Base. Each seat adds one Rise and advances one Run. Match both values to the clamp heel.',
        'stair block, clamp support, ступінчаста опора, підкладка прихвата')
def steps(d):
    p = Part(**d)
    outline = [(0, 0), ('8*Run', 0)]
    for i in reversed(range(8)):
        outline += [(f'Run*{i+1}', f'Base+Rise*{i}'), (f'Run*{i}', f'Base+Rise*{i}')]
    section(p, 'Step block', outline)
    return steel(p, 'Step block', '#556379')


CLAMPS = [(63, 16, 10, 6.6), (80, 20, 14, 9), (100, 25, 18, 11), (125, 32, 22, 13.5)]
CLAMP_KEYS = 'Length Width Height Slot'


@family('workholding', 'strap-clamp', 'Stepped strap clamp', CLAMP_KEYS+' Rise Run',
        [(*r, i+2, i+3) for i, r in enumerate(CLAMPS)],
        'Slotted clamping arm with a tapered nose and three steps under the heel.',
        'Bridge from a workpiece edge to a step block on the table.',
        'The lower face of the nose sets the contact plane. Match Run and Rise to the support. Slot is stud clearance.',
        'step clamp, hold down strap, ступінчастий прихват, притискна планка')
def strap(d):
    p = Part(**d)
    section(p, 'Strap', [(0, 0), ('Length-2*Run', 0), ('Length-2*Run', 'Rise'),
                         ('Length-Run', 'Rise'), ('Length-Run', '2*Rise'), ('Length', '2*Rise'),
                         ('Length', 'Height'), ('Length*.18', 'Height'), (0, 'Height*.55')])
    slot(p, 'Strap', 'Length*.32', 'Length*.7', 'Height+2 mm')
    return steel(p, 'Strap', '#556379')


@family('workholding', 'fork-clamp', 'Open fork clamp', CLAMP_KEYS, CLAMPS,
        'Open-ended clamping strap with an inclined solid nose and a round slot root.',
        'Slip a strap under a loosened clamp nut from the side of the fixture.',
        'Length includes both prongs. Set Slot for stud clearance and retain enough width on each side for support.',
        'forked hold down, U clamp, вилковий прихват, відкритий притиск')
def fork(d):
    p = Part(**d)
    section(p, 'Fork', [(0, 0), ('Length', 0), ('Length', 'Height'), ('Length*.2', 'Height'),
                        (0, 'Height*.52')])
    slot(p, 'Fork', 'Length*.34', 'Length+1 mm', 'Height+2 mm', fork=True)
    return steel(p, 'Fork')


@family('workholding', 'gooseneck-clamp', 'Gooseneck clamp', CLAMP_KEYS+' Drop',
        [(*r, r[2]*1.5) for r in CLAMPS],
        'Raised slotted bridge with a dropped clamping nose and a matching heel.',
        'Reach across an obstruction or leave clearance above a shallow workpiece.',
        'Drop is the under-bridge clearance between the contact pads. Height is the bridge thickness.',
        'bridge strap, offset clamp, вигнутий прихват, мостовий притиск')
def gooseneck(d):
    p = Part(**d, Top='Height+Drop')
    section(p, 'Bridge', [(0, 0), ('Length*.14', 0), ('Length*.14', 'Drop*.7'),
                          ('Length*.2', 'Drop'), ('Length*.8', 'Drop'), ('Length*.86', 'Drop*.7'),
                          ('Length*.86', 0), ('Length', 0), ('Length', 'Top-Height*.25'),
                          ('Length*.93', 'Top'), ('Length*.16', 'Top'), (0, 'Drop*.6')])
    slot(p, 'Bridge', 'Length*.34', 'Length*.66', 'Top+2 mm')
    return steel(p, 'Bridge', '#556379')


@family('workholding', 'toe-clamp', 'Low-profile toe clamp', CLAMP_KEYS+' ToeHeight',
        [(36, 18, 10, 6.6, 3), (48, 24, 14, 9, 4), (60, 30, 18, 11, 5), (75, 36, 22, 13.5, 6)],
        'Short slotted clamp with a thin projecting toe and a raised heel.',
        'Hold a shallow ledge while leaving room around the top face.',
        'ToeHeight sets the underside of the projecting pad above the table. Slot controls the mounting clearance.',
        'edge clamp, low hold down, низькопрофільний притиск, крайовий прихват')
def toe(d):
    p = Part(**d, Reach='Length*.22')
    section(p, 'Toe', [(0, 'ToeHeight'), ('Reach', 'ToeHeight'), ('Reach', 0), ('Length', 0),
                       ('Length', 'Height*.75'), ('Length*.93', 'Height'), ('Reach*1.3', 'Height'),
                       (0, 'ToeHeight+Height*.22')])
    slot(p, 'Toe', 'Length*.46', 'Length*.74', 'Height+2 mm')
    return steel(p, 'Toe')


@family('workholding', 'machinist-parallel', 'Machinist’s parallel', 'Height Length Width Hole',
        [(12, 75, 4, 6), (16, 100, 4, 8), (20, 125, 5, 10), (25, 150, 6, 12), (32, 150, 8, 16)],
        'Thin rectangular parallel with two handling holes between the reference faces.',
        'Raise a part in a vise while keeping the bottom clear of the jaws.',
        'Height controls the supported plane. Use two instances with the same height for a matched pair.',
        'parallel bar, vise parallel, мірна підкладка, паралельки, паралельна підкладка')
def parallel(d):
    p = Part(**d)
    box(p, 'Parallel', ['-Length/2', '-Width/2', 0], 'Length', 'Width', 'Height')
    for x, side in [('-Length*.29', 'Left'), ('Length*.29', 'Right')]:
        drill(p, 'Parallel', [x, '-Width/2-1 mm', 'Height/2'], 'Hole', 'Width+2 mm', side+' grip', 'Y')
    return steel(p, 'Parallel', CHROME)


@family('workholding', 'soft-vise-jaw', 'Stepped soft vise jaw', 'Length Width Height Pitch AxisHeight Hole Seat Depth Step',
        [(75, 15, 25, 45, 10, 6.6, 11, 7, 3), (100, 20, 32, 60, 14, 9, 15, 9, 4),
         (125, 22, 40, 80, 16, 11, 18, 11, 5), (150, 25, 45, 100, 20, 11, 18, 11, 6)],
        'Machinable aluminum jaw with a locating ledge and two recessed fixing holes.',
        'Create a custom pocket or nest on the movable or fixed side of a vise.',
        'Set the screw spacing with Pitch and the screw centerline with AxisHeight. Step sets the width and depth of the ledge.',
        'vice jaw, machinable jaw, soft jaw, м’яка губка, губка лещат')
def jaw(d):
    p = Part(**d)
    box(p, 'Jaw', ['-Length/2', 0, 0], 'Length', 'Width', 'Height')
    box(p, 'Jaw', ['-Length/2-1 mm', 'Width-Step', 'Height-Step'], 'Length+2 mm', 'Step+1 mm',
        'Step+1 mm', 'Work support ledge', 'cut')
    for x, side in [('-Pitch/2', 'Left'), ('Pitch/2', 'Right')]:
        drill(p, 'Jaw', [x, -1, 'AxisHeight'], 'Hole', 'Width+2 mm', side+' fixing', 'Y')
        drill(p, 'Jaw', [x, 'Width-Depth', 'AxisHeight'], 'Seat', 'Depth+1 mm', side+' screw pocket', 'Y')
    p.finish('Jaw', '#bac4cf', material='Aluminum')
    return p


@family('tooling', 'fixture-grid-plate', 'Fixture grid plate', 'Pitch Thickness Locator Hole Seat SeatDepth',
        [(15, 10, 5, 4.5, 8, 4.5), (20, 12, 6, 5.5, 9.5, 5.5), (25, 16, 8, 6.6, 11, 7),
         (40, 20, 12, 9, 15, 9)],
        'Rectangular fixture plate with a five-by-three grid of plain locator bores and four recessed fixings.',
        'Plan repeatable nests and stops for small batches of workpieces.',
        'Pitch sets both grid directions. The fixing pattern spans five pitches by three. Locator is the plain pin bore diameter.',
        'tooling plate, jig plate, hole grid, установча плита, координатна плита')
def grid(d):
    p = Part(**d)
    box(p, 'Plate', ['-Pitch*3', '-Pitch*2', 0], 'Pitch*6', 'Pitch*4', 'Thickness')
    for i in range(5):
        for j in range(3):
            drill(p, 'Plate', [f'Pitch*{i-2}', f'Pitch*{j-1}', -1], 'Locator', 'Thickness+2 mm',
                  f'Locator {i+1}-{j+1}')
    for i, x in enumerate(['-Pitch*2.5', 'Pitch*2.5']):
        for j, y in enumerate(['-Pitch*1.5', 'Pitch*1.5']):
            counterbore(p, 'Plate', x, y, 'Thickness', f'Mount {2*i+j+1}')
    p.finish('Plate', '#abb9c8', material='Aluminum')
    return p


@family('tooling', 'slotted-angle-plate', 'Slotted angle plate', 'Height Length Width Wall Slot Pitch',
        [(65, 75, 55, 9, 7, 25), (90, 100, 70, 12, 9, 32),
         (115, 125, 90, 15, 11, 40), (140, 150, 110, 18, 14, 50)],
        'Right-angle fixture with two side webs and longitudinal slots in both mounting faces.',
        'Hold a workpiece square to a milling table or inspection surface.',
        'Height is the overall upright dimension. Set Pitch to the spacing between slot centerlines on either face.',
        'angle iron fixture, right angle plate, кутова плита, установчий косинець')
def angle_plate(d):
    p = Part(**d, Start='Wall+Slot*1.5', End='Height-Slot*1.5')
    box(p, 'Angle', [0, '-Width/2', 0], 'Length', 'Width', 'Wall')
    box(p, 'Angle', [0, '-Width/2', 'Wall'], 'Wall', 'Width', 'Height-Wall', 'Upright')
    for y, off, side in [('-Pitch/2', '-Width/2', 'Left'), ('Pitch/2', 'Width/2-Wall*.6', 'Right')]:
        p.add('sketch.create', name=side+' rib section', plane='XZ', offset=off)
        p.add('sketch.line', closed=True, infer=False,
              points=[['Wall', '-Wall'], ['Length-Wall', '-Wall'], ['Wall', 'Wall-Height']])
        p.add('sketch.finish')
        p.add('solid.extrude', name=side+' brace', distance='Wall*.6', operation='join', targets=['Angle'])
        slot(p, 'Angle', 'Start', 'Length-Slot*1.5', 'Wall+2 mm', y=y, label=side+' base')
        for z in ['Start', 'End']:
            drill(p, 'Angle', [-1, y, z], 'Slot', 'Wall+2 mm', side+' '+z, 'X')
        box(p, 'Angle', [-1, y+'-Slot/2', 'Start'], 'Wall+2 mm', 'Slot', 'End-Start',
            side+' upright slot', 'cut')
    return steel(p, 'Angle', '#627288')


@family('tooling', 'indexing-plate', 'Dual-circle indexing plate', 'Diameter Bore Thickness Pin',
        [(64, 12, 6, 3), (80, 16, 8, 4), (100, 20, 10, 5), (125, 25, 12, 6)],
        'Index disc with twelve holes on the inner circle and eighteen on the outer circle.',
        'Lay out a manual indexing fixture for evenly spaced features on a round part.',
        'The rings give 30 and 20 degree increments. Pin controls both hole diameters. The index plunger is separate.',
        'dividing plate, index wheel, ділильний диск, ділильна плита')
def index_plate(d):
    p = Part(**d)
    round_bar(p, 'Disc', [0, 0, 0], 'Diameter', 'Thickness')
    p.bore('Thickness')
    for label, scale, count in [('Inner', '.29', 12), ('Outer', '.415', 18)]:
        for i in range(count):
            a = i*360//count
            drill(p, 'Disc', [f'Diameter*{scale}*cos({a} deg)', f'Diameter*{scale}*sin({a} deg)', -1],
                  'Pin', 'Thickness+2 mm', f'{label} position {i+1}')
    return steel(p, 'Disc')


@family('tooling', 'dead-center', 'Lathe dead center', 'Diameter Shank Small Length',
        [(12, 10, 8, 40), (16, 14, 11.5, 50), (20, 18, 15, 60), (25, 22, 18, 80)],
        'Solid lathe center with a 60 degree included point, extraction shoulder and tapered shank.',
        'Check clearance at a tailstock support or lay out a between-centers setup.',
        'Diameter sets the point base. Shank and Small define a custom taper over Length. Match these to the actual socket before use.',
        'tailstock center, turning center, нерухомий центр, токарний центр')
def dead_center(d):
    p = Part(**d, Nose='Diameter*.28', Point='Nose+Diameter/(2*tan(30 deg))')
    section(p, 'Center', [(0, '-Length'), ('Small/2', '-Length'), ('Shank/2', 0),
                          ('Diameter/2', 0), ('Diameter/2', 'Nose'), (0, 'Point')], turn=True)
    return steel(p, 'Center', CHROME)


@family('tooling', 'faceplate', 'Slotted lathe faceplate', 'Diameter Thickness Bore Register Slot Hole',
        [(80, 10, 16, 32, 6.6, 5.5), (100, 12, 20, 40, 9, 6.6),
         (125, 16, 25, 50, 11, 9), (160, 20, 32, 64, 13.5, 11)],
        'Round workholding plate with four radial clamping slots, a rear register and four mounting holes.',
        'Plan clamp positions for an irregular blank on a turning fixture.',
        'Register sets the rear pilot diameter. The four holes sit on a bolt circle of 0.6 times Diameter. Check the spindle interface separately.',
        'slotted disk, lathe mounting plate, планшайба, токарна планшайба')
def faceplate(d):
    p = Part(**d, Start='Diameter*.265', End='Diameter*.41', Offset='Diameter*.3/sqrt(2)')
    round_bar(p, 'Plate', [0, 0, 0], 'Diameter', 'Thickness')
    round_bar(p, 'Plate', [0, 0, '-Thickness*.3'], 'Register', 'Thickness*.3', 'Rear pilot')
    drill(p, 'Plate', [0, 0, '-Thickness'], 'Bore', 'Thickness*3', 'Spindle clearance')
    for sign, side in [('-', 'Left'), ('', 'Right')]:
        left, right = ('-End', '-Start') if sign else ('Start', 'End')
        slot(p, 'Plate', left, right, 'Thickness+2 mm', label=side)
        for i, y in enumerate([left, right]):
            drill(p, 'Plate', [0, y, -1], 'Slot', 'Thickness+2 mm', f'{side} cross end {i+1}')
        box(p, 'Plate', ['-Slot/2', left, -1], 'Slot', 'End-Start', 'Thickness+2 mm', side+' cross slot', 'cut')
        for t, pos in [('-', 'front'), ('', 'back')]:
            drill(p, 'Plate', [sign+'Offset', t+'Offset', -1], 'Hole', 'Thickness+2 mm', side+' '+pos+' mount')
    return steel(p, 'Plate')


@family('tooling', 'boring-bar-holder', 'Boring bar holder', 'Bore Length Width Height Shank Screw',
        [(6, 32, 16, 16, 8, 4), (8, 40, 20, 20, 10, 5), (10, 50, 24, 24, 12, 6), (12, 60, 28, 28, 16, 6)],
        'Side-mount toolpost holder with a round through socket and two radial set screw locations.',
        'Check a round boring bar in a square toolpost slot.',
        'The bore follows X at mid-height. Shank sets the square section alongside it. Locking threads are cosmetic and screws are separate.',
        'toolpost holder, lathe boring block, тримач різця, тримач розточувальної оправки')
def boring(d):
    p = Part(**d)
    box(p, 'Holder', ['-Length/2', '-Width/2', '-Height/2'], 'Length', 'Width', 'Height')
    box(p, 'Holder', ['-Length/2', '-Width/2-Shank', '-Shank/2'], 'Length', 'Shank', 'Shank', 'Toolpost tang')
    drill(p, 'Holder', ['-Length/2-1 mm', 0, 0], 'Bore', 'Length+2 mm', 'Tool socket', 'X')
    for x, label in [(-.28, 'Front'), (.28, 'Rear')]:
        tapped_side(p, 'Holder', f'Length*{x}', 0, 0, 'Screw', 'Height/2+1 mm', 'Z',
                    [d['Length']*x, d['Screw']/2, d['Height']*.4], label+' lock')
    return steel(p, 'Holder', '#556379')


@family('tooling', 'collet-block', 'Square draw-collet block', 'Width Length Mouth Bore SeatLength',
        [(25, 40, 18, 12, 15), (32, 50, 24, 16, 20), (40, 65, 30, 20, 25), (50, 80, 38, 26, 30)],
        'Square indexing body with a tapered collet seat, straight through bore and clipped corners.',
        'Position a draw-in collet on any of four reference faces in a vise.',
        'Match Mouth, Bore and SeatLength to the collet taper. The collet and draw nut are separate components.',
        'collet holder, square index block, цанговий блок, тримач цанги')
def collet(d):
    p = Part(**d, H='Width/2', Flat='H*.84')
    p.add('sketch.create', name='Reference flats', plane='XY')
    p.add('sketch.line', closed=True, infer=False, points=[
        ['-Flat', '-H'], ['Flat', '-H'], ['H', '-Flat'], ['H', 'Flat'],
        ['Flat', 'H'], ['-Flat', 'H'], ['-H', 'Flat'], ['-H', '-Flat']])
    p.add('sketch.finish')
    p.add('solid.extrude', name='Block blank', body_name='Block', distance='Length')
    section(p, 'Block', [(0, -1), ('Bore/2', -1), ('Bore/2', 'Length-SeatLength'),
                         ('Mouth/2', 'Length'), ('Mouth/2', 'Length+1 mm'), (0, 'Length+1 mm')], turn=True, cut=True)
    return steel(p, 'Block')


def verify(path, edit):
    original = next(float(x['expr'].split()[0]) for x in read(path)['params'] if x['name'] == edit)
    check = Part()
    for delta in (0, .1):
        if delta:
            check.add('parameters.change', changes={edit: f'{original+delta:g} mm'})
        check.add('inspect.measure')
        check.add('inspect.interference')
    before, _, _, after, _ = run(check.steps, '--in', path)
    volumes = []
    for state in (before, after):
        body, = state['bodies']
        assert body['closed'] and body['kernel']['shells'] == 1 and body['volume_mm3'] > 0, path
        volumes.append(body['volume_mm3'])
    assert abs(volumes[1]-volumes[0]) > .001, (path, edit)


def generate(selected):
    for slug in selected or FAMILIES:
        group, name, make, rows, desc, use, principle, tags, option = FAMILIES[slug]
        specs = {re.sub('([a-z])([A-Z])', r'\1 \2', k).capitalize(): k for k in rows[0] if k != option}
        build('cnc/'+group, slug, name, make, rows, source='Custom', options={option: option},
              description=desc, application=use, principle=principle+' Dimensions are nominal. Set fits for the mating hardware.',
              keywords=tags, specs=specs)
        for path in (CNC/group/slug).rglob('*.sc'):
            verify(path, option)
    for group, (name, desc) in GROUPS.items():
        members = [slug for slug, data in FAMILIES.items() if data[0] == group]
        if members and all((CNC/group/slug/'item.yml').exists() for slug in members):
            (CNC/group/'index.yml').write_text(f'name: {name}\ndescription: {desc}\nitems:\n'+
                                               ''.join(f'  - {slug}/item.yml\n' for slug in members))


if __name__ == '__main__':
    generate(sys.argv[1:])
