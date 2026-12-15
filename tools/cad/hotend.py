"""Generate a matching set of 1.75 mm FDM parts. Run hotend.py [slug ...]."""
import sys
from math import isclose

from component import build
from configure_pairs import read
from enclosure_parts import box, drill
from hardware import hexagon, mm, profile
from motion import CHROME, ROOT, Part, run
from special_bearings import polymer
from threaded_parts import BRASS, thread

GROUP = 'cnc/printing'
HOT, COLD = 6, 8
BLOCK, STEM, ENGAGEMENT, COLD_LENGTH = 11.5, 7.5, 4.5, 10
TUBE, SOCKET, FEED = 4, 4.1, 2
ALUMINUM = '#b6c1ce'


def nozzle(d):
    p = Part(**d, Shoulder='TipLength + HeadHeight', Length='Shoulder + Stem',
             Transition='Land + (Feed - Orifice)/2')
    p.steps.extend(hexagon('Spanner flats', 'AcrossFlats', 'TipLength'))
    p.add('solid.extrude', name='Hex head', distance='HeadHeight', body_name='Nozzle')
    p.steps.extend(profile('Taper', [[0, 0], ['TipDiameter/2', 0],
                                     ['AcrossFlats*0.38', '-TipLength'], [0, '-TipLength']]))
    p.add('solid.revolve', name='Conical tip', axis='Z', operation='join')
    p.cylinder('Thread stock', 'Nominal', 'Stem', 'Shoulder', 'join')
    p.steps.extend(profile('Melt channel', [
        [0, 1], ['Orifice/2', 1], ['Orifice/2', '-Land'], ['Feed/2', '-Transition'],
        ['Feed/2', '-Length-1 mm'], [0, '-Length-1 mm']]))
    p.add('solid.revolve', name='Feed, taper and outlet', axis='Z', operation='cut')
    thread(p, d['Nominal'], d['TipLength'] + d['HeadHeight'] + d['Stem']/2)
    p.finish('Nozzle', BRASS, material='Brass')
    return p


def heater(d):
    p = Part(**d, TapDepth='(Height - Cartridge)/2 - 0.4 mm')
    box(p, 'Heater block', ['-Edge', '-Depth/2', 0], 'Width', 'Depth', 'Height')
    p.bore('Height', 'Nominal')
    thread(p, d['Nominal'], d['Height']/2, 'Nozzle and heat break')
    for label, x, z, bore in [('Heater', 'HeaterOffset', 'Height/2', 'Cartridge'),
                              ('Sensor', 'SensorOffset', 'SensorHeight', 'Sensor')]:
        drill(p, 'Heater block', [x, '-Depth/2 - 1 mm', z], bore, 'Depth + 2 mm', label + ' bore', 'Y')
    # Relieve the inner end at the curved cartridge seat. The screw thread
    # terminates at a full circular shoulder just before that intersection.
    drill(p, 'Heater block', ['HeaterOffset', 0, 'Height/2'], 'SetScrew + 0.4 mm',
          'Height/2 - TapDepth', 'Screw relief')
    drill(p, 'Heater block', ['HeaterOffset', 0, 'Height - TapDepth'], 'SetScrew',
          'TapDepth + 1 mm', 'Grub screw bore')
    p.add('solid.thread', name='Cartridge retention', modeled=True, tip='both',
          face=[d['HeaterOffset'] + d['SetScrew']/2, 0, d['Height'] - 1])
    p.finish('Heater block', ALUMINUM, material='Aluminum')
    return p


def throat(d):
    p = Part(**d, Shoulder='HotLength + NeckLength', Length='Shoulder + ColdLength')
    p.cylinder('Hot end', 'HotDiameter', 'HotLength', body_name='Heat break')
    p.cylinder('Thin neck', 'NeckDiameter', 'NeckLength', 'HotLength', 'join')
    p.cylinder('Cold end', 'ColdDiameter', 'ColdLength', 'Shoulder', 'join')
    p.bore('Length', 'Feed')
    p.cylinder('Tube stop', 'Socket', 'SocketDepth + 1 mm', 'Length - SocketDepth', 'cut')
    thread(p, d['HotDiameter'], d['HotLength']/2, 'Block thread')
    thread(p, d['ColdDiameter'], d['HotLength'] + d['NeckLength'] + d['ColdLength']/2, 'Sink thread')
    p.finish('Heat break', CHROME, material='Stainless Steel')
    return p


def sink(d):
    p = Part(**d, Stack='7 * FinPitch + FinThickness', Length='Foot + Stack + Groove + Lip')
    # One turned profile keeps the fin roots integral with the threaded core.
    section = [[0, 0], ['Core/2', 0]]
    for i in range(8):
        z = f'-Foot - {i} * FinPitch'
        section.extend([['Core/2', z], ['Outside/2', z],
                        ['Outside/2', z + ' - FinThickness'], ['Core/2', z + ' - FinThickness']])
    section.extend([['Core/2', 'Lip - Length'], ['MountDiameter/2', 'Lip - Length'],
                    ['MountDiameter/2', '-Length'], [0, '-Length']])
    p.steps.extend(profile('Fin stack', section))
    p.add('solid.revolve', name='Fins and mounting groove', axis='Z', body_name='Heat sink')
    p.bore('Length', 'TubeBore')
    p.cylinder('Heat break socket', 'Nominal', 'TapDepth + 1 mm', -1, 'cut')
    thread(p, d['Nominal'], d['TapDepth']/2)
    p.finish('Heat sink', ALUMINUM, material='Aluminum')
    return p


def guide(d):
    p = Part(**d)
    p.cylinder('Guide stock', 'Outside', 'Length', body_name='Guide tube')
    p.bore('Length', 'Feed')
    polymer(p, ['Guide tube'], 'PTFE', '#c9deeb', 2.2)
    return p


def check(folder, make):
    for path in [folder / 'model.sc', *sorted((folder / 'variants').glob('*.sc'))]:
        doc = read(path)
        d = {p['name']: float(p['expr'].split()[0]) for p in doc['params'] if p['name'] in doc['favorites']}
        expected = []
        outside, inside = [], []
        if make == nozzle:
            name = 'Nozzle'
            length = d['TipLength'] + d['HeadHeight'] + d['Stem']
            expected = [(HOT, False, STEM)]
            assert d['Feed'] == FEED and d['Orifice'] < d['TipDiameter']
            outside = [[d['Orifice']/2 - .02, 0, d['Land']/2], [.98, 0, length/2]]
            inside = [[d['Orifice']/2 + .02, 0, d['Land']/2], [1.02, 0, length/2]]
        elif make == heater:
            name, length = 'Heater block', BLOCK
            expected = [(HOT, True, BLOCK), (3, True, (length-d['Cartridge'])/2 - .4)]
            assert d['HeaterOffset'] - d['SensorOffset'] > d['Cartridge']/2
            for y in [-d['Depth']/2+.1, 0, d['Depth']/2-.1]:
                outside.extend([[d['HeaterOffset'], y, length/2], [d['SensorOffset'], y, d['SensorHeight']]])
            outside.extend([[d['HeaterOffset'], 0, length/2+i*(length/2-.1)/12] for i in range(13)])
            inside = [[d['SensorOffset'] - d['Sensor']/2 - .1, 0, d['SensorHeight']]]
        elif make == throat:
            name = 'Heat break'
            length = d['HotLength'] + d['NeckLength'] + d['ColdLength']
            expected = [(HOT, False, ENGAGEMENT), (COLD, False, COLD_LENGTH)]
            assert d['Feed'] == FEED and d['Socket'] > TUBE
            outside = [[2, 0, length-.1], [.98, 0, length-d['SocketDepth']-.1]]
            inside = [[1.02, 0, length-d['SocketDepth']-.1]]
        elif make == sink:
            name = 'Heat sink'
            length = d['Foot'] + 7*d['FinPitch'] + d['FinThickness'] + d['Groove'] + d['Lip']
            expected = [(COLD, True, COLD_LENGTH)]
            assert d['TubeBore'] > TUBE and d['FinThickness'] < d['FinPitch']
            outside = [[2, 0, length - .1]]
            inside = [[d['Outside']/2-.1, 0, d['Foot']+d['FinPitch']*i+d['FinThickness']/2] for i in range(8)]
        else:
            name, length = 'Guide tube', d['Length']
            assert d['Outside'] == TUBE and d['Feed'] == FEED
            outside = [[.98, 0, length/2]]
            inside = [[1.02, 0, length/2]]
        outside.extend([[0, 0, (i+.5)*length/50] for i in range(50)])
        p = Part()
        p.add('inspect.measure')
        p.add('model.threads')
        p.add('inspect.classify_points', body=name, points=outside+inside)
        measure, threads, samples = run(p.steps, '--in', path)
        body, = measure['bodies']
        assert body['closed'] and isclose(body['bbox']['max'][2], length, abs_tol=.001), path
        assert isclose(body['bbox']['min'][2], 0, abs_tol=.001), path
        for t, (size, internal, extent) in zip(threads['threads'], expected, strict=True):
            assert t['internal'] == internal and t['designation'] == f'M{size}' and t['hand'] == 'right', path
            assert isclose(t['pitch'], {3: .5, 6: 1, 8: 1.25}[size]), path
            assert isclose(t['end']-t['start'], extent, abs_tol=.001), path
        for i, result in enumerate(samples['results']):
            assert result['class'] == ('outside' if i < len(outside) else 'inside'), (path, i, result)


def add(slug, title, make, rows, *, keywords, **data):
    if sys.argv[1:] and slug not in sys.argv[1:]:
        return
    build(GROUP, slug, title, make, rows, keywords=['3D printer', 'filament', 'FDM', 'hotend',
          '3д принтер', 'хотенд', 'філамент', *keywords], **data)
    check(ROOT.parent / GROUP / slug, make)


if __name__ == '__main__':
    # The two mating ends meet inside the block before the hex touches it.
    assert 0 < STEM + ENGAGEMENT - BLOCK < 1 and TUBE < SOCKET and 1.75 < FEED
    add('brass-nozzle', 'M6 brass nozzle', nozzle,
        [dict(Orifice=o, Nominal=HOT, Stem=STEM, Feed=FEED, Land=.45, TipDiameter=1.6,
              TipLength=2.5, HeadHeight=3, AcrossFlats=7) for o in [.4, .2, .25, .3, .5, .6, .8, 1]],
        options={'Orifice': 'Orifice', 'Thread': 'M6'},
        specs={'Material': 'Brass', 'Pitch': '1 mm', 'Across flats': 'AcrossFlats', 'Filament': '1.75 mm'},
        seat={'Thread length': 'Stem', 'Feed bore': 'Feed', 'Outlet land': 'Land'},
        notes={'Orifice': 'Outlet diameter at the tip. Keep smaller than Feed and TipDiameter.',
               'Land': 'Length of the narrow cylindrical section after the internal taper.'},
        description='A brass nozzle with a 7 mm hex, an M6 × 1 stem and a tapered melt channel.',
        application='Check tool clearance and nozzle projection on a 1.75 mm filament print head.',
        principle='Orifice controls the outlet. Feed sets the inlet diameter. The taper connects both bores inside the conical tip.',
        keywords=['nozzle tip', 'сопло', 'латунне сопло'])
    add('heater-block', 'Hotend heater block', heater,
        [dict(Width=w, Depth=16, Height=BLOCK, Nominal=HOT, Edge=5, Cartridge=6.1, HeaterOffset=x,
              Sensor=s, SensorHeight=2.75, SensorOffset=5, SetScrew=3)
         for w, x, s in [(20, 9.5, 3.1), (22, 10.5, 2.1)]],
        options={'Width': 'Width', 'Sensor bore': 'Sensor', 'Thread': 'M6'},
        specs={'Material': 'Aluminum', 'Thickness': 'Height', 'Depth': 'Depth', 'Pitch': '1 mm'},
        seat={'Cartridge bore': 'Cartridge', 'Heater offset': 'HeaterOffset', 'Grub screw': 'M3'},
        notes={'Height': 'Combined thread engagement of nozzle and heat break.',
               'HeaterOffset': 'Cartridge axis from the filament centerline. The retaining screw follows it.'},
        description='An aluminum block with a through M6 × 1 thread, a heater bore, an M3 set screw hole and a sensor bore.',
        application='Lay out cartridge and sensor access in an FDM print head.',
        principle='The nozzle and heat break seat against each other inside the 11.5 mm block. Their combined threaded lengths leave 0.5 mm between the hex and block.',
        keywords=['cartridge', 'thermistor', 'нагрівальний блок', 'термістор'])
    add('heat-break', 'Hotend heat break', throat,
        [dict(HotDiameter=HOT, ColdDiameter=COLD, HotLength=ENGAGEMENT, ColdLength=COLD_LENGTH,
              NeckLength=n, NeckDiameter=3.2, Feed=FEED, Socket=SOCKET, SocketDepth=5) for n in [3, 5]],
        options={'Neck length': 'NeckLength', 'Hot thread': 'M6', 'Cold thread': 'M8'},
        specs={'Material': 'Stainless steel', 'Feed bore': 'Feed', 'Neck diameter': 'NeckDiameter'},
        seat={'Block engagement': 'HotLength', 'Sink engagement': 'ColdLength',
              'Tube socket': 'Socket', 'Socket depth': 'SocketDepth'},
        notes={'NeckLength': 'Gap between the heater and heat sink. Retain both thread engagement lengths.',
               'SocketDepth': 'Depth of the guide tube seat from the M8 end. Keep within ColdLength.'},
        description='A hollow stainless steel throat with an M6 × 1 hot end and M8 × 1.25 cold end.',
        application='Connect the heater block to a finned heat sink with a continuous filament passage.',
        principle='The guide tube stops at the shoulder inside the cold end. The smaller feed bore runs through the neck to the nozzle.',
        keywords=['throat', 'heatbreak', 'термобар’єр', 'термобарєр', 'горло'])
    add('hotend-heatsink', 'Finned hotend heat sink', sink,
        [dict(Outside=diameter, Core=12, FinThickness=1, FinPitch=2.5, Foot=2, Groove=5, Lip=3,
              MountDiameter=16, Nominal=COLD, TapDepth=COLD_LENGTH, TubeBore=4.2) for diameter in [22, 20, 25]],
        options={'Fin diameter': 'Outside', 'Thread': 'M8'},
        specs={'Material': 'Aluminum', 'Fins': '8', 'Fin pitch': 'FinPitch', 'Fin thickness': 'FinThickness'},
        seat={'Tap depth': 'TapDepth', 'Guide bore': 'TubeBore', 'Groove width': 'Groove',
              'Groove diameter': 'Core', 'Lip diameter': 'MountDiameter'},
        notes={'FinPitch': 'Axial distance between neighboring fins. Keep larger than FinThickness.'},
        description='A turned aluminum heat sink with eight annular fins, a mounting groove and an M8 × 1.25 socket.',
        application='Check fan duct and carriage clearances around the cold end.',
        principle='The tube bore continues through the threaded socket to the heat break. FinPitch changes the overall stack length.',
        keywords=['heatsink', 'cooling', 'радіатор', 'охолодження'])
    add('ptfe-guide', 'PTFE filament guide tube', guide,
        [dict(Length=l, Outside=TUBE, Feed=FEED) for l in [40, 25, 60, 100, 250, 500]],
        options={'Length': 'Length', 'Outside diameter': 'Outside'},
        specs={'Material': 'PTFE', 'Bore': 'Feed', 'Filament': '1.75 mm'},
        seat={'Wall': lambda d: mm((d['Outside'] - d['Feed'])/2)},
        description='Straight 4 × 2 mm PTFE tubing for the filament path.',
        application='Route 1.75 mm filament into the cold end of an extruder.',
        principle='The 4 mm tube passes through the heat sink and seats in the heat break. Length is the straight cut length.',
        keywords=['Bowden tube', 'трубка', 'тефлонова трубка', 'боуден'])
