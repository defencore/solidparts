"""Build editable seal sections, face pairs and mounting magnets."""
from component import build
from hardware import mm, profile
from motion import Part, CHROME
from special_bearings import polymer


def rubber(p, body):
    polymer(p, [body], 'EPDM', '#353f49', 1.16)
    return p


def ring(d):
    p = Part(**d)
    p.add('solid.torus', name='Round cord', body_name='Seal', major='(Bore+Section)/2',
          minor='Section/2', center=[0, 0, 'Section/2'])
    return rubber(p, 'Seal')


def flange(d):
    p = Part(**d)
    p.cylinder('Sheet blank', 'Outside', 'Thickness', body_name='Gasket')
    p.bore('Thickness')
    p.add('solid.cylinder', name='Fixing hole', operation='cut', diameter='Hole',
          height='Thickness+2 mm', base=['BoltCircle/2', 0, -1])
    p.add('solid.pattern.circular', name='Four clearances', features=['Fixing hole'], axis='Z', count=4)
    return rubber(p, 'Gasket')


def frame(d):
    p = Part(**d)
    p.add('solid.box', name='Sheet', length='Length', width='Width', height='Thickness',
          body_name='Frame', corner=['-Length/2', '-Width/2', 0])
    p.add('solid.box', name='Window', length='Length-2*Band', width='Width-2*Band',
          height='Thickness+2 mm', operation='cut', corner=['Band-Length/2', 'Band-Width/2', -1])
    return rubber(p, 'Frame')


def strip(d):
    p = Part(**d)
    if 'Panel' in d:
        p.add('solid.box', name='Outer extrusion', body_name='Trim', length='Length',
              width='Panel+2*Wall', height='Depth+Wall', corner=[0, '-Panel/2-Wall', 0])
        p.add('solid.box', name='Panel slot', operation='cut', length='Length+2 mm',
              width='Panel', height='Depth+1 mm', corner=[-1, '-Panel/2', -1])
        name = 'Trim'
    else:
        name = 'Cord'
        p.add('solid.cylinder', name=name, body_name=name, axis='X', diameter='Diameter', height='Length')
        if 'Wall' in d:
            p.add('solid.cylinder', name='Hollow core', axis='X', operation='cut',
                  base=[-1, 0, 0], diameter='Diameter-2*Wall', height='Length+2 mm')
            p.add('solid.box', name='Adhesive land', operation='cut', length='Length+2 mm',
                  width='Diameter+2 mm', height='Wall/2+1 mm',
                  corner=[-1, '-Diameter/2-1 mm', '-Diameter/2-1 mm'])
    return rubber(p, name)


def faces(d):
    p = Part(**d, Nose='(Outside-Bore)/8', Step='RotorLength/4')
    p.cylinder('Stationary seat', 'Outside', 'SeatLength', body_name='Seat')
    p.bore('SeatLength', 'Bore+Nose')
    polymer(p, ['Seat'], 'Ceramic', '#e1ddca', 3.8)
    p.cylinder('Running face', 'Outside-Nose*2', 'Step', 'SeatLength', body_name='Rotor')
    p.cylinder('Rotating ring', 'Outside', 'RotorLength-Step', 'SeatLength+Step', 'join', targets=['Rotor'])
    p.bore('RotorLength+SeatLength', targets=['Rotor'])
    polymer(p, ['Rotor'], 'Carbon', '#3b4652', 1.8)
    return p


def packing_driver(d):
    p = Part(**d)
    p.cylinder('Follower', 'Outside', 'Length', body_name='Driver')
    p.cylinder('Grip flange', 'Flange', 'Rim', 'Length', 'join')
    p.bore('Length+Rim')
    p.add('solid.box', name='Open sector', operation='cut', length='Flange', width='Flange/2',
          height='Length+Rim+2 mm', corner=['-Flange/2',0,-1])
    p.finish('Driver', '#bbc6ce', material='Aluminum')
    return p


def bead(d):
    p = Part(**d)
    p.add('solid.torus', name='Continuous bead', major='CenterDiameter/2', minor='Section/2',
          center=[0,0,'Section/2'], body_name='Bead')
    p.add('solid.box', name='Bond face', operation='cut', length='CenterDiameter+2*Section',
          width='CenterDiameter+2*Section', height='Section/2+1 mm',
          corner=['-CenterDiameter/2-Section','-CenterDiameter/2-Section',-1])
    p.add('solid.move', name='Seat on flange', bodies=['Bead'], translate=[0,0,'-Section/2'])
    polymer(p, ['Bead'], 'Sealant bead', '#b94638', 1.15)
    return p


def seals():
    build('sealing/packing', 'packing-driver', 'Split packing driver', packing_driver,
          [dict(Bore=d+0.5, Outside=d+2*w-.5, Length=l, Flange=d+4*w, Rim=w)
           for d,w,l in [(20,5,30), (10,3,20), (15,4,24), (30,6,42)]],
          options={'Bore':'Bore', 'Outside diameter':'Outside', 'Length':'Length'},
          specs={'Material':'Aluminum','Flange diameter':'Flange'},
          description='Half-shell tool for an annular packing recess around an existing shaft.',
          application='Check whether the driver can reach the bottom of the recess beside the shaft.',
          principle='Bore and Outside set the two guide surfaces. Length excludes the end flange.',
          keywords=['packing tool','packing tamper','gland packing','оправка','сальникова набивка'])
    build('sealing/packing', 'sealant-bead', 'Circular sealant bead', bead,
          [dict(CenterDiameter=d, Section=w) for d,w in [(40,3),(20,2),(30,2.5),(60,4),(100,5)]],
          options={'Center diameter':'CenterDiameter', 'Bead width':'Section'},
          specs={'Free height':lambda d:mm(d['Section']/2)},
          description='A semicircular bead following a closed circular path on a flange.',
          application='Reserve a continuous sealing path clear of bolt holes and ports.',
          principle='CenterDiameter locates the path. Section gives the footprint width before compression. No spreading or curing is simulated.',
          keywords=['sealants','formed in place gasket','герметик','валик герметика'])
    build('sealing/static', 'epdm-o-ring', 'EPDM O-ring', ring,
          [dict(Bore=b, Section=s) for b, s in [(24, 3), (4, 1), (8, 1.5), (12, 2), (16, 2.5),
                                                 (20, 3), (30, 3), (40, 3.5), (50, 4), (80, 5), (100, 5)]],
          options={'Inside diameter': 'Bore', 'Cross section': 'Section'},
          specs={'Material': 'EPDM', 'Outside diameter': lambda d: mm(d['Bore']+2*d['Section'])},
          description='Round elastomer ring in its free state, from 4 to 100 mm inside diameter.',
          application='Place the ring in a cover or flange layout before sizing a groove.',
          principle='Bore is the free inside diameter. Section is the cord diameter. Allow for compression separately.',
          keywords=['oring', 'round seal', 'кільце ущільнювальне', 'ущільнювач', 'о-ринг'])
    build('sealing/static', 'flange-gasket', 'Four-hole flange gasket', flange,
          [dict(Bore=b, Outside=o, BoltCircle=c, Hole=h, Thickness=t) for b,o,c,h,t in
           [(30,64,50,5.5,2), (12,38,28,3.5,1), (20,50,38,4.5,1.5), (40,80,64,6.6,2), (60,104,84,9,3)]],
          options={'Bore':'Bore', 'Bolt circle':'BoltCircle', 'Thickness':'Thickness'},
          specs={'Outside diameter':'Outside', 'Material':'EPDM'}, seat={'Bolt holes':lambda d:'4 × Ø'+mm(d['Hole'])},
          description='Flat flange seal with four equally spaced bolt clearances.',
          application='Match a pump port or inspection cover with a round opening.',
          principle='BoltCircle passes through all four hole centers. Hole controls each clearance independently.',
          keywords=['flat gasket', 'фланцева прокладка', 'ущільнення', 'прокладки'])
    build('sealing/static', 'cover-gasket', 'Rectangular cover gasket', frame,
          [dict(Length=l, Width=w, Band=b, Thickness=t) for l,w,b,t in
           [(100,60,5,2), (40,30,3,1), (65,45,4,1.5), (120,85,6,2), (200,120,8,3)]],
          options={'Length':'Length', 'Width':'Width', 'Thickness':'Thickness'},
          specs={'Band width':'Band', 'Material':'EPDM'},
          description='One-piece frame gasket for a flat enclosure lid.',
          application='Align the outer perimeter with the cover and leave the central opening clear.',
          principle='Length and Width set the outside edges. Band insets all four sides of the opening.',
          keywords=['flat seal', 'box gasket', 'прокладка кришки', 'ущільнювач корпусу'])
    for slug, name, rows, options, details, terms in [
            ('seal-cord', 'Round sealing cord',
             [dict(Diameter=d, Length=l) for d,l in [(4,60), (1.5,30), (2,40), (3,50), (6,100), (8,120)]],
             {'Diameter':'Diameter', 'Length':'Length'},
             'Set Diameter to the round cord section and Length to the straight cut length.',
             ['cord stock', 'rubber cord', 'ущільнювальний шнур', 'гумовий шнур']),
            ('edge-trim', 'U-channel edge seal',
             [dict(Panel=w, Wall=t, Depth=h, Length=60) for w,t,h in [(2,1.5,8),(1,1,5),(1.5,1,6),(3,2,10),(5,2,12)]],
             {'Panel thickness':'Panel', 'Wall':'Wall', 'Depth':'Depth', 'Length':'Length'},
             'Panel sets the open slot width. Depth is the clear insertion length below the bridge.',
             ['edge trim', 'rubber channel', 'профіль', 'кант', 'крайовий ущільнювач']),
            ('bulb-seal', 'Flat-base bulb seal',
             [dict(Diameter=d, Wall=t, Length=l) for d,t,l in [(10,1.5,80),(6,1,60),(8,1,60),(12,1.5,100),(16,2,100)]],
             {'Diameter':'Diameter', 'Wall':'Wall', 'Length':'Length'},
             'Diameter sets the tube envelope. The flat removes half a wall thickness to create the bonding surface.',
             ['weatherstripping', 'door seal', 'weather strip', 'ущільнювач дверей', 'порожнистий профіль'])]:
        build('sealing/profiles', slug, name, strip, rows, options=options, specs={'Material':'EPDM'},
              description=name + ' shown straight and uncompressed.',
              application='Check the available section along a panel edge or cover joint.',
              principle=details, keywords=terms)
    build('sealing/rotary', 'mechanical-face-seal', 'Mechanical face seal', faces,
          [dict(Bore=b, Outside=o, SeatLength=s, RotorLength=r) for b,o,s,r in
           [(12,26,5,7), (8,19,4,5), (10,22,5,6), (16,32,6,8), (20,38,7,9), (25,45,8,10)]],
          options={'Shaft diameter':'Bore', 'Outside diameter':'Outside'},
          specs={'Stationary seat':'SeatLength', 'Rotor':'RotorLength', 'Material':'Carbon / ceramic'},
          seat={'Total length':lambda d:mm(d['SeatLength']+d['RotorLength'])},
          description='Two mating seal faces with a stepped carbon runner and ceramic seat.',
          application='Reserve space around a rotating shaft at a pump housing.',
          principle='The seat has radial clearance around the shaft. The model includes the face pair only. Add the preload mechanism and secondary seals separately.',
          keywords=['mechanical seals', 'pump seal', 'торцеве ущільнення', 'сальник насоса'],
          bodies=2, source='Assembly')


def magnet(d):
    p = Part(**d)
    if 'Length' in d:
        p.add('solid.box', name='Block', body_name='Magnet', length='Length', width='Width',
              height='Thickness', corner=['-Length/2', '-Width/2', 0])
    elif 'Head' in d:
        p.steps.extend(profile('Countersink section', [
            ['Bore/2',0], ['Diameter/2',0], ['Diameter/2','-Thickness'], ['Head/2','-Thickness'],
            ['Bore/2','(Head-Bore)/2-Thickness']]))
        p.add('solid.revolve', name='Countersunk disc', axis='Z', body_name='Magnet')
    else:
        p.cylinder('Disc', 'Diameter', 'Thickness', body_name='Magnet')
        if 'Bore' in d:
            p.bore('Thickness')
    p.add('material.create', name='NdFeB', density_g_cm3=7.5, color=CHROME)
    p.finish('Magnet', CHROME, .24, material='NdFeB')
    return p


def magnets():
    for shape, name, columns, rows, terms, detail in [
            ('disc', 'Disc magnet', ['Diameter','Thickness'],
             [(10,3),(3,1),(4,2),(5,2),(6,2),(8,3),(12,3),(15,5),(20,5),(25,5)],
             ['disk', 'round', 'круглий', 'дисковий'], 'Place the disc in a cylindrical pocket.'),
            ('block', 'Block magnet', ['Length','Width','Thickness'],
             [(20,10,3),(5,3,1),(10,5,2),(15,5,3),(25,10,5),(40,10,5)],
             ['bar', 'rectangular', 'прямокутний'], 'Match the block to a rectangular recess.'),
            ('ring', 'Ring magnet', ['Diameter','Bore','Thickness'],
             [(15,6,4),(6,2,2),(10,4,3),(20,8,5),(25,10,5),(30,15,6)],
             ['annular', 'кільцевий'], 'Center the ring on a locating boss or shaft.'),
            ('countersunk', 'Countersunk magnet', ['Diameter','Bore','Head','Thickness'],
             [(15,3.4,6.5,4),(10,2.4,4.6,3),(20,4.5,8.5,5),(25,5.5,10.5,6),(32,6.6,12.6,7)],
             ['screw mount', 'потай', 'під гвинт'], 'Bore is the screw clearance. Head sets the large end of the 90° countersink.')]:
        build('fastening/magnets', shape+'-magnet', name, magnet,
              [dict(zip(columns, row, strict=True)) for row in rows], options={k:k for k in columns},
              specs={'Material':'NdFeB'}, description='Neodymium ' + name.lower() + ' for positioning and retention.',
              application=detail, principle='Use the nominal envelope for fit checks. Allow for any adhesive or coating in the mating part. Magnetic strength is not calculated.',
              keywords=['magnet', 'neodymium', 'магніт', 'магніти', 'неодимовий', *terms])


if __name__ == '__main__':
    seals()
    magnets()
