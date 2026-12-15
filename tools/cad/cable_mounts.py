"""Cable protection, clips and tie anchors. Run with optional catalog slugs."""
import math
import sys
from component import build
from configure_pairs import read
from drive_parts import polygon
from hardware import mm
from motion import ROOT, Part, run
from special_bearings import polymer

GROUP = 'enclosures/cable-routing'
NYLON = 'Nylon 66'


def grommet(d):
    # Revolve a symmetric section about the cable axis. Flat shoulders bear
    # against the sheet. Only the outer lip and cable entrances are rounded.
    p = Part(**d, LipRadius='LipHeight/2', Rim='Outside/2-LipRadius',
             Shoulder='PanelThickness/2', EndZ='Shoulder+LipHeight',
             Roll='LipHeight/4', Throat='Bore/2+Roll')
    p.add('sketch.create', name='Lip and groove section', plane='XZ')
    p.add('sketch.line', points=[['Rim','-Shoulder'], ['PanelHole/2','-Shoulder'],
                                ['PanelHole/2','Shoulder'], ['Rim','Shoulder']], infer=False)
    p.add('sketch.arc.center_point', center=['Rim','Shoulder+LipRadius'],
          start='l3.end', end=['Rim','EndZ'])
    p.add('sketch.line', points=['a1.end',['Throat','EndZ']], infer=False)
    p.add('sketch.arc.center_point', center=['Throat','EndZ-Roll'],
          start='l4.end', end=['Bore/2','EndZ-Roll'])
    p.add('sketch.line', points=['a2.end',['Bore/2','Roll-EndZ']], infer=False)
    p.add('sketch.arc.center_point', center=['Throat','Roll-EndZ'],
          start='l5.end', end=['Throat','-EndZ'])
    p.add('sketch.line', points=['a3.end',['Rim','-EndZ']], infer=False)
    p.add('sketch.arc.center_point', center=['Rim','-Shoulder-LipRadius'],
          start='l6.end', end='l1.start')
    p.add('sketch.solve')
    p.add('sketch.finish')
    p.add('solid.revolve', name='Rounded retaining lips', body_name='Grommet', axis='Z')
    polymer(p, ['Grommet'], 'EPDM rubber', '#414652', 1.15)
    return p


def clip(d):
    # A continuous constant-thickness strap runs from one mounting ear to
    # the other. Leave a small gap between them in the unloaded position.
    p = Part(**d, R='Bundle/2', Outer='R+Thickness', Bend='min(0.8*Thickness,(R-Thickness-Gap)/2)',
             EarZ='Thickness+Gap', ElbowZ='EarZ+Thickness+Bend',
             BoltX='Outer-Length+Width/2', ElbowX='-Outer-Bend')
    p.add('sketch.create', name='Bent strap section', plane='XY')
    p.add('sketch.arc.center_point', center=[0,'Outer'], start=[0,0], end=['-Outer','Outer'])
    p.add('sketch.line', points=['a1.end',['-Outer','ElbowZ']], infer=False)
    p.add('sketch.arc.center_point', center=['ElbowX','ElbowZ'], clockwise=True,
          start='l1.end', end=['ElbowX','EarZ+Thickness'])
    p.add('sketch.line', points=['a2.end',['BoltX','EarZ+Thickness'],
                                ['BoltX','EarZ'],['ElbowX','EarZ']], infer=False)
    p.add('sketch.arc.center_point', center=['ElbowX','ElbowZ'],
          start='l4.end', end=['-R','ElbowZ'])
    p.add('sketch.line', points=['a3.end',['-R','Outer']], infer=False)
    p.add('sketch.arc.center_point', center=[0,'Outer'], clockwise=True,
          start='l5.end', end=[0,'Thickness'])
    p.add('sketch.line', points=['a4.end',['BoltX','Thickness'],['BoltX',0],'a1.start'],infer=False)
    p.add('sketch.solve')
    p.add('sketch.finish')
    p.add('solid.extrude', name='Band width', distance='Width', start_offset='-Width/2', body_name='P clip')
    p.add('solid.move', name='Lay flat', bodies=['P clip'], axis=[1,0,0], angle=90)
    for label,z in [('Lower',0),('Upper','EarZ')]:
        p.add('solid.cylinder', name=label+' rounded tab', base=['BoltX',0,z],
              diameter='Width', height='Thickness', operation='join')
    p.add('solid.cylinder', name='Aligned screw clearance', base=['BoltX',0,-1],
          diameter='Hole', height='EarZ+Thickness+2 mm', operation='cut')
    polymer(p, ['P clip'], NYLON, '#565f6e', 1.14)
    return p


def clipped_rectangle(p, name, a, b, bevel):
    # Keep the corner flats in the same proportion after a size change.
    polygon(p, name, [[a+'-'+bevel,b], ['-'+a+'+'+bevel,b],
                      ['-'+a,b+'-'+bevel], ['-'+a,'-'+b+'+'+bevel],
                      ['-'+a+'+'+bevel,'-'+b], [a+'-'+bevel,'-'+b],
                      [a,'-'+b+'+'+bevel], [a,b+'-'+bevel]])


def adhesive(d):
    p = Part(**d, Half='Side/2', Bridge='SlotWidth/2+Side*0.13',
             Bevel='Side*0.055', Deck='Pad+(Height-Pad-SlotHeight)*0.48')
    clipped_rectangle(p,'Plate outline','Half','Half','Bevel')
    p.add('solid.extrude', name='Bonding plate', distance='Deck-Pad', start_offset='Pad',
          body_name='Tie mount')
    clipped_rectangle(p,'Crown outline','Bridge','Bridge','Bevel')
    p.add('solid.extrude', name='Crown', distance='Height-Deck', start_offset='Deck', operation='join')
    for axis, x, y, length, width in [('X','-Half','-SlotWidth/2','Side','SlotWidth'),
                                       ('Y','-SlotWidth/2','-Half','SlotWidth','Side')]:
        p.add('solid.box', name=axis+' tie slot', corner=[x,y,'Deck'], length=length,
              width=width, height='SlotHeight', operation='cut')
    clipped_rectangle(p,'Tape outline','Half','Half','Bevel')
    p.add('solid.extrude', name='Adhesive backing', distance='Pad', body_name='Foam pad', operation='new')
    polymer(p, ['Tie mount'], NYLON, '#bcc8d2', 1.14)
    polymer(p, ['Foam pad'], 'Foam tape', '#516377', .35)
    return p


def saddle(d):
    p = Part(**d, HalfL='Length/2', HalfW='Width/2', Corner='Width*0.08',
             Entry='Height*0.55', Cradle='2*Length')
    clipped_rectangle(p,'Anchor outline','HalfL','HalfW','Corner')
    p.add('solid.extrude', name='Saddle', distance='Height', body_name='Saddle')
    p.add('solid.cylinder', name='Cable cradle', axis='Y', diameter='Cradle*2',
          base=[0,'-HalfW-1 mm','Height+sqrt(Cradle*Cradle-HalfL*HalfL)'],
          height='Width+2 mm', operation='cut')
    p.bore('Height','Hole')
    p.cylinder('Fastener recess','Recess','Height','Floor','cut')
    p.add('solid.box', name='Strap tunnel', length='Length+2 mm', width='SlotWidth', height='SlotHeight',
          corner=['-HalfL-1 mm','-SlotWidth/2','Entry'],operation='cut')
    polymer(p, ['Saddle'], NYLON, '#51637b', 1.14)
    return p


# Reference strap widths and thicknesses in the adjacent cable-tie family.
def tie_width(d):
    return mm(max(w for w,t in [(2.5,1),(3.6,1.2),(4.8,1.4),(7.6,1.8)]
                  if w < d['SlotWidth'] and t < d['SlotHeight']))


def generate(only):
    def add(slug, name, make, keys, data, **kwargs):
        if only and slug not in only:
            return
        rows = [dict(zip(keys.split(), row, strict=True)) for row in data]
        build(GROUP, slug, name, make, rows, **kwargs)
        verify(slug, make, rows)

    add('panel-grommet', 'Rubber panel grommet', grommet,
        'Bore PanelHole PanelThickness Outside LipHeight',
        [(b,h,t,o,lip) for b,h,o,lip,sheets in [
            (8,12,16,2.5,[2,1,3,4]), (2,5,8,1.5,[1,1.5,2]), (3,5,8,1.5,[1,1.5,2]),
            (4,8,11,2,[2,3]), (6,10,14,2.5,[1,1.5,2,3]), (10,12,16,2.5,[1,1.5,2,3]),
            (12,18,22,2.5,[1,2,3,4]), (16,22,27,3,[1,1.5,2,3])] for t in sheets],
        options={'Bore':'Bore','Panel hole':'PanelHole','Panel thickness':'PanelThickness'},
        specs={'Material':'EPDM rubber','Outside diameter':'Outside',
               'Height':lambda d:mm(d['PanelThickness']+2*d['LipHeight'])},
        seat={'Lip height':'LipHeight'},
        keywords=['cable grommet','wire bushing','feedthrough','прохідна втулка','гумова втулка',
                  'кабельний ввід','втулка для кабелю','захист кабелю'],
        description='Open rubber grommet with rounded entry lips and a groove for a sheet-metal panel.',
        application='Route a wire or small tube through the wall of an instrument enclosure.',
        principle='Set PanelHole to the cutout diameter and PanelThickness to the sheet thickness. '
                  'Bore is the clear passage. Keep Bore below PanelHole and Outside above PanelHole plus LipHeight. '
                  'The model represents the free shape without compression.',
        notes={'PanelHole':'Diameter at the root of the groove.', 'PanelThickness':'Gap between the lips.',
               'Bore':'Clear cable passage through the grommet.'})
    add('cable-p-clip', 'Nylon P-clip', clip, 'Bundle Length Width Hole Thickness Gap',
        [(9.5,26.6,12.3,5,1.1,.3), (3.1,16.9,9.6,4.8,.65,.15), (5,18.5,9.6,4.8,.75,.2),
         (6.3,20,10.1,4.6,.8,.2), (7.9,22.6,10,5,1,.25), (12.7,30.3,12.2,5,1.25,.3),
         (15.8,32.4,12.4,5,1.3,.3), (19.4,37.3,11.8,4.8,1.4,.4),
         (25.4,43.4,12,5,1.5,.4), (31.8,52.3,12,4.7,1.6,.45)],
        options={'Bundle diameter':'Bundle'}, specs={'Material':NYLON,'Length':'Length','Width':'Width',
                  'Band thickness':'Thickness','Ear gap':'Gap'},
        seat={'Mounting hole':'Hole','Axis to screw':lambda d:mm(d['Length']-(d['Width']+d['Bundle'])/2-d['Thickness'])},
        keywords=['cable clamp','P clamp','P clip','wire clip','nylon cable clip','кабельна скоба',
                  'скоба для кабелю','затискач кабелю','хомут під гвинт','кріплення кабелю'],
        description='One-piece nylon strap with a circular seat and two mounting tabs drilled on the same axis.',
        application='Fasten a cable bundle or pneumatic tube to a frame with one screw.',
        principle='Bundle sets the seat diameter. Set Width along the cable axis and Hole for both tabs. '
                  'Keep Length long enough for the screw to clear the bend. Gap is the free space before clamping.',
        notes={'Length':'Overall distance from the rounded tab end to the far side of the loop.',
               'Bundle':'Clear diameter inside the loop.', 'Gap':'Unloaded distance between the screw tabs.'})
    add('adhesive-tie-mount', 'Adhesive cable tie mount', adhesive, 'Side Height SlotWidth SlotHeight Pad',
        [(25,7.8,5.5,2.1,1), (19,4.8,4.5,1.6,.6), (20,6.7,5.1,1.8,.8),
         (30,8.2,8,2.4,1), (40,8.1,8.5,2.5,1)],
        options={'Side':'Side','Slot width':'SlotWidth'}, bodies=2,
        specs={'Material':NYLON,'Height':'Height','Pad thickness':'Pad'},
        seat={'Slot height':'SlotHeight','Tie width':tie_width},
        keywords=['zip tie base','four way cable tie mount','self adhesive','стяжка','майданчик для стяжки',
                  'самоклейний майданчик','площадка для хомута','основа для стяжки'],
        description='Square nylon tie base with a separate foam pad and two crossing strap passages.',
        application='Anchor a cable bundle on a flat enclosure wall without a mounting hole.',
        principle='Height includes Pad. Choose either slot direction for a single strap. '
                  'Keep the strap narrower and thinner than SlotWidth and SlotHeight. '
                  'Tie width lists the widest matching strap in the library.')
    add('saddle-tie-mount', 'Screw-on cable tie saddle', saddle,
        'Length Width Height SlotWidth SlotHeight Hole Recess Floor',
        [(15.8,10.3,7,5.1,1.7,4.5,8.3,1.2), (14.9,9.5,6.9,5.1,1.7,4.5,8.3,1.2),
         (22.2,15.9,9.7,8,2.2,6.6,12.5,1.6), (23.4,15.7,9.5,9.4,2.2,6.6,12.5,1.6)],
        options={'Length':'Length','Slot width':'SlotWidth'},
        specs={'Material':NYLON,'Width':'Width','Height':'Height'},
        seat={'Mounting hole':'Hole','Head recess':'Recess','Head clearance':lambda d:mm(.55*d['Height']-d['Floor']),
              'Slot height':'SlotHeight','Tie width':tie_width},
        keywords=['screw mount','saddle tie base','zip tie holder','cable tie holder','сідло для стяжки',
                  'майданчик під гвинт','майданчик для стяжки','тримач стяжки','хомут'],
        description='Single-screw anchor with a curved cable seat, recessed fixing and transverse strap passage.',
        application='Secure cable ties to a tapped frame or mounting plate using a low-profile screw.',
        principle='Match Hole to the fixing and Recess to the head. Keep the head below the strap passage. '
                  'Floor is the material below the head. Tie width lists the widest matching strap in the library.')


def verify(slug, make, rows):
    # Check both nominal envelopes and an independent edit outside the table.
    folder = ROOT.parent / GROUP / slug
    files = {read(f)['configs']['active']: f for f in folder.rglob('*.sc')}
    table = read(folder / 'model.sc')['configs']
    assert len(files) == len(rows)
    for row,d in zip(table['rows'], rows, strict=True):
        path = files[row['name']]
        key = next(iter(d))
        check = Part()
        for k in range(2):
            if k:
                check.add('parameters.change', name=key, expression=mm(d[key]+.1))
            check.add('inspect.measure')
            check.add('inspect.interference')
        reports = run(check.steps, '--in', path)
        for j,report in enumerate(reports[::3]):
            dim = {**d,key:d[key]+j*.1}
            if make == grommet:
                extents = [dim['Outside']]*2 + [dim['PanelThickness']+2*dim['LipHeight']]
            elif make == clip:
                extents = [dim['Length'], dim['Width'], dim['Bundle']+2*dim['Thickness']]
            elif make == adhesive:
                extents = [dim['Side'], dim['Side'], dim['Height']]
            else:
                extents = [dim['Length'], dim['Width'], dim['Height']]
            solids = report['bodies']
            for body in solids:
                assert body['volume_mm3'] > 0 and body['closed'] and body['kernel']['shells'] == 1, d
            for axis, expected in enumerate(extents):
                a = min(body['bbox']['min'][axis] for body in solids)
                b = max(body['bbox']['max'][axis] for body in solids)
                assert math.isclose(b-a,expected,abs_tol=.001), (slug,dim,axis,b-a,expected)


if __name__ == '__main__':
    generate(sys.argv[1:])
