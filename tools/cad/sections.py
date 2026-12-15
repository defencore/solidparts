"""Cut-to-length frame sections, all measured from the end face at Z = 0."""
from math import isclose, pi
import sys

from component import build
from enclosure_parts import box, drill
from hardware import mm
from motion import Part, ROOT, STEEL, run

GROUP = 'enclosures/sections'
AL = '#afbecb'


def section(d, shape):
    p = Part(**d)
    if shape == 'round-tube':
        p.cylinder('Round stock', 'Diameter', 'Length', body_name='Section')
        p.bore('Length', 'Diameter - 2 * Wall')
    elif shape == 'flat-bar':
        box(p, 'Section', ['-Width/2', 0, 0], 'Width', 'Thickness', 'Length')
    else:
        if shape == 'square-tube':
            p.add('parameters.add', name='Height', expression='Width')
        box(p, 'Section', ['-Width/2', 0, 0], 'Width', 'Height', 'Length')
        # Extend the cut past open faces. Closed tubes retain four walls.
        width = 'Width - 2 * Wall' if shape != 'aluminum-angle' else 'Width + 1 mm'
        depth = 'Height - 2 * Wall' if shape.endswith('tube') else 'Height + 1 mm'
        box(p, 'Section', ['-Width/2 + Wall', 'Wall', -1], width, depth, 'Length + 2 mm',
            'Inside faces', 'cut')
    p.finish('Section', AL, material='Aluminum')
    return p


def top_hat(d):
    p = Part(**d, HalfSpan='(SlotLength-SlotWidth)/2', Lip='(Width-BaseWidth)/2+Wall')
    box(p, 'Rail', ['-BaseWidth/2', 0, 0], 'BaseWidth', 'Wall', 'Length')
    for side, x, edge in [('Left','-BaseWidth/2','-Width/2'),
                          ('Right','BaseWidth/2-Wall','BaseWidth/2-Wall')]:
        box(p, 'Rail', [x, 'Wall', 0], 'Wall', 'Height-2*Wall', 'Length', side+' web')
        box(p, 'Rail', [edge, 'Height-Wall', 0], 'Lip', 'Wall', 'Length', side+' flange')
    p.add('parameters.add', name='Slots', unit='', expression='max(1, floor(Length / Pitch))')
    p.add('parameters.add', name='First', expression='(Length-(Slots-1)*Pitch)/2')
    box(p, 'Rail', ['-SlotWidth/2', -1, 'First-HalfSpan'], 'SlotWidth', 'Wall+2 mm',
        '2*HalfSpan', 'Slot center', 'cut')
    for name, z in [('Start', 'First-HalfSpan'), ('End', 'First+HalfSpan')]:
        drill(p, 'Rail', [0,-1,z], 'SlotWidth', 'Wall+2 mm', name+' arc', 'Y')
    p.add('solid.pattern.rectangular', name='Fastening slots', features=['Slot center','Start arc','End arc'],
          dir1=[0,0,1], count1='Slots', spacing1='Pitch')
    p.finish('Rail', STEEL)
    return p


def volume(d):
    # Independent section areas catch inverted cuts and missing slot instances.
    t, l = d.get('Wall'), d['Length']
    if 'Pitch' in d:
        w, h, b, r = d['Width'], d['Height'], d['BaseWidth'], d['SlotWidth']/2
        area = t * (b + 2*(h-2*t) + w-b+2*t)
        hole = pi*r*r + (d['SlotLength']-2*r)*2*r
        return area*l - (l//d['Pitch'])*hole*t
    if 'Diameter' in d:
        return pi*t*(d['Diameter']-t)*l
    if 'Thickness' in d:
        return d['Width']*d['Thickness']*l
    w = d['Width']
    h = d.get('Height', w)
    return (w*h - (w-d['sides']*t)*(h-d['faces']*t))*l


def check(slug, rows):
    folder = ROOT.parent / GROUP / slug
    for path in folder.rglob('*.sc'):
        p = Part()
        p.add('config.table')
        p.add('inspect.measure')
        table, report = run(p.steps, '--in', path)
        d = next(row for row, cfg in zip(rows, table['rows'], strict=True) if cfg['name'] == table['active'])
        d = dict(d, sides=1 if slug=='aluminum-angle' else 2, faces=2 if slug.endswith('tube') else 1)
        def measured(report, dims):
            body, = report['bodies']
            assert body['closed'] and isclose(body['volume_mm3'],volume(dims),rel_tol=.00001), path
        measured(report, d)
        if path.name=='model.sc':
            resized = dict(d, Length=183)
            changes = {'Length':'183 mm'}
            if 'Wall' in d:
                resized['Wall'] *= .9
                changes['Wall'] = mm(resized['Wall'])
            _, result = run([dict(command='parameters.change', params=dict(changes=changes)),
                             dict(command='inspect.measure')], '--in',path)
            measured(result, resized)


def generate(only):
    def add(slug, name, rows, options, description, application, keywords, seat, **extra):
        if only and slug not in only:
            return
        rail = slug == 'din-rail'
        principle = ('The slot pattern stays centered. Keep Length at least two pitches and SlotLength below Pitch. '
                     'The section uses sharp bends for layout.' if rail else
                     'Length is the cut length along Z. Dimensions refer to the outside section with sharp corners.')
        build(GROUP, slug, name, top_hat if rail else lambda d: section(d, slug), rows,
              options=options, seat=seat, specs={'Material':'Steel' if rail else 'Aluminum'},
              description=description, application=application, principle=principle,
              notes={'Length':'Cut length measured along the Z axis.'},
              keywords=keywords + ([] if rail else ['aluminium', 'алюміній', 'алюмінієвий профіль', 'алюмінієва']),
              **extra)
        check(slug, rows)

    lengths = (100,300)
    def rows(fields, values):
        return [dict(zip(fields.split(), v, strict=True), Length=l) for v in values for l in lengths]

    size = {'Width':'Width', 'Height':'Height', 'Wall':'Wall', 'Length':'Length'}
    inside = {'Inside width':lambda d:mm(d['Width'] - 2*d['Wall']),
              'Inside height':lambda d:mm(d.get('Height',d['Width']) - 2*d['Wall'])}
    add('square-tube','Square aluminum tube',
        rows('Width Wall', [(20,2),(10,1),(15,1),(15,2),(20,1.5),(25,1.5),(25,2),(30,2),(40,2)]),
        {'Width':'Width','Wall':'Wall','Length':'Length'},
        'Hollow square extrusion with equal sides and uniform wall thickness.',
        'Build a frame or cut a hollow spacer. Width changes both outside dimensions.',
        ['square tube','box section','квадратна труба','профільна труба'],inside)
    add('rectangular-tube','Rectangular aluminum tube',
        rows('Width Height Wall', [(40,20,2),(20,10,1),(25,15,1.5),(30,15,1.5),(30,20,2),(40,20,1.5),(50,25,2),(60,40,2)]),
        size,'Hollow rectangular section with a constant wall on all four sides.',
        'Size the crossbeam of a gantry or a rectangular equipment frame.',
        ['rectangular tube','box section','прямокутна труба','профільна труба'],inside)
    add('round-tube','Round aluminum tube',
        rows('Diameter Wall', [(16,1),(8,1),(10,1),(12,1),(14,1),(18,1.5),(20,2),(25,2),(30,2)]),
        {'Diameter':'Diameter','Wall':'Wall','Length':'Length'},
        'Lightweight hollow tube with a concentric through bore.',
        'Fit a spacer, protective sleeve or crossbar by its inside and outside diameters.',
        ['round tube','tubing','кругла труба','трубка'],{'Bore':lambda d:mm(d['Diameter']-2*d['Wall'])})
    add('aluminum-angle','Aluminum angle',
        rows('Width Height Wall', [(20,20,2),(10,10,1),(15,15,1.5),(20,10,2),(25,15,1.5),(25,25,2),(30,30,2),(40,40,3)]),
        size,'L-section with independently adjustable legs and a shared thickness.',
        'Reinforce an enclosure edge or mount a shelf against a machine frame.',
        ['angle stock','L profile','кутник','куточок','Г-профіль'],{})
    add('u-channel','Aluminum U-channel',
        rows('Width Height Wall', [(20,15,2),(10,10,1),(15,15,1.5),(20,20,2),(25,15,2),(30,20,2)]),
        size,'Open channel with two equal flanges and a flat web.',
        'Guide a sliding panel or capture the edge of a removable cover.',
        ['U profile','U channel','швелер','П-профіль','П-подібний профіль'],
        {'Clear width':inside['Inside width'],'Clear depth':lambda d:mm(d['Height']-d['Wall'])})
    add('flat-bar','Aluminum flat bar',
        rows('Width Thickness', [(20,3),(10,2),(15,2),(20,2),(25,3),(30,3),(40,4),(50,5)]),
        {'Width':'Width','Thickness':'Thickness','Length':'Length'},
        'Solid rectangular strip for cutting or machining.',
        'Start a connecting link, mounting tab or flat stiffener from bar stock.',
        ['flat stock','strip','планка','смуга','шина алюмінієва'],{})
    add('din-rail','Slotted DIN rail',
        [dict(Width=35,BaseWidth=27,Height=7.5,Wall=1,SlotWidth=sw,SlotLength=18,Pitch=25,Length=l)
         for sw in (6.2,5.2) for l in (100,150,200,250,300,500)],
        {'Slot width':'SlotWidth','Length':'Length'},
        '35 × 7.5 mm top-hat rail with round-ended slots at 25 mm pitch.',
        'Plan the mounting row for terminal blocks, relays and controller modules.',
        ['DIN rail','TH35','TS35','35x7.5','дин рейка','дін рейка','DIN рейка','монтажна рейка'],
        {'Rail width':'Width','Rail height':'Height','Slot length':'SlotLength','Slot pitch':'Pitch',
         'Slots':lambda d:str(d['Length']//d['Pitch'])},standard='TH 35-7.5')


if __name__ == '__main__':
    generate(sys.argv[1:])
