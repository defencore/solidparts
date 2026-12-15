"""Native dimension-driven mechanisms. XY is the working plane, Z the shaft axis."""
import math
import sys

from component import build
from motion import ROOT, Part, run

GROUP = 'mechanisms/kinematic'
FRAME, BLUE, GOLD, STEEL, DARK, RED = '#7b8896', '#3877a8', '#d49a48', '#ccd3d9', '#505968', '#bb6040'


class Mechanism(Part):
    """One component per manufactured piece. K is a length scaling the fittings."""

    def __init__(self, dims, scale, phase):
        super().__init__(**dims, K=scale, Play='0.08*K')
        self.angle('DriveAngle', f'{phase} deg')

    def angle(self, key, expr):
        self.add('parameters.add', name=key, unit='deg', expression=expr)

    def length(self, key, expr):
        self.add('parameters.add', name=key, expression=expr)

    def scalar(self, key, expr):
        self.add('parameters.add', name=key, unit='', expression=expr)

    def start(self, body, color, grounded=False):
        self.body, self.color = body, color
        self.add('component.create', name=body+' part', parent='root', grounded=grounded)

    def end(self, angle=None, shift=None):
        if angle:
            self.add('solid.move', name=self.body+' rotation', bodies=[self.body],
                     axis=[0, 0, 1], angle=angle)
        if shift:
            self.add('solid.move', name=self.body+' position', bodies=[self.body], translate=shift)
        self.finish(self.body, self.color)
        self.add('component.activate', component='root')

    def operation(self, op):
        return dict(operation=op, targets=[self.body]) if op else dict(body_name=self.body)

    def box(self, name, x, y, z, dx, dy, dz, op=None):
        self.add('solid.box', name=name, corner=[x, y, z], length=dx, width=dy, height=dz,
                 **self.operation(op))

    def cyl(self, name, x, y, z, diameter, height, op=None):
        self.add('solid.cylinder', name=name, base=[x, y, z], diameter=diameter, height=height,
                 **self.operation(op))

    def outline(self, name, points, z, thick):
        self.add('sketch.create', name=name+' outline', plane='XY', offset=z)
        self.add('sketch.line', closed=True, infer=False, points=points)
        self.add('sketch.finish')
        self.add('solid.extrude', name=name, distance=thick, body_name=self.body)
        self.add('browser.visibility', items=[name+' outline'], visible=False)

    def bed(self, low, high, half, shafts, yshift='0 mm'):
        self.start('Base', FRAME, True)
        self.box('Mounting plate', low, f'({yshift})-({half})', '-4*K', f'({high})-({low})',
                 f'2*({half})', '4*K')
        for n, (x, diameter) in enumerate(shafts, 1):
            self.cyl(f'Bearing {n}', x, 0, '-5*K', f'({diameter})+2*Play', '6*K', 'cut')
        for i, x in enumerate([f'({low})+4*K', f'({high})-4*K']):
            for j, sign in enumerate([-1, 1]):
                self.cyl(f'Mount {i*2+j+1}', x, f'({yshift})+{sign}*(({half})-4*K)', '-5*K',
                         '3.4*K', '6*K', 'cut')

    def spindle(self, name, diameter, top, angle, x=0, cap=False):
        self.start(name, STEEL)
        self.cyl(name+' journal', 0, 0, '-12*K', diameter, f'12*K+({top})')
        self.cyl(name+' shoulder', 0, 0, '-6*K', '1.45*'+diameter, '2*K-Play', 'join')
        self.box(name+' flat', '-'+diameter, '0.34*'+diameter, '-13*K', '2*'+diameter, diameter,
                 '6.5*K', 'cut')
        self.end(angle, [x, 0, 0] if x else None)
        if cap:
            self.start(name+' retainer', DARK)
            self.cyl(name+' cap', 0, 0, f'({top})-1.5*K', '1.45*'+diameter, '1.5*K')
            self.cyl(name+' cap seat', 0, 0, f'({top})-2*K', diameter, '3*K', 'cut')
            self.end(angle)


def geneva(d):
    p = Mechanism(d, 'CenterDistance/40', 25)
    p.length('Radius', 'CenterDistance/sqrt(2)')
    p.length('ShaftDiameter', '6*K')
    p.length('CrossLevel', '4*K+2*Play')
    p.scalar('Revolutions', 'floor((DriveAngle+180 deg)/(360 deg))')
    p.angle('Engaged', 'max(-45 deg,min(45 deg,DriveAngle-360 deg*Revolutions))')
    p.angle('WheelAngle', '-90 deg*Revolutions-atan(sin(Engaged)/(sqrt(2)-cos(Engaged)))')
    p.bed('-36*K', '72*K', '35*K', [(0, 'ShaftDiameter'), ('CenterDistance', 'ShaftDiameter')])
    p.end()
    p.spindle('Input shaft', 'ShaftDiameter', 'CrossLevel+Thickness+2*K', 'DriveAngle')
    p.spindle('Output shaft', 'ShaftDiameter', 'CrossLevel+Thickness+2*K', 'WheelAngle', 'CenterDistance')
    # The interrupted land clears the whole sweep of the cross as the pin
    # enters. The four concave arcs carry the locking load during dwell.
    p.start('Driver', BLUE)
    p.cyl('Driver disc', 0, 0, 'Play', '2*Radius+8*K', '4*K')
    p.cyl('Locking land', 0, 0, '4*K+Play', '36*K', 'Thickness', 'join')
    p.box('Unlock sector', '1.4*K', '-20*K', '4*K+Play', '20*K', '40*K', 'Thickness+K', 'cut')
    p.cyl('Driver boss', 0, 0, '4*K+Play', '13*K', 'Thickness', 'join')
    p.cyl('Input seat', 0, 0, '-K', 'ShaftDiameter', 'Thickness+7*K', 'cut')
    p.cyl('Peg seat', 'Radius', 0, '-K', 'PinDiameter', '6*K', 'cut')
    p.end('DriveAngle')
    p.start('Drive pin', STEEL)
    p.cyl('Peg', 'Radius', 0, 'Play', 'PinDiameter', '4*K+Thickness')
    p.end('DriveAngle')
    p.start('Cross', GOLD)
    p.cyl('Wheel blank', 0, 0, 'CrossLevel', '2*Radius', 'Thickness')
    p.cyl('Thrust hub', 0, 0, 'Play', '12*K', '4*K+Play', 'join')
    p.cyl('Hub bore', 0, 0, '-K', 'ShaftDiameter', 'Thickness+7*K', 'cut')
    p.cyl('Lock seat', 'Radius', 'Radius', '3*K', '36*K+2*Play', 'Thickness+2*K', 'cut')
    p.add('solid.pattern.circular', name='Lock seats', axis='Z', features=['Lock seat'], count=4)
    p.box('Pin slot', 'CenterDistance-Radius', '-PinDiameter/2-Play', '3*K',
          'Radius', 'PinDiameter+2*Play', 'Thickness+2*K', 'cut')
    p.cyl('Slot end', 'CenterDistance-Radius', 0, '3*K', 'PinDiameter+2*Play', 'Thickness+2*K', 'cut')
    p.add('solid.pattern.circular', name='Four slots', axis='Z', features=['Pin slot','Slot end'], count=4)
    p.cyl('Index mark', '10*K', '10*K', '3*K','3*K','Thickness+2*K','cut')
    p.end('WheelAngle', ['CenterDistance', 0, 0])
    return p


def slider(d):
    p = Mechanism(d, 'Stroke/24', 55)
    p.length('CrankX', 'Stroke/2*cos(DriveAngle)')
    p.length('CrankY', 'Stroke/2*sin(DriveAngle)')
    p.length('SliderX', 'CrankX+sqrt(RodLength^2-CrankY^2)')
    p.angle('RodAngle', '-asin(CrankY/RodLength)')
    p.length('ShaftDiameter', '6*K')
    p.length('RodLevel', '6.5*K+3*Play')
    p.bed('-21*K', 'RodLength+27*K', '21*K', [(0, 'ShaftDiameter')])
    for sign, name in [(-1,'Lower guide'), (1,'Upper guide')]:
        y = '7*K+Play' if sign == 1 else '-11*K-Play'
        p.box(name+' rail', 'RodLength-19*K', y, 0, '38*K', '4*K', '5*K+2*Play', 'join')
        p.box(name+' lip', 'RodLength-19*K', '5.8*K' if sign == 1 else y,
              '5*K+2*Play', '38*K', '5.2*K+Play', '1.5*K', 'join')
    p.end()
    p.spindle('Crank axle', 'ShaftDiameter', '5*K+Play', 'DriveAngle')
    p.start('Crank', BLUE)
    p.cyl('Crank wheel', 0, 0, 'Play', '34*K', '5*K')
    p.cyl('Crank seat', 0, 0, '-K', 'ShaftDiameter', '7*K', 'cut')
    p.cyl('Throw seat', 'Stroke/2', 0, '-K', 'PinDiameter', '7*K', 'cut')
    p.end('DriveAngle')
    p.start('Slider', BLUE)
    p.box('Sliding block', '-6*K', '-7*K', 'Play', '12*K', '14*K', '5*K')
    p.cyl('Wrist seat', 0, 0, '-K', 'PinDiameter', '7*K', 'cut')
    p.add('solid.cylinder', name='Output ram', axis='X', diameter='4*K', height='35*K',
          base=['6*K',0,'2.5*K+Play'], operation='join', targets=['Slider'])
    p.cyl('Ram eye', '38*K', 0, '-K', '2*K', '7*K', 'cut')
    p.end(shift=['SliderX',0,0])
    p.start('Connecting rod', GOLD)
    p.box('Link web', 0, '-2.8*K', 'RodLevel', 'RodLength', '5.6*K', '3*K')
    for name, x in [('Big',0), ('Little','RodLength')]:
        p.cyl(name+' end', x, 0, '5*K+2*Play', '9*K', '4.5*K+Play', 'join')
        p.cyl(name+' bearing', x, 0, '4*K', 'PinDiameter+2*Play', '6*K', 'cut')
    p.end('RodAngle', ['CrankX','CrankY',0])
    for name,x,y in [('Crankpin','CrankX','CrankY'),('Wrist pin','SliderX',0)]:
        p.start(name, STEEL)
        p.cyl(name+' journal', x, y, 'Play', 'PinDiameter', 'RodLevel+3*K')
        p.cyl(name+' head', x, y, 'RodLevel+3*K+Play', 'PinDiameter+2.5*K', '1.4*K', 'join')
        p.end()
    return p


def cam(d):
    p = Mechanism(d, 'CamDiameter/40', 30)
    p.length('ShoeY', 'CamDiameter/2+Lift/2*sin(DriveAngle)')
    p.length('SpringPitch', '(56*K-ShoeY-4*K-1.1*K)/7')
    p.bed('-30*K', '30*K', '49*K', [(0, 'ShaftDiameter')], '19*K')
    p.box('Follower guide', '-10*K', '56*K', 0, '20*K','10*K','12*K+2*Play','join')
    p.box('Square slideway', '-2.25*K-Play','55*K','3.75*K','4.5*K+2*Play',
          '12*K','4.5*K+2*Play','cut')
    p.end()
    p.spindle('Camshaft','ShaftDiameter','14*K','DriveAngle')
    p.start('Eccentric', BLUE)
    p.cyl('Cam disc','Lift/2',0,'Play','CamDiameter','12*K')
    p.cyl('Camshaft seat',0,0,'-K','ShaftDiameter','14*K','cut')
    p.cyl('Balance hole','Lift/2+9*K',0,'-K','9*K','14*K','cut')
    p.end('DriveAngle')
    p.start('Follower', GOLD)
    p.box('Flat shoe','-12*K',0,'Play','24*K','4*K','12*K')
    p.box('Square stem','-2.25*K','4*K','3.75*K+Play','4.5*K','56*K','4.5*K','join')
    p.cyl('Link eye',0,'57*K',0,'2.5*K','12*K','cut')
    p.end(shift=[0,'ShoeY',0])
    p.start('Return spring', DARK)
    p.add('solid.coil', name='Seven active turns', body_name=p.body, diameter='9*K',
          section_size='1.1*K', axis='Y', turns=7, pitch='SpringPitch')
    p.end(shift=[0,'ShoeY+4.55*K','6*K+Play'])
    return p


TEETH = 12
ROOT_RATIO = .82


def tooth_outline():
    # One radial face followed by the straight ramp to the next root.
    for i in range(TEETH):
        a = math.tau*i/TEETH
        for r in (ROOT_RATIO, 1):
            yield [f'WheelDiameter*{r*fn(a)/2:.14g}' for fn in (math.cos,math.sin)]


def guide(p, moving):
    # The fixed guide and its pawl are opposite the lever at the zero pose.
    x = '27.5*K' if moving else '-31.5*K'
    center = '-1.48*K' if moving else '1.48*K'
    p.box(p.body+' guide',x,center+'-3*K',0 if not moving else 'Play',
          '4*K', '6*K', 'Thickness+2*Play' if not moving else 'Thickness+Play','join')
    p.box(p.body+' passage',x+'-K',center+'-0.575*K-Play','Thickness/2-0.575*K',
          '6*K','1.15*K+2*Play','1.15*K+2*Play','cut')


def pawl(p, moving):
    side = 'Drive' if moving else 'Hold'
    angle = 'LeverAngle' if moving else '180 deg'
    advance = 'Return' if moving else 'Advance'
    drop = '330 deg)/30 deg' if moving else '120 deg)/45 deg'
    p.angle(side+'Phase', f'30 deg*(1-{advance})')
    # In tooth coordinates the ramp is x + slope*y = radius. Solve for
    # its intercept on the pawl axis, then drop along the radial face.
    a = math.tau/TEETH
    slope = (1/ROOT_RATIO-math.cos(a))/math.sin(a)
    tip = side+'Radius'
    p.length(tip, f'WheelDiameter/2/(cos({side}Phase)+{slope:.15g}*sin({side}Phase))'
                  f'-3.6*K*max(0,min(1,(Cycle-{drop}))+Play')
    p.start(side+' pawl', RED)
    p.outline(side+' nose', [[tip,'-0.06*K'],[tip+'+2.4*K','-2.9*K'],
                             [tip+'+3.5*K','-2.9*K'],[tip+'+3.5*K','-0.06*K']],
              'Thickness/2-2*K+Play','4*K')
    p.box(side+' stem',tip+'+3.5*K','-2.055*K','Thickness/2-0.575*K+Play',
          '13*K','1.15*K','1.15*K','join')
    p.end(angle)
    p.start(side+' spring', DARK)
    p.add('solid.coil', name=side+' preload', body_name=p.body, diameter='2.5*K',
          section_size='0.34*K', axis='X', turns=5, pitch=f'(23.66*K-{tip})/5')
    p.add('solid.move', name=side+' spring seat', bodies=[p.body],
          translate=[tip+'+3.67*K','-1.48*K','Thickness/2+Play'])
    p.end(angle)


def ratchet(d):
    p = Mechanism(d, 'WheelDiameter/40', 75)
    p.scalar('Revolutions','floor(DriveAngle/(360 deg))')
    p.angle('Cycle','DriveAngle-360 deg*Revolutions')
    p.scalar('Advance','min(1,Cycle/(120 deg))')
    p.scalar('Return','max(0,min(1,(Cycle-165 deg)/(165 deg)))')
    p.angle('WheelAngle','30 deg*(Revolutions+Advance)')
    p.angle('LeverAngle','30 deg*(Advance-Return)')
    p.bed('-38*K', '47*K', '28*K', [(0,'ShaftDiameter')])
    guide(p, False)
    p.end()
    p.spindle('Ratchet shaft','ShaftDiameter','Thickness+4.5*K+3*Play','WheelAngle',cap=True)
    p.start('Ratchet wheel', GOLD)
    p.outline('Twelve teeth', list(tooth_outline()), 'Play','Thickness')
    p.cyl('Axle seat',0,0,'-K','ShaftDiameter','Thickness+2*K','cut')
    p.cyl('Spoke opening','10*K',0,'-K','7*K','Thickness+2*K','cut')
    p.add('solid.pattern.circular', name='Spoke windows', features=['Spoke opening'], axis='Z', count=4)
    p.cyl('Index mark','9*K','9*K','-K','3*K','Thickness+2*K','cut')
    p.end('WheelAngle')
    p.start('Lever', BLUE)
    z='Thickness+2*Play'
    p.box('Arm',0,'-5*K',z,'41*K','8*K','3*K')
    p.cyl('Arm bearing',0,0,z,'13*K','3*K','join')
    p.cyl('Free pivot',0,0,'Thickness','ShaftDiameter+2*Play','4*K','cut')
    p.cyl('Handle boss','41*K','-K',z,'9*K','3*K','join')
    p.cyl('Hand grip','41*K','-K',z+'+3*K','6*K','14*K','join')
    guide(p, True)
    p.end('LeverAngle')
    pawl(p, True)
    pawl(p, False)
    return p


def rows(fields, *sizes):
    return [dict(zip(fields.split(), row, strict=True)) for row in sizes]


CATALOG = {
    'geneva-drive': dict(
        name='Geneva drive', make=geneva, bodies=6, standard='4 slots',
        rows=rows('CenterDistance PinDiameter Thickness', (40,4,6), (24,2.5,4), (60,6,9)),
        options={'Center distance':'CenterDistance','Pin diameter':'PinDiameter','Wheel thickness':'Thickness'},
        specs={'Index step':'90°','Dwell':'270°','Slots':'4','Input':'DriveAngle'},
        seat={'Shaft diameter':lambda r:f"{.15*r['CenterDistance']:g} mm"},
        description='A four-slot Maltese cross with a drive peg, locking disc and two shafts in a mounting plate.',
        application='Index a dial or small turntable one station per input revolution.',
        principle='Set DriveAngle to −45°, 0° and 45° to follow a clockwise quarter turn. The wheel then stays locked through 315°. The small hole marks the indexed position.',
        notes={'DriveAngle':'Change from −45 to 45 deg to advance. Continue to 315 deg for dwell.',
               'CenterDistance':'Spacing between shaft centers. Scales the pin orbit and locking surfaces.',
               'PinDiameter':'Pin and matching slot. Use 8 to 11 percent of CenterDistance.',
               'Thickness':'Axial thickness of the cross. Also adjusts peg height.'},
        keywords=['Maltese cross','intermittent motion','indexing wheel','мальтійський хрест','мальтійський механізм','переривчастий рух']),
    'ratchet-drive': dict(
        name='Ratchet and pawl', make=ratchet, bodies=9, standard='12 teeth',
        rows=rows('WheelDiameter Thickness ShaftDiameter', (40,5,6), (30,4,5), (60,8,10)),
        options={'Wheel diameter':'WheelDiameter','Thickness':'Thickness','Shaft diameter':'ShaftDiameter'},
        specs={'Tooth count':'12','Index step':'30°','Pawls':'2','Input':'DriveAngle'},
        seat={'Shaft diameter':'ShaftDiameter'},
        description='A ratchet wheel with an oscillating hand lever, a drive pawl and a fixed holding pawl. Each pawl slides against its own compression spring.',
        application='Study a one-way feed, incremental adjustment or intermittent hand drive.',
        principle='DriveAngle sets the cycle phase. From 0° to 120° the lever advances one tooth. The holding pawl seats by 165° and prevents reverse motion as the lever returns through 330°. The drive pawl then seats by 360°.',
        notes={'DriveAngle':'Cycle phase. Try 0, 90, 150, 230, 345 and 360 deg, then continue into the next stroke.',
               'WheelDiameter':'Diameter at the tooth tips. Both guides and the lever follow this size.',
               'Thickness':'Wheel thickness. Keep above 11 percent of WheelDiameter.',
               'ShaftDiameter':'Output shaft and lever pivot. Use 12 to 18 percent of WheelDiameter.'},
        keywords=['ratchet drive','ratchet mechanism','lever','pawl','храповик','храповий механізм','собачка','тріскачка','важіль']),
    'cam-follower': dict(
        name='Cam and spring follower', make=cam, bodies=5, standard='Eccentric disc',
        rows=rows('CamDiameter Lift ShaftDiameter', (40,10,6), (24,4,4), (60,18,10)),
        options={'Cam diameter':'CamDiameter','Lift':'Lift','Shaft diameter':'ShaftDiameter'},
        specs={'Follower':'Flat shoe','Return':'Compression spring','Input':'DriveAngle'},
        seat={'Shaft diameter':'ShaftDiameter','Eccentricity':lambda r:f"{r['Lift']/2:g} mm"},
        description='An eccentric cam drives a flat shoe on a square stem. The return spring changes pitch between the shoe and the fixed guide.',
        application='Check periodic lift and guide travel in a pusher or reciprocating fixture.',
        principle='Set DriveAngle to 90° for maximum lift or 270° for the return position. At 0° and 180° the shoe is halfway through its stroke.',
        notes={'DriveAngle':'Rotation of the input shaft. Try 0, 90, 180 and 270 deg.',
               'CamDiameter':'Outside diameter of the circular cam. Scales the guide and spring.',
               'Lift':'Total follower travel. Use 10 to 30 percent of CamDiameter.',
               'ShaftDiameter':'Drive journal and cam bore. Use 12 to 18 percent of CamDiameter.'},
        keywords=['cam follower','eccentric drive','spring return','кулачковий механізм','кулачок','штовхач','ексцентрик','зворотна пружина']),
    'slider-crank': dict(
        name='Slider-crank mechanism', make=slider, bodies=7, standard='In-line',
        rows=rows('Stroke RodLength PinDiameter', (24,54,4), (16,32,3), (40,96,6)),
        options={'Stroke':'Stroke','Rod length':'RodLength','Pin diameter':'PinDiameter'},
        specs={'Crank radius':lambda r:f"{r['Stroke']/2:g} mm",'Input':'DriveAngle'},
        seat={'Crankshaft diameter':lambda r:f"{r['Stroke']/4:g} mm"},
        description='A rotating crank, two headed pivot pins and a connecting rod drive a ram along a pair of retaining rails.',
        application='Lay out the straight travel and rod swing of a small reciprocating machine.',
        principle='Change DriveAngle from 0° to 180° to retract the ram. Continue to 360° for the return. RodLength sets the pin spacing and changes the intermediate ram position.',
        notes={'DriveAngle':'Crank rotation. Dead centers are 0 and 180 deg.',
               'Stroke':'Total slider travel. Twice the crank radius.',
               'RodLength':'Distance between pin centers. Keep at least twice Stroke.',
               'PinDiameter':'Both pivot pins. Use 12 to 20 percent of Stroke.'},
        keywords=['crank slider','slider crank','connecting rod','reciprocating mechanism','кривошипно-повзунний механізм','кривошип','повзун','шатун'])
}


def verify(path, method, d, angles, count):
    """Check the saved native model after edits, including dwell and return."""
    p = Part()
    for angle in angles:
        p.add('parameters.change', changes={'DriveAngle':f'{angle} deg'})
        p.add('inspect.interference')
        p.add('inspect.measure')
        if method in (geneva, ratchet):
            p.add('model.faces', body='Cross' if method is geneva else 'Ratchet wheel')
    results = iter(run(p.steps, '--in', path))
    for angle in angles:
        assert not next(results)['errors']
        next(results)  # run() checks every interference result, including incomplete checks
        bodies = {b['name']: b for b in next(results)['bodies']}
        assert len(bodies) == count and all(b['closed'] and b['kernel']['shells'] == 1
                                            for b in bodies.values()), (path, angle)

        def center(name):
            box = bodies[name]['bbox']
            return [(lo+hi)/2 for lo,hi in zip(box['min'][:2], box['max'][:2])]

        phase = math.radians(angle)
        if method is slider:
            x, y = [f(phase)*d['Stroke']/2 for f in (math.cos, math.sin)]
            assert math.dist(center('Crankpin'), [x,y]) < .001
            assert math.dist(center('Wrist pin'), [x+math.sqrt(d['RodLength']**2-y*y),0]) < .001
        elif method is cam:
            shoe = (d['CamDiameter']+d['Lift']*math.sin(phase))/2
            k = d['CamDiameter']/40
            assert abs(bodies['Follower']['bbox']['min'][1]-shoe) < .001
            assert abs(bodies['Eccentric']['bbox']['max'][1]-shoe) < .001
            spring = bodies['Return spring']['bbox']
            assert abs(spring['min'][1]-shoe-4*k) < .001 and abs(spring['max'][1]-56*k) < .001
        else:
            if method is geneva:
                offset = d['CenterDistance']
                k = offset/40
                x, y = [f(phase)*offset/math.sqrt(2) for f in (math.cos, math.sin)]
                assert math.dist(center('Drive pin'), [x,y]) < .001
                turns = (angle+180)//360
                relative = angle-360*turns
                beta = math.atan2(-y,offset-x) if abs(relative)<45 else math.radians(-math.copysign(45,relative))
                output, mark = beta-turns*math.pi/2, 10*k
            else:
                k, offset = d['WheelDiameter']/40, 0
                cycles, progress = divmod(angle,360)
                output, mark = math.radians(30*(cycles+min(1,progress/120))), 9*k
                lever = math.radians(30*min(1,progress/120,max(0,(330-progress)/165)))
                nose = bodies['Drive pawl']['bbox']
                assert nose['max'][0] > 0 and nose['max'][1] >= -.061*k
                grip = bodies['Lever']['bbox']
                assert abs(grip['max'][0]-k*(41*math.cos(lever)+math.sin(lever)+4.5)) < .001
            c, s = math.cos(output), math.sin(output)
            target = [offset+mark*(c-s),mark*(c+s)]
            holes = [f['cylinder']['origin'][:2] for f in next(results)['faces'] if 'cylinder' in f]
            assert any(math.dist(t,target)<.001 for t in holes), (path, angle, target)


def generate(slug):
    spec = CATALOG[slug]
    build(GROUP, slug, **spec, source='Assembly', family='kinematic')
    folder = ROOT.parent/GROUP/slug
    for i, row in enumerate(spec['rows']):
        code = 's'+'-'.join(f'{v:g}' for v in row.values()).replace('.','p')
        path = folder/('variants/'+code+'.sc' if i else 'model.sc')
        phases = [0,45,90,180,270,360]
        if spec['make'] is geneva:
            phases = [-45,-20,0,25,45,49,90,180,315,360,405]
        elif spec['make'] is ratchet:
            phases = [0,60,120,145,165,230,330,345,360,430]
        verify(path, spec['make'], row, phases, spec['bodies'])
        print(f"{slug} {code}: {len(phases)} checked phases", flush=True)


if __name__ == '__main__':
    for name in sys.argv[1:] or CATALOG:
        generate(name)
