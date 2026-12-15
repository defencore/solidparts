"""Parametric wiring hardware. Run with optional item IDs to build a subset."""
import re
import sys
from component import build
from configure_pairs import read
from hardware import hexagon
from motion import Part, ROOT, run
from special_bearings import polymer

BASE = ROOT.parent / 'wiring'
GROUPS = {
    'terminals': ('Crimp terminals & splices', 'Prepare conductor ends, terminate leads and splice wires.'),
    'cable-entry': ('Cable entry', 'Route and seal cables through enclosure walls.'),
    'wire-routing': ('Wire routing', 'Organize harnesses, wiring ducts and cable identification.'),
    'distribution': ('Distribution hardware', 'Place connection bars, bridges and insulated supports.'),
}
ITEMS = {k: [] for k in GROUPS}
GRAY, DARK, BLUE = '#a8b7c7', '#364658', '#2875bc'


def finish(p, body='Part', material='Nylon', color=GRAY):
    metals = {'Tinned copper': ('#c3cbd4', 8.9), 'Copper bar': ('#d48656', 8.96),
              'Machined brass': ('#d2af65', 8.5)}
    if material in metals:
        shade, density = metals[material]
        p.add('material.create', name=material, density_g_cm3=density, color=shade)
        p.finish(body, shade, material=material)
    else:
        polymer(p, [body], {'Nylon': 'Nylon 66', 'EPDM': 'EPDM rubber'}.get(material, material),
                color, {'PVC': 1.4, 'EPDM': 1.15, 'Polyester': 1.8}.get(material, 1.14))


def box(p, label, xyz, sides, op='cut', **kwargs):
    p.add('solid.box', name=label, corner=xyz, length=sides[0], width=sides[1],
          height=sides[2], operation=op, **kwargs)


def cyl(p, label, xyz, diameter, length, axis='Z', op='cut', **kwargs):
    p.add('solid.cylinder', name=label, base=xyz, axis=axis, diameter=diameter,
          height=length, operation=op, **kwargs)


def hex_body(p, flats, height, z=0, body='Part'):
    p.steps.extend(hexagon(body+' outline', flats))
    p.add('solid.extrude', name=body+' flats', body_name=body, distance=height, start_offset=z)


def fields(keys):
    return {re.sub(r'(?<!^)([A-Z])', lambda m: ' '+m[1].lower(), k): k for k in keys}


def add(group, slug, name, make, dimensions, table, keywords, description, application, principle,
        *, options=1, bodies=1, material=None):
    ITEMS[group].append(slug)
    if len(sys.argv) > 1 and slug not in sys.argv[1:]:
        return
    keys = dimensions.split()
    rows = [dict(zip(keys, row, strict=True)) for row in table]
    specs = fields(keys[options:])
    if material:
        specs['Material'] = material
    build('wiring/'+group, slug, name, make, rows, options=fields(keys[:options]), specs=specs,
          description=description, application=application, principle=principle,
          keywords=keywords.split('|'), bodies=bodies)
    for path in (BASE/group/slug).rglob('*.sc'):
        check = Part()
        check.add('inspect.interference')
        check.add('inspect.measure')
        check.add('parameters.change', name=keys[0], expression=read(path)['params'][0]['expr']+' + 0.05 mm')
        check.add('inspect.interference')
        check.add('inspect.measure')
        before, after = run(check.steps, '--in', path)[1::3]
        assert after['body_count'] == bodies and not after.get('unmeasured_bodies'), path
        assert all(b['closed'] and b['kernel']['shells'] == 1 and b['volume_mm3'] > 0
                   for b in after['bodies']+before['bodies']), path
        assert any(abs(a['volume_mm3']-b['volume_mm3']) > 1e-5
                   for a, b in zip(before['bodies'], after['bodies'])), path


def terminal(d, style):
    # The barrel runs along X, with the palm seated at Z=0.
    p = Part(**d, Radius='(Barrel+1.5 mm)/2', Gauge='(Barrel-Bore)/2', Jacket='Barrel+1.5 mm')
    cyl(p, 'Barrel', [0, 0, 'Radius'], 'Barrel', 'Grip', 'X', 'new', body_name='Terminal')
    if style == 'pin':
        cyl(p, 'Pin', ['-Reach', 0, 'Radius'], 'PinDiameter', 'Reach', 'X', 'join')
    elif style == 'blade':
        box(p, 'Blade', ['-Reach', '-Width/2', 'Radius-Thickness/2'], ['Reach', 'Width', 'Thickness'], 'join')
    else:
        box(p, 'Neck', ['-Gauge', '-Barrel/3', 0], ['Gauge', 'Barrel*2/3', 'Radius'], 'join')
        box(p, 'Palm', ['-Reach', '-Width/2', 0], ['Reach', 'Width', 'Gauge'], 'join')
        if style == 'ring':
            cyl(p, 'Rounded end', ['-Reach', 0, 0], 'Width', 'Gauge', 'Z', 'join')
        else:
            box(p, 'Fork extension', ['-Reach-Width/2', '-Width/2', 0], ['Width/2', 'Width', 'Gauge'], 'join')
            box(p, 'Open fork', ['-Reach-Width', '-Hole/2', -1], ['Width', 'Hole', 'Gauge+2 mm'])
        cyl(p, 'Stud seat', ['-Reach', 0, -1], 'Hole', 'Gauge+2 mm')
    cyl(p, 'Wire passage', ['Gauge', 0, 'Radius'], 'Bore', 'Grip', 'X')
    cyl(p, 'Insulating collar', ['Grip/8', 0, 'Radius'], 'Jacket', 'Grip', 'X', 'new', body_name='Insulation')
    cyl(p, 'Collar bore', [0, 0, 'Radius'], 'Barrel', 'Grip*1.3', 'X', targets=['Insulation'])
    finish(p, 'Terminal', 'Tinned copper')
    finish(p, 'Insulation', 'PVC', BLUE)
    return p


def splice(d, style):
    p = Part(**d, Wall='(Barrel-Bore)/2')
    p.cylinder('Metal tube', 'Barrel', 'Length', body_name='Sleeve')
    if style == 'closed':
        p.cylinder('Closed barrel', 'Bore', 'Length', 'Wall', 'cut')
    elif style == 'butt':
        p.bore('Length', 'Bore*0.65')
        for label, z in [('First', 0), ('Second', '(Length+Wall)/2')]:
            p.cylinder(label+' lead', 'Bore', '(Length-Wall)/2', z, 'cut')
    else:
        p.bore('Length')
    if style in ('closed', 'butt'):
        p.cylinder('Outer jacket', 'Outside', 'Length+2*Collar', '-Collar', body_name='Insulation')
        p.cylinder('Jacket bore', 'Barrel', 'Length+3*Collar',
                   0 if style == 'closed' else '-2*Collar', 'cut', targets=['Insulation'])
    else:
        if style == 'single':
            p.cylinder('Entry collar', 'Outside', 'Collar', 'Length', body_name='Insulation')
            p.add('solid.cone', name='Wire guide', diameter='Bore', top_diameter='Outside-2*Wall',
                  height='Collar', base=[0, 0, 'Length'], operation='cut', targets=['Insulation'])
        else:
            box(p, 'Twin collar', ['-Outside/2', '-Barrel*0.75', 'Length'],
                ['Outside', 'Barrel*1.5', 'Collar'], 'new', body_name='Insulation')
            box(p, 'Wire entry', ['Wall-Outside/2', 'Wall-Barrel*0.75', 'Length+Wall'],
                ['Outside-2*Wall', 'Barrel*1.5-2*Wall', 'Collar'], targets=['Insulation'])
            p.cylinder('Wire passage', 'Bore', '2*Wall', 'Length', 'cut', targets=['Insulation'])
    finish(p, 'Sleeve', 'Tinned copper')
    finish(p, 'Insulation', 'PVC', '#bf4851' if style in ('twin', 'butt') else BLUE)
    return p


def terminals():
    group = 'terminals'
    for style, title in [('ring', 'Ring'), ('fork', 'Fork')]:
        add(group, style+'-crimp-lug', title+' crimp lug', lambda d: terminal(d, style),
            'Hole Bore Width Reach Barrel Grip',
            [(4.3, 2.3, 8, 7, 3.6, 9), (3.2, 1.7, 6.4, 6, 3, 8), (5.3, 2.3, 9.5, 8, 3.6, 9), (6.4, 3.4, 12, 10, 5, 11)],
            'ring terminal|eyelet|кільцева клема|кільцевий наконечник' if style == 'ring' else
            'fork terminal|spade|вилкова клема|вилковий наконечник',
            ('Closed eye' if style == 'ring' else 'Open fork')+' with a tubular crimp barrel and separate sleeve.',
            'Connect a lead to a threaded stud.' if style == 'ring' else 'Slide a lead under a loosened screw.',
            'Hole fits the stud. Bore is the free barrel diameter. Reach runs from the shoulder to the stud axis.',
            options=2, bodies=2, material='Tinned copper and PVC')
    add(group, 'blade-crimp-terminal', 'Blade crimp terminal', lambda d: terminal(d, 'blade'),
        'Width Thickness Reach Bore Barrel Grip', [(2.8, .8, 12, 2.3, 3.6, 9), (2.3, .6, 10, 1.7, 3, 8), (4.5, 1, 14, 3.4, 5, 11)],
        'blade terminal|flat pin|плаский наконечник|ножовий наконечник',
        'Flat tongue and insulated crimp barrel.', 'Check blade engagement in a terminal clamp.',
        'Set Width and Thickness to fit the contact slot. Reach is the exposed blade length.', options=2, bodies=2)
    add(group, 'pin-crimp-terminal', 'Pin crimp terminal', lambda d: terminal(d, 'pin'),
        'PinDiameter Reach Bore Barrel Grip', [(1.9, 12, 2.3, 3.6, 9), (1.5, 10, 1.7, 3, 8), (2.8, 14, 3.4, 5, 11)],
        'pin lug|round pin|штирьовий наконечник|штирьова клема',
        'Round insertion pin on an insulated barrel.', 'Locate the end of a flexible lead in a recessed clamp.',
        'Keep PinDiameter below Barrel. Reach measures the exposed pin. Bore sets the conductor passage.',
        options=2, bodies=2)
    for style, slug, title, table, tags, desc, use in [
        ('single', 'wire-end-ferrule', 'Insulated wire ferrule',
         [(1.7, 8, 2, 6, 3.5), (1.1, 8, 1.4, 6, 2.8), (1.4, 8, 1.7, 6, 3), (2.2, 10, 2.5, 7, 4.2), (2.8, 12, 3.2, 8, 4.8)],
         'bootlace|ferrule|НШВІ|втулковий наконечник', 'A thin contact tube and flared guide collar.',
         'Check stripped conductor length and terminal entry clearance.'),
        ('twin', 'twin-wire-ferrule', 'Twin wire ferrule',
         [(2.3, 8, 2.6, 8, 6.6), (1.7, 8, 2, 7, 5), (2, 8, 2.3, 7, 5.8), (2.9, 10, 3.3, 8, 8)],
         'double ferrule|twin ferrule|НШВІ-2|подвійний наконечник', 'Two-wire rectangular funnel feeding a common tube.',
         'Route two leads into a shared terminal.'),
        ('butt', 'butt-splice', 'Insulated butt splice',
         [(2.3, 15, 3.6, 5, 5.5), (1.7, 15, 3, 5, 4.5), (3.4, 17, 5, 5, 6.8)],
         'inline splice|butt connector|з’єднувальна гільза|обтискна муфта', 'In-line sleeve with a central wire stop.',
         'Reserve room for two opposed wire ends in a harness.'),
        ('closed', 'closed-end-splice', 'Closed-end crimp cap',
         [(3.2, 10, 4.5, 5, 7), (2.4, 8, 3.6, 4, 6), (4.5, 12, 6, 6, 9)],
         'wire cap|crimp cap|ковпачок для обтиску|ізолюючий ковпачок', 'Blind metal barrel inside a closed insulating cap.',
         'Model the end of a branched wire bundle.')]:
        add(group, slug, title, lambda d: splice(d, style), 'Bore Length Barrel Collar Outside', table,
            tags, desc, use, 'Bore and Barrel are the inner and outer tube diameters before crimping. '
            'Length measures the metal tube. Collar sets the insulation extension at each covered end.',
            options=2, bodies=2, material='Tinned copper and PVC')


def gland(d):
    # The lower wrench flats sit on the panel at z=0.
    p = Part(**d, Shoulder='Flats*0.27', CapZ='Flats*0.6', Top='CapZ+SealLength',
             Neck='(Insert+Flats)/2', Passage='max(Insert*0.8,Bore+0.5 mm)')
    hex_body(p, 'Flats', 'Shoulder', body='Base')
    p.cylinder('Panel spigot', 'Nominal', 'Projection', '-Projection', 'join')
    p.cylinder('Neck', 'Neck', 'CapZ-Shoulder', 'Shoulder', 'join')
    p.cylinder('Cable path', 'Passage', 'CapZ+Projection+2 mm', '-Projection-1 mm', 'cut')
    hex_body(p, 'Flats', 'SealLength', 'CapZ', 'Cap')
    p.add('solid.cone', name='Entry lip', diameter='Flats', top_diameter='Insert',
          base=[0, 0, 'Top'], height='Flats/6', operation='join', targets=['Cap'])
    p.cylinder('Seal pocket', 'Insert', 'SealLength', 'CapZ', 'cut', targets=['Cap'])
    p.cylinder('Cap outlet', 'Passage', 'Flats/6+1 mm', 'Top', 'cut', targets=['Cap'])
    p.cylinder('Seal blank', 'Insert', 'SealLength', 'CapZ', body_name='Seal')
    p.cylinder('Cable grip', 'Bore', 'SealLength', 'CapZ', 'cut', targets=['Seal'])
    polymer(p, ['Cap', 'Base'], 'Nylon 66', DARK, 1.14)
    finish(p, 'Seal', 'EPDM', '#5b6873')
    return p


def gland_accessory(d):
    p = Part(**d)
    hex_body(p, 'Flats', 'Height')
    if 'Projection' in d:
        p.cylinder('Male seat', 'Nominal', 'Projection', '-Projection', 'join')
    if 'Socket' in d:
        p.cylinder('Reduced female seat', 'Socket', 'Height+Projection+2 mm', '-Projection-1 mm', 'cut')
    elif 'Projection' in d:
        box(p, 'Driver slot', ['-Flats', '-Slot/2', 'Height*0.6'], ['Flats*2', 'Slot', 'Height'])
    else:
        p.cylinder('Bearing flange', 'Flange', 'Height/4', 0, 'join')
        p.bore('Height', 'Nominal')
    finish(p, material='Machined brass' if 'Socket' in d else 'Nylon', color=DARK)
    return p


def split_bushing(d):
    p = Part(**d, Lip='(Outside-PanelHole)/3', Depth='PanelThickness+Lip*2')
    p.cylinder('Sleeve', 'PanelHole', 'Depth', body_name='Part')
    p.cylinder('Front rim', 'Outside', 'Lip', 0, 'join')
    p.add('solid.cone', name='Insertion taper', diameter='Outside-Lip', top_diameter='PanelHole',
          base=[0, 0, 'Depth-Lip'], height='Lip', operation='join')
    p.bore('Depth')
    box(p, 'Radial split', [0, '-Gap/2', -1], ['Outside', 'Gap', 'Depth+2 mm'])
    finish(p, color=DARK)
    return p


def boot(d):
    p = Part(**d, Neck='Bore+2*Wall', Rib='(Outside-Neck)/6', Step='Length/6')
    p.cylinder('Flexible core', 'Neck', 'Length', body_name='Part')
    p.cylinder('Connector socket', 'Outside', 'Grip', '-Grip', 'join')
    for i in range(5):
        p.cylinder('Flex rib '+str(i+1), f'Outside-{i+1}*Rib', 'Step*0.62', f'{i+0.4}*Step', 'join')
    p.cylinder('Socket recess', 'Outside-2*Wall', 'Grip*0.7', '-Grip', 'cut')
    p.cylinder('Cable passage', 'Bore', 'Length+Grip+2 mm', '-Grip-1 mm', 'cut')
    finish(p, material='EPDM', color=DARK)
    return p


def seal(d):
    p = Part(**d)
    p.cylinder('Insert', 'Outside', 'Length', body_name='Part')
    for i, sign in enumerate(['-', '']):
        cyl(p, 'Cable '+str(i+1), [sign+'Pitch/2', 0, -1], 'Bore', 'Length+2 mm')
    finish(p, material='EPDM', color=DARK)
    return p


def entry():
    group = 'cable-entry'
    nominal = ' Threaded seats use nominal cylinders without helix.'
    add(group, 'metric-cable-gland', 'Metric cable gland', gland,
        'Nominal Bore Flats Projection Insert SealLength',
        [(20, 12, 22, 8, 17, 8), (12, 6, 15, 7, 11, 6), (16, 10, 20, 7, 14, 7), (25, 16, 27, 9, 22, 10)],
        'cord grip|compression gland|кабельний ввід|гермоввід|сальник',
        'Panel gland with separate base, compression cap and cylindrical sealing insert.',
        'Check panel penetration, wrench clearance and the free cable passage.',
        'Set Nominal to the entry size and Bore to the free seal opening. Insert and SealLength fit the seal pocket.'
        ' The assembly shows the installed position without seal deformation.'+nominal,
        options=2, bodies=3, material='Nylon and EPDM')
    add(group, 'gland-locknut', 'Flanged gland locknut', gland_accessory,
        'Nominal Flats Height Flange', [(20, 24, 6, 27), (12, 17, 5, 19), (16, 22, 5, 24), (25, 30, 7, 33)],
        'backnut|gland nut|контргайка гермовводу|гайка кабельного вводу',
        'Low hex retaining nut with an integral panel flange.',
        'Reserve wrench space behind a gland in a thin enclosure wall.',
        'Match Nominal to the gland. Height includes the flange.'+nominal, material='Nylon')
    add(group, 'gland-reducer', 'Cable entry reducer', gland_accessory,
        'Nominal Socket Flats Height Projection', [(20, 16, 24, 7, 8), (16, 12, 20, 7, 7), (25, 20, 30, 8, 9), (32, 25, 36, 9, 10)],
        'gland adapter|thread reducer|перехідник гермовводу|редукція вводу',
        'Hex adapter with a reduced axial socket through the mounting spigot.',
        'Place a smaller cable gland in an existing panel opening.',
        'Nominal sets the male end. Socket sets the female end. Keep Socket smaller than Nominal.'+nominal,
        options=2, material='Brass')
    add(group, 'gland-blanking-plug', 'Cable entry blanking plug', gland_accessory,
        'Nominal Flats Height Projection Slot', [(20, 24, 5, 8, 2.4), (12, 16, 4, 7, 1.5), (16, 20, 4, 7, 2), (25, 30, 6, 9, 3)],
        'stopping plug|blind plug|заглушка кабельного вводу|заглушка гермовводу',
        'Solid blanking plug with a slotted hex head.',
        'Close an unused panel entry in an enclosure layout.',
        'Set Nominal for the hole and Projection for the space below the head.'+nominal, material='Nylon')
    add(group, 'split-entry-bushing', 'Split snap bushing', split_bushing,
        'PanelHole PanelThickness Bore Outside Gap',
        [(16, 1.5, 12, 20, 1), (12, 1, 8, 15, .8), (20, 2, 15, 24, 1.2), (25, 2.5, 19, 30, 1.5)],
        'split bushing|snap bushing|розрізна втулка|втулка з прорізом',
        'Radially split sleeve with a flat flange and tapered retaining lip.',
        'Protect an existing cable where it passes through a panel cutout.',
        'PanelHole locates the sleeve. Match PanelThickness to the wall. Gap is the unloaded slit width.',
        options=2, material='Nylon')
    add(group, 'cable-bend-boot', 'Ribbed strain relief boot', boot,
        'Bore Length Outside Grip Wall', [(6, 25, 13, 10, 1.3), (4, 20, 10, 8, 1), (8, 32, 16, 12, 1.5), (10, 40, 20, 16, 2)],
        'strain relief|bend restrictor|захист від перегину|кабельний хвостовик',
        'Flexible cable tail with five graduated ribs and a recessed socket.',
        'Reserve space for strain relief behind a connector.',
        'Length covers the straight ribbed section. Grip adds the socket length. Set Bore to the cable diameter.',
        options=2, material='EPDM')
    add(group, 'gland-multi-seal', 'Twin cable gland insert', seal,
        'Outside Bore Pitch Length', [(17, 5, 7, 8), (11, 3, 4.5, 6), (14, 4, 6, 7), (22, 7, 10, 10)],
        'double seal|multi hole gland|ущільнювач гермовводу|подвійний ввід',
        'Elastomer insert with two parallel cable passages.',
        'Check two separate leads against the gland seal pocket.',
        'Match Outside and Length to the pocket. Keep Pitch above Bore and their sum below Outside. '
        'Check that both leads also clear the gland opening.', options=2, material='EPDM')


def duct(d):
    p = Part(**d, Half='Width/2', Rise='Height-Wall', Pitch='Length/8')
    box(p, 'Floor', [0, '-Half', 0], ['Length', 'Width', 'Wall'], 'new', body_name='Part')
    for label, y, lip in [('Near', '-Half', '-Half-Wall/2'), ('Far', 'Half-Wall', 'Half-Wall')]:
        box(p, label+' wall', [0, y, 'Wall'], ['Length', 'Wall', 'Rise'], 'join')
        box(p, label+' bead', [0, lip, 'Rise'], ['Length', '1.5*Wall', 'Wall'], 'join')
    for i in range(8):
        box(p, 'Wire exit '+str(i+1), [f'{i+0.5}*Pitch-Slot/2', '-Width', 'Wall+3 mm'],
            ['Slot', 'Width*2', 'Height'])
    for i in (1, 3):
        cyl(p, 'Fixing '+str(i), [f'{i}*Length/4', 0, -1], 'Hole', 'Wall+2 mm')
    finish(p, material='PVC')
    return p


def cover(d):
    p = Part(**d, Half='Width/2+Wall/2+0.2 mm')
    box(p, 'Lid', [0, '-Half-Wall', 0], ['Length', '2*(Half+Wall)', 'Wall'], 'new', body_name='Part')
    for label, y, lip in [('Near', '-Half-Wall', '-Half'), ('Far', 'Half', 'Half-Wall/2')]:
        box(p, label+' skirt', [0, y, '-2.5*Wall'], ['Length', 'Wall', '2.5*Wall'], 'join')
        box(p, label+' latch', [0, lip, '-2.5*Wall'], ['Length', 'Wall/2', 'Wall'], 'join')
    finish(p, material='PVC')
    return p


def end_cap(d):
    p = Part(**d, Half='Width/2-Wall-0.2 mm', Base='Wall+0.2 mm', Rim='Height-0.2 mm')
    box(p, 'End plate', ['-Wall', '-Width/2', 0], ['Wall', 'Width', 'Height'], 'new', body_name='Part')
    box(p, 'Locating plug', [0, '-Half', 'Base'], ['Insertion', '2*Half', 'Rim-Base'], 'join')
    box(p, 'Relief', [0, 'Wall-Half', 'Base+Wall'], ['Insertion+1 mm', '2*(Half-Wall)', 'Rim-Base-2*Wall'])
    finish(p, material='PVC')
    return p


def divider(d):
    p = Part(**d)
    box(p, 'Foot', [0, '-Foot/2', 0], ['Length', 'Foot', 'Wall'], 'new', body_name='Part')
    box(p, 'Partition', [0, '-Wall/2', 'Wall'], ['Length', 'Wall', 'Rise-Wall'], 'join')
    for i in (1, 3):
        cyl(p, 'Fixing '+str(i), [f'{i}*Length/4', 'Foot/4', -1], 'Hole', 'Wall+2 mm')
    finish(p, material='PVC')
    return p


def comb(d):
    p = Part(**d, Height='Diameter*1.5+Floor', Span='5*Pitch+2*Diameter+3*Hole')
    box(p, 'Guide', ['-Span/2', '-Depth/2', 0], ['Span', 'Depth', 'Height'], 'new', body_name='Part')
    for i in range(6):
        x = f'{i-2.5}*Pitch'
        cyl(p, 'Channel '+str(i+1), [x, '-Depth', 'Floor+Diameter/2'], 'Diameter', '2*Depth', 'Y')
        box(p, 'Opening '+str(i+1), [x+'-Diameter/2', '-Depth', 'Floor+Diameter/2'],
            ['Diameter', '2*Depth', 'Height'])
    for i, sign in enumerate([-1, 1]):
        cyl(p, 'Mounting hole '+str(i+1), [f'{sign}*(Span/2-Hole)', 0, -1], 'Hole', 'Height+2 mm')
    finish(p, color=DARK)
    return p


def marker(d):
    p = Part(**d, Radius='Bore/2+Wall')
    cyl(p, 'Sleeve', [0, 0, 'Radius'], 'Radius*2', 'Length', 'X', 'new', body_name='Part')
    box(p, 'Label face', [0, '-Width/2', 'Radius*2-Wall/2'], ['Length', 'Width', 'Wall'], 'join')
    cyl(p, 'Wire passage', [-1, 0, 'Radius'], 'Bore', 'Length+2 mm', 'X')
    finish(p, material='PVC', color='#e3bf5c')
    return p


def snap_clamp(d):
    p = Part(**d, Radius='Cable/2+Wall', AxisHeight='Radius+Wall/2')
    box(p, 'Flat foot', ['-Width/2', '-Depth/2', 0], ['Width', 'Depth', 'Wall'], 'new', body_name='Part')
    cyl(p, 'Retaining jaws', [0, '-Depth/2', 'AxisHeight'], 'Radius*2', 'Depth', 'Y', 'join')
    cyl(p, 'Seat', [0, '-Depth', 'AxisHeight'], 'Cable', 'Depth*2', 'Y')
    box(p, 'Clip mouth', ['-Gap/2', '-Depth', 'AxisHeight'], ['Gap', 'Depth*2', 'Radius+1 mm'])
    box(p, 'Adhesive layer', ['-Width/2', '-Depth/2', '-Pad'], ['Width', 'Depth', 'Pad'], 'new', body_name='Tape')
    finish(p, color=DARK)
    polymer(p, ['Tape'], 'Foam tape', GRAY, .35)
    return p


def routing():
    group = 'wire-routing'
    sizes = [(40, 60, 2), (25, 40, 1.5), (60, 80, 2.5), (80, 80, 2.5)]
    add(group, 'slotted-wiring-duct', 'Slotted wiring duct', duct,
        'Width Height Wall Length Slot Hole', [(w, h, t, 100, 6, 4.5) for w, h, t in sizes],
        'finger duct|wireway|перфорований кабельний канал|кабель-канал',
        'Open raceway with eight opposed exit pairs, lid beads and two mounting holes.',
        'Lay out a straight section of control cabinet wiring.',
        'Width excludes the lid beads. Height measures the open duct. Length sets eight equal pitches. '
        'Keep Slot below Length divided by eight.', options=2, material='PVC')
    add(group, 'duct-cover', 'Snap-on duct cover', cover,
        'Width Wall Length', [(w, t, 100) for w, h, t in sizes],
        'duct lid|raceway cover|кришка кабельного каналу|кришка короба',
        'Cover strip with inward latches on both long edges.',
        'Check clearance above a closed wiring duct.',
        'Match Width, Wall and Length to the open duct. Position the underside at the duct height.',
        material='PVC')
    add(group, 'duct-end-cap', 'Wiring duct end cap', end_cap,
        'Width Height Wall Insertion', [(w, h, t, 5) for w, h, t in sizes],
        'trunking end cap|duct stop|торцева заглушка|заглушка кабельного каналу',
        'Flush end plate with a hollow internal locating rim.',
        'Finish the cut end of a straight wireway.',
        'Match Width, Height and Wall to the duct. Insertion is the depth of the locating rim.',
        options=2, material='PVC')
    add(group, 'duct-divider', 'Wiring duct divider', divider,
        'Rise Foot Wall Length Hole', [(55, 16, 2, 100, 4.2), (35, 12, 1.5, 100, 3.2), (74, 20, 2.5, 100, 4.5)],
        'wireway partition|duct separator|перегородка кабельного каналу|розділювач проводів',
        'Upright partition with a wide foot and two offset holes.',
        'Separate parallel cable bundles inside a wide wiring duct.',
        'Rise includes the foot. Keep the partition below the cover and position the foot on the duct floor.',
        material='PVC')
    add(group, 'cable-comb', 'Six-way cable comb', comb,
        'Diameter Pitch Floor Hole Depth', [(5, 8, 3, 3.4, 10), (3, 5, 2.5, 3.4, 8), (8, 12, 4, 4.5, 14), (10, 16, 5, 5.5, 16)],
        'harness comb|wire guide|кабельний гребінець|гребінка проводів',
        'Six open channels with round seats and an end fixing on each side.',
        'Maintain conductor spacing before a terminal row.',
        'Diameter sets each channel. Keep Pitch above Diameter for a solid wall between wires.',
        options=2, material='Nylon')
    add(group, 'cable-marker-sleeve', 'Cable marker sleeve', marker,
        'Bore Length Width Wall', [(4, 18, 8, .7), (2.5, 12, 6, .5), (6, 22, 10, .8), (8, 25, 12, 1)],
        'wire label|identification sleeve|маркер проводу|маркувальна трубка',
        'Slip-on sleeve with a raised flat legend strip.',
        'Reserve space for a printed wire identifier.',
        'Bore is the cable passage. Length and Width define the available label area.', options=2, material='PVC')
    add(group, 'snap-cable-clamp', 'Adhesive snap cable clip', snap_clamp,
        'Cable Width Depth Wall Gap Pad', [(6, 16, 12, 1.2, 4, .8), (4, 12, 10, 1, 2.8, .7), (8, 20, 14, 1.5, 5.5, 1), (12, 26, 18, 2, 8, 1)],
        'cord clip|snap clip|самоклейна кліпса|фіксатор кабелю',
        'Open annular clip on a rectangular foot and a separate adhesive pad.',
        'Hold one cable on a flat surface with top access.',
        'Cable controls the seat diameter. Keep Gap narrower than Cable. The jaws are shown unloaded.',
        bodies=2, material='Nylon and foam tape')


def busbar(d, earth=False):
    p = Part(**d, Span='7*Pitch+2*Margin')
    box(p, 'Bar', ['-Span/2', '-Width/2', 0], ['Span', 'Width', 'Height'], 'new', body_name='Part')
    for i in range(6):
        x = f'{i-2.5}*Pitch'
        if earth:
            cyl(p, 'Wire port '+str(i+1), [x, '-Width', 'Height*0.42'], 'Wire', '2*Width', 'Y')
        cyl(p, 'Tap '+str(i+1), [x, 0, 'Height*0.42' if earth else -1], 'Nominal', 'Height+2 mm')
        p.add('solid.thread', name='Thread '+str(i+1), modeled=False,
              face=[(i-2.5)*d['Pitch']+d['Nominal']/2, 0, d['Height']*.9])
    for i, x in enumerate(['-3.5*Pitch', '3.5*Pitch']):
        cyl(p, 'Foot fixing '+str(i+1), [x, 0, -1], 'Hole', 'Height+2 mm')
    finish(p, material='Machined brass' if earth else 'Copper bar')
    return p


def insulator(d):
    p = Part(**d, Lip='Height/6')
    p.cylinder('Insulator core', 'Outside*0.8', 'Height', body_name='Part')
    for i, z in enumerate([0, 'Height-Lip']):
        p.cylinder('End flange '+str(i+1), 'Outside', 'Lip', z, 'join')
    p.cylinder('Central rib', 'Outside*0.92', 'Lip/2', 'Height/2-Lip/4', 'join')
    for body, z in [('Lower', 0), ('Upper', 'Height-Depth')]:
        p.cylinder(body+' recess', 'Insert', 'Depth', z, 'cut', targets=['Part'])
        p.cylinder(body+' socket', 'Insert', 'Depth', z, body_name=body)
        p.cylinder(body+' hole', 'Nominal', 'Depth', z, 'cut', targets=[body])
        p.add('solid.thread', name=body+' thread', modeled=False,
              face=[d['Nominal']/2, 0, d['Depth']/2+(d['Height']-d['Depth'] if z else 0)])
    finish(p, material='Polyester', color='#9b484c')
    finish(p, ['Lower', 'Upper'], 'Machined brass')
    return p


def link(d):
    p = Part(**d)
    box(p, 'Link', [0, '-Width/2', 0], ['Pitch', 'Width', 'Gauge'], 'new', body_name='Part')
    for i, x in enumerate([0, 'Pitch']):
        cyl(p, 'Palm '+str(i+1), [x, 0, 0], 'Width', 'Gauge', 'Z', 'join')
        cyl(p, 'Eye '+str(i+1), [x, 0, -1], 'Hole', 'Gauge+2 mm')
    finish(p, material='Copper bar')
    return p


def stud(d):
    p = Part(**d, Base='Flange/4', Top='Panel+2*Base')
    p.cylinder('Panel sleeve', 'PanelHole', 'Top', body_name='Part')
    for i, z in enumerate([0, 'Panel+Base']):
        p.cylinder('Shoulder '+str(i+1), 'Flange', 'Base', z, 'join')
    p.bore('Top', 'Nominal')
    p.cylinder('Conductor', 'Nominal', 'Top+2*Projection', '-Projection', body_name='Stud')
    p.cylinder('Contact face', 'Nominal*1.65', 'Nominal/3', 'Top', 'join', targets=['Stud'])
    for label, z in [('Upper', d['Panel']+d['Flange']/2+d['Projection']*.7), ('Lower', -d['Projection']*.7)]:
        p.add('solid.thread', name=label+' stud thread', modeled=False, face=[d['Nominal']/2, 0, z])
    finish(p, material='Polyester', color='#bc5557')
    finish(p, 'Stud', 'Machined brass')
    return p


def jumper(d):
    p = Part(**d, Span='Pitch*3+Blade')
    box(p, 'Bridge', ['-Span/2', '-Thickness/2', 0], ['Span', 'Thickness', 'Height'], 'new', body_name='Part')
    for i in range(4):
        box(p, 'Prong '+str(i+1), [f'{i-1.5}*Pitch-Blade/2', '-Thickness/2', '-Reach'],
            ['Blade', 'Thickness', 'Reach'], 'join')
    box(p, 'Finger guard', ['-Span/2-Wall', '-Thickness/2-Wall', 0],
        ['Span+2*Wall', 'Thickness+2*Wall', 'Height+Wall'], 'new', body_name='Cover')
    box(p, 'Bridge pocket', ['-Span/2', '-Thickness/2', 0], ['Span', 'Thickness', 'Height'], targets=['Cover'])
    finish(p, 'Cover', 'Nylon', '#d37646')
    finish(p, material='Tinned copper')
    return p


def distribution():
    group = 'distribution'
    thread = ' Threads are cosmetic. The model is for layout and carries no electrical rating.'
    add(group, 'tapped-busbar', 'Tapped copper busbar', busbar,
        'Width Height Nominal Pitch Hole Margin',
        [(20, 5, 6, 20, 6.6, 10), (15, 5, 5, 15, 5.5, 8), (25, 5, 6, 25, 6.6, 12), (30, 10, 8, 30, 9, 15)],
        'distribution rail|power bar|мідна шина|розподільна шина',
        'Copper bar with six tapped positions and two end fixings.',
        'Check terminal spacing and insulator positions on a distribution bar.',
        'Pitch separates all eight centers. Margin is the distance from an end fixing to the bar end.'+thread,
        options=2, material='Copper')
    add(group, 'earth-terminal-bar', 'Earth terminal bar', lambda d: busbar(d, True),
        'Wire Pitch Width Height Nominal Hole Margin',
        [(5, 8, 8, 10, 4, 4.5, 5), (4, 7, 7, 9, 3, 3.5, 4.5), (6, 10, 10, 12, 5, 5.5, 6)],
        'grounding bar|PE bar|шина заземлення|нульова шина',
        'Brass strip with six transverse wire ports, intersecting taps and two mounting holes.',
        'Allow access to conductors from the side and clamping screws from above.',
        'Wire sets the port bore. Keep Nominal below Wire. Screws are excluded.'+thread,
        options=2, material='Brass')
    add(group, 'busbar-insulator', 'Busbar support insulator', insulator,
        'Height Nominal Outside Insert Depth', [(30, 6, 30, 12, 9), (20, 5, 22, 10, 7), (40, 8, 36, 15, 12), (51, 10, 42, 19, 15)],
        'insulated standoff|bus support|опорний ізолятор|ізолятор шини',
        'Ribbed insulating post with separate brass inserts at opposite ends.',
        'Space a connection bar above a mounting plate.',
        'Height sets the face spacing. Keep each insert Depth below half the height.'+thread,
        options=2, material='Polyester and brass', bodies=3)
    add(group, 'busbar-link', 'Copper busbar link', link,
        'Pitch Hole Width Gauge', [(25, 6.6, 15, 2), (20, 5.5, 12, 2), (30, 8.5, 18, 3), (40, 10.5, 22, 4)],
        'copper bridge|battery link|мідна перемичка|перемичка клем',
        'Flat copper bridge with rounded palms and a through hole at each end.',
        'Bridge two stud positions in a wiring layout.',
        'Pitch measures the stud spacing. Keep Width above Hole and check Gauge against the nut engagement.',
        options=2, material='Copper')
    add(group, 'feedthrough-stud', 'Insulated feedthrough stud', stud,
        'Nominal PanelHole Panel Flange Projection', [(6, 14, 3, 22, 16), (5, 12, 2, 18, 14), (8, 18, 4, 28, 20), (10, 22, 5, 32, 25)],
        'bulkhead terminal|power post|прохідна клема|прохідний ізолятор',
        'A double-ended stud and an insulating sleeve shown in the installed position.',
        'Place connections on opposite sides of a panel.',
        'Match Panel to the wall thickness. Projection includes the upper contact flange. '
        'The sleeve represents the installed insulation envelope.'+thread,
        options=2, bodies=2, material='Polyester and brass')
    add(group, 'terminal-jumper', 'Four-way terminal jumper', jumper,
        'Pitch Blade Reach Thickness Height Wall', [(5.2, 2, 9, .8, 4, 1), (3.5, 1.4, 7, .6, 3, .8), (6.2, 2.5, 10, 1, 5, 1), (8.2, 3, 12, 1.2, 6, 1.2)],
        'comb jumper|plug bridge|перемичка клемника|гребінчаста перемичка',
        'Four flat contacts with a common bridge and separate insulated grip.',
        'Check bridge pitch and insertion room over a terminal strip.',
        'Pitch sets the contact centers. Match Blade and Thickness to the slots and Reach to the insertion depth.',
        options=2, bodies=2, material='Tinned copper and nylon')


def indexes():
    for key, (name, desc) in GROUPS.items():
        (BASE/key/'index.yml').write_text(f'name: {name}\ndescription: {desc}\nitems:\n'+
            ''.join(f'  - {s}/item.yml\n' for s in ITEMS[key]))
    (BASE/'index.yml').write_text(
        'name: Wiring & power distribution\n'
        'description: Cable terminations, entries, routing and connection hardware for equipment layouts.\n'
        'groups:\n'+''.join(f'  - {k}/index.yml\n' for k in GROUPS))


if __name__ == '__main__':
    terminals()
    entry()
    routing()
    distribution()
    if len(sys.argv) == 1:
        indexes()
