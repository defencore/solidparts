"""Cable ends and tension links for mechanism layouts. All sizes in mm."""
from math import cos, pi, radians, sin
import sys

from component import build as export_family
from configure_pairs import read
from hardware import mm
from motion import Part, STEEL, CHROME, ROOT, run
from special_bearings import polymer


def turnbuckle(d):
    p = Part(**d, Stock='Shank*2.5', Depth='Shank*2', EyeRadius='(Opening+Shank)/2',
             Extension='max(0 mm,min(Travel,Adjustment))', Reach='Shank*2+Extension/2',
             EyePitch='BodyLength+2*Reach+2*EyeRadius', End='Shank*2')
    p.add('solid.box', name='Open barrel', body_name='Barrel', length='Stock', width='BodyLength',
          height='Depth', corner=['-Stock/2','-BodyLength/2','-Depth/2'])
    p.add('solid.box', name='Adjustment window', operation='cut', length='Shank*1.5',
          width='BodyLength-2*End', height='Depth+2 mm', corner=['-Shank*0.75','End-BodyLength/2','-Depth/2-1 mm'])
    p.add('solid.cylinder', name='Rod passage', axis='Y', diameter='Shank+0.1 mm', height='BodyLength+2 mm',
          operation='cut', base=[0, '-BodyLength/2-1 mm', 0])
    p.add('parameters.add', name='ThreadPitch', expression='Shank/6')
    p.add('solid.move', name='Opposed lead adjustment', bodies=['Barrel'], axis=[0,1,0],
          angle='180 deg*(Extension-Travel/2)/ThreadPitch')
    p.finish('Barrel', STEEL)
    for side, sign in [('Left', -1), ('Right', 1)]:
        p.add('solid.torus', name=side+' eye', body_name=side, major='EyeRadius',
              minor='Shank/2', center=[0, f'{sign}*EyePitch/2', 0])
        p.add('solid.cylinder', name=side+' rod', axis=[0, sign, 0], operation='join', targets=[side],
              diameter='Shank', height='Shank*2+End+Travel/2',
              base=[0, f'{sign}*(BodyLength/2-End-(Travel-Extension)/2)', 0])
    p.finish(['Left','Right'], CHROME)
    return p


def cable(d):
    p = Part(**d)
    name = 'Tether' if 'Eye' in d else 'Line'
    p.add('solid.cylinder', name='Straight span', axis='X', diameter='Diameter', height='Length',
          base=['-Length/2',0,0], body_name=name)
    if 'Eye' in d:
        for end, sign in [('A', 1), ('B', -1)]:
            p.add('solid.torus', name='Loop '+end, operation='join', major='(Eye+Diameter)/2',
                  minor='Diameter/2', center=[f'{sign}*(Length+Eye+Diameter)/2', 0, 0])
            p.add('solid.cylinder', name='Swage '+end, operation='join', axis=[-sign,0,0],
                  base=[f'{sign}*Length/2',0,0], diameter='Diameter*2.3', height='SleeveLength')
    p.finish(name, STEEL, material='Stainless Steel')
    return p


def cord(d):
    # A coil sweeps an axial sketch. At a steep pitch that makes the strands
    # wafer-thin. Carry a transverse section with both end faces normal to Z.
    p = Part(**d, Strand='Diameter*0.46', Orbit='Diameter-Strand')
    p.add('sketch.create', name='Helix', plane='XY')
    p.add('sketch.options', sketch_3d=True)
    p.add('sketch.equation_curve', x='Orbit/2*cos(360 deg*Length/Pitch*t)',
          y='Orbit/2*sin(360 deg*Length/Pitch*t)', z='Length*t', start=0, end=1, tolerance=.008)
    p.add('sketch.solve')
    p.add('sketch.finish')
    p.add('sketch.create', name='Section', plane='XY')
    p.add('sketch.circle.center', center=['Orbit/2', 0], diameter='Strand')
    p.add('sketch.solve')
    p.add('sketch.finish')
    p.add('solid.sweep', name='Lay', body_name='Strand A', sketch='Section',
          path_sketch='Helix', path=['w1'], orientation=[0,0,1])
    for name, angle in [('Strand B',120), ('Strand C',240)]:
        p.add('solid.move', name='Place '+name, bodies=['Strand A'], copy=True,
              axis=[0,0,1], angle=angle, body_name=name)
    polymer(p, ['Strand A','Strand B','Strand C'], 'Polyester cord', '#e2b96c', 1.38)
    p.add('browser.visibility', items=['Helix','Section'], visible=False)
    return p


def links(d):
    p = Part(**d, Radius='(InsideWidth+Wire)/2', Span='Pitch-InsideWidth',
             Pivot='(Pitch+Wire)/2', Arm='Pitch-Play-Pivot')
    for end in ['First','Last']:
        p.add('parameters.add', name=end+'Swing', unit='deg', expression='0 deg')
        p.add('parameters.add', name=end+'Tilt', unit='deg',
              expression=f'min(60 deg,max(-60 deg,{end}Swing))')
    bodies = []
    for label, sign in [('Center',0), ('First',-1), ('Last',1)]:
        bodies.append(label)
        for side, x in [('Top','Radius'), ('Bottom','-Radius')]:
            y = 'Span/2' if side == 'Top' else '-Span/2'
            feature = label+' '+side
            p.add('sketch.create', name=feature+' profile', plane='XZ', offset=y)
            p.add('sketch.circle.center', center=[x,0], diameter='Wire')
            p.add('sketch.solve')
            p.add('sketch.finish')
            operation = dict(body_name=label) if side == 'Top' else dict(operation='join', targets=[label])
            p.add('solid.revolve', name=feature, axis=dict(origin=[0,y,0], dir=[0,0,1]),
                  angle=180 if side == 'Top' else -180, **operation)
            if side == 'Top':
                for pos, base in [('L','-Radius'), ('R','Radius')]:
                    p.add('solid.cylinder', name=label+' side '+pos, axis='Y', diameter='Wire',
                          height='Span', base=[base,'-Span/2',0], operation='join', targets=[label])
        if sign:
            # Swing about the wire of the fixed link, not the moving link's center.
            p.add('solid.move', name=label+' link plane', bodies=[label], axis=[0,1,0], angle=90)
            angle = label+'Tilt'
            p.add('solid.move', name=label+' articulation', bodies=[label],
                  translate=[0,f'{sign}*(Pivot+Arm*cos({angle}))',f'{sign}*Arm*sin({angle})'],
                  axis=[1,0,0], angle=angle)
    p.finish(bodies, STEEL)
    return p


def hook(d):
    p = Part(**d, Radius='(Opening+Wire)/2')
    p.add('parameters.add', name='ReturnAngle', unit='deg', expression='35 deg')
    p.add('parameters.add', name='Bend', unit='deg', expression='180 deg + min(60 deg,max(0 deg,ReturnAngle))')
    p.add('solid.cylinder', name='Spine', height='Length', axis='Y', base=[0,'-Length/2',0],
          diameter='Wire', body_name='Hook')
    for name, y, x in [('Upper','Length/2','Radius'), ('Lower','-Length/2','-Radius')]:
        p.add('sketch.create', name=name+' section', plane='XZ', offset=y)
        p.add('sketch.circle.center', center=[0,0], diameter='Wire')
        p.add('sketch.solve')
        p.add('sketch.finish')
        p.add('solid.revolve', name=name+' bend', axis=dict(origin=[x,y,0], dir=[0,0,1]),
              angle='Bend' if name == 'Upper' else '-Bend', operation='join')
    p.finish('Hook', CHROME)
    return p


def sleeve(d):
    p = Part(**d, Width='2*Diameter+3*Wall')
    p.add('solid.box', name='Swage stock', length='Width', width='Diameter+2*Wall', height='Length',
          body_name='Ferrule', corner=['-Width/2','-Diameter/2-Wall',0])
    for side, sign in [('Left','-'), ('Right','')]:
        p.add('solid.cylinder', name=side+' passage', operation='cut', diameter='Diameter',
              height='Length+2 mm', base=[sign+'(Diameter+Wall)/2',0,-1])
    p.finish('Ferrule', CHROME, material='Aluminum')
    return p


def strap(d):
    p = Part(**d, Height='3*Thickness')
    p.add('solid.box', name='Band', body_name='Strap', length='Length', width='Width',
          height='Thickness', corner=['-Length/2','-Width/2',0])
    p.add('solid.box', name='Lock head', operation='join', length='HeadLength', width='Width+3*Thickness',
          height='Height', corner=['-Length/2-HeadLength','-Width/2-1.5*Thickness',0])
    p.add('solid.box', name='Passage', operation='cut', length='Thickness*1.35', width='Width+0.4 mm',
          height='Height+2 mm', corner=['-Length/2-HeadLength/2-Thickness*0.675','-Width/2-0.2 mm',-1])
    p.add('material.assign', bodies=['Strap'], material='Nylon')
    p.add('appearance.assign', bodies=['Strap'], color='#37404c',
          pbr=dict(metallic=.04, roughness=.6, dielectric_ior=1.5))
    return p


def verify_bends(path, make):
    # SolidCraft chooses a revolve direction from the sketch normal. A return
    # turned into the stem still makes a valid closed solid, but loses volume.
    d = {p['name']: float(p['expr'].split()[0]) for p in read(path)['params']
         if p['name'] in ('Wire','Opening','Length','Pitch','InsideWidth','Diameter','Play')}
    test = Part()
    poses = {hook:[35,0,60], links:[(0,0),(-60,60),(35,0),(60,-60)], cord:[None]}[make]
    for index, pose in enumerate(poses):
        if index:
            changes = {'ReturnAngle':f'{pose} deg'} if make == hook else {
                'FirstSwing':f'{pose[0]} deg', 'LastSwing':f'{pose[1]} deg'}
            test.add('parameters.change', changes=changes)
        if make != hook:
            test.add('inspect.interference')
        test.add('inspect.measure')
    reports = run(test.steps, '--in', path)
    assert not any(r.get('errors') for r in reports), path
    for pose, report in zip(poses, (r for r in reports if 'body_count' in r), strict=True):
        for body in report['bodies']:
            assert body['closed'], path
            bounds = body['bbox']
            if make == cord:
                volume = pi*(d['Diameter']*.23)**2*d['Length']
                assert abs(bounds['min'][2]) < .001 and abs(bounds['max'][2]-d['Length']) < .001, path
            elif make == hook:
                length = d['Length'] + radians(180+pose)*(d['Opening']+d['Wire'])
                volume = pi*(d['Wire']/2)**2*length
                assert body['face_types'].get('plane') == 2, path
                assert max(map(abs,body['center_of_mass'])) < .001, path
            else:
                wire = d['Wire']
                length = 2*(d['Pitch']-d['InsideWidth']) + pi*(d['InsideWidth']+wire)
                volume = pi*(wire/2)**2*length
                if body['name'] != 'Center':
                    first = body['name'] == 'First'
                    sign, a = (-1, radians(pose[0])) if first else (1, radians(pose[1]))
                    pivot = (d['Pitch']+wire)/2
                    arm = d['Pitch']-d['Play']-pivot
                    _, y, z = body['center_of_mass']
                    assert abs(y-sign*(pivot+arm*cos(a))) < .001 and abs(z-sign*arm*sin(a)) < .001, path
            assert abs(body['volume_mm3']/volume-1) < .002, path


def generate(slugs):
    def build(group, slug, name, make, rows, **fields):
        if slugs and slug not in slugs:
            return
        export_family(group, slug, name, make, rows, **fields)
        if make in (hook, links, cord):
            for path in (ROOT.parent / group / slug).rglob('*.sc'):
                verify_bends(path, make)

    group = 'mechanisms/cable-fittings'
    build(group, 'eye-turnbuckle', 'Eye-to-eye turnbuckle', turnbuckle,
          [dict(Shank=s, Opening=s*2, BodyLength=s*12, Travel=s*4, Adjustment=s*2) for s in (5,3,4,6,8)],
          options={'Rod diameter':'Shank', 'Eye opening':'Opening', 'Body length':'BodyLength'},
          specs={'Material':'Steel', 'Adjustment range':'Travel'},
          seat={'Eye spacing':lambda d:mm(d['BodyLength']+d['Adjustment']+d['Opening']+5*d['Shank'])},
          description='Two opposing eye rods in an open adjustment barrel.',
          application='Set the distance between pinned ends of a tension link or brace.',
          principle='Set Adjustment from zero to Travel. The barrel rotates while both rods move equally in opposite directions. One turn changes eye spacing by twice ThreadPitch. Thread flanks are omitted. No load rating is implied.',
          notes={'Adjustment':'Increase in total eye spacing from the shortest setting.',
                 'ThreadPitch':'Rod travel per barrel revolution at each end.'},
          keywords=['tensioner', 'rigging screw', 'талреп', 'стяжка', 'натягувач троса'], bodies=3, source='Assembly')
    build(group, 'wire-lanyard', 'Double-eye cable lanyard', cable,
          [dict(Diameter=d, Length=l, Eye=e, SleeveLength=d*5) for d,l,e in
           [(2,90,10),(1,60,6),(1.5,80,8),(2.5,120,12),(3,180,16)]],
          options={'Diameter':'Diameter','Length':'Length','Eye opening':'Eye'},
          specs={'Material':'Stainless steel', 'Sleeve length':'SleeveLength'},
          seat={'Eye spacing':lambda d:mm(d['Length']+d['Eye']+d['Diameter'])},
          description='Straight tether with two closed loops and swaged ends.',
          application='Keep a removable pin or cover attached to a machine frame.',
          principle='Length runs between the ferrule ends. Eye sets both clear loop diameters. The cable is a smooth envelope without strand detail or a load rating.',
          keywords=['tether', 'wire rope', 'lanyards', 'тросик', 'страхувальний трос', 'повідець'])
    build(group, 'wire-rope', 'Wire rope stock', cable,
          [dict(Diameter=d, Length=l) for d,l in [(3,100),(1,50),(1.5,60),(2,80),(4,150),(6,200)]],
          options={'Diameter':'Diameter','Length':'Length'}, specs={'Material':'Stainless steel'},
          description='Straight cable envelope for mechanical routing and length checks.',
          application='Check guide openings and cable clearances between moving parts.',
          principle='Diameter includes all strands. The cylinder represents the outer surface only.',
          keywords=['steel cable', 'wire rope', 'канат', 'сталевий трос'])
    build(group, 'twisted-cord', 'Three-strand cord', cord,
          [dict(Diameter=d, Length=24*d, Pitch=8*d) for d in (4,2,3,5,6)],
          options={'Diameter':'Diameter','Length':'Length','Pitch':'Pitch'},
          specs={'Material':'Polyester'}, bodies=3,
          notes={'Pitch':'Axial length per full turn. Keep at least eight cord diameters per turn.',
                 'Length':'Axial distance between the two flat end faces, independent of the lay pitch.',
                 'Diameter':'Outside diameter of the three strands together.'},
          description='Three helical strands for a straight run of synthetic rope.',
          application='Lay out a pull cord or a guide pulley in a small mechanism.',
          principle='Length measures the axial span. Pitch controls the length of one complete turn. The three strands are spaced 120° apart. The envelope excludes fiber texture and stretch.',
          keywords=['fibrous rope', 'twisted rope', 'шнур', 'мотузка', 'синтетичний канат'])
    build(group, 'duplex-ferrule', 'Double-bore cable ferrule', sleeve,
          [dict(Diameter=d+.2, Wall=max(.6,d*.45), Length=d*5) for d in (2,1,1.5,2.5,3,4)],
          options={'Passage':'Diameter','Length':'Length'}, specs={'Material':'Aluminum','Web':'Wall'},
          description='Twin cable passages in an uncompressed aluminum sleeve.',
          application='Arrange two parallel cable ends where a loop returns to a straight run.',
          principle='Diameter controls each passage. Wall sets the web and outer lands before crimping.',
          keywords=['wire rope fittings', 'swage sleeve', 'гільза', 'обтискна втулка'])
    build(group, 's-hook', 'S-hook', hook,
          [dict(Wire=d, Opening=4*d, Length=5*d) for d in (3,1.5,2,4,5)],
          options={'Wire diameter':'Wire', 'Opening':'Opening', 'Straight length':'Length'},
          specs={'Material':'Steel'}, description='Open wire hook with opposed bends and short returns.',
          application='Connect a light return spring to an attachment point.',
          principle='Opening sets the inside diameter of both bends. Length controls the straight spine between the tangents. ReturnAngle extends each half-circle by 0 to 60 degrees.',
          notes={'ReturnAngle':'Extra bend beyond a half-circle at both tips.',
                 'Opening':'Inside bend diameter, independent of the angle of the tips.'},
          keywords=['rope hooks', 'spring hook', 'гачок', 'гак', 'гачки'])
    build(group, 'link-chain', 'Three-link chain', links,
          [dict(Wire=d, InsideWidth=2*d, Pitch=5*d, Play=.2*d) for d in (3,1.5,2,4,5)],
          options={'Pitch':'Pitch','Wire diameter':'Wire','Inside width':'InsideWidth'},
          specs={'Material':'Steel', 'Link clearance':'Play'}, bodies=3, source='Assembly',
          description='Three interlocking oval links with alternating planes.',
          application='Check the passage of a link through a guide or an attachment eye.',
          principle='FirstSwing and LastSwing move the two end links independently from −60° to 60° around the wire of the middle link. Pitch sets the inside length. Play reduces the center spacing to clear adjacent wires. This model has no lifting rating.',
          notes={'FirstSwing':'First link angle around the center link, from −60° to 60°.',
                 'LastSwing':'Last link angle around the center link, from −60° to 60°.'},
          keywords=['welded chain', 'chain link', 'ланка', 'ланцюг', 'овальний ланцюг'])
    build('enclosures/cable-routing', 'cable-tie', 'Cable tie', strap,
          [dict(Length=l, Width=w, Thickness=t, HeadLength=h) for l,w,t,h in
           [(100,2.5,1,5),(80,2.5,1,5),(140,3.6,1.2,6),(200,4.8,1.4,8),(300,7.6,1.8,10)]],
          options={'Length':'Length','Width':'Width','Thickness':'Thickness'},
          specs={'Material':'Nylon','Head length':'HeadLength'},
          description='Flat cable strap with a rectangular passage in its head.',
          application='Check slot width and head clearance in a panel drawing.',
          principle='Length excludes the locking head. The envelope shows a straight strap without teeth or a locking pawl.',
          keywords=['zip tie','wire ties','кабельна стяжка','хомут','стяжки'])


if __name__ == '__main__':
    generate(sys.argv[1:])
