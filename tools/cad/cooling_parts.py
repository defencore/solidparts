"""Parametric enclosure fans and mounting hardware with matching hole patterns."""
import math
import sys

from enclosure_parts import box, drill, round_bar, lengths
from operator_parts import make, pattern, rotary, AL
from hardware import mm
from motion import Part, ROOT, run
from special_bearings import polymer

GROUP = 'enclosures/fan-mounts'
# Side, pitch, mounting hole diameter and cutout. Use the same registers as the guards.
SIZES = [(80,71.5,4.5,74),(40,32,3.4,36),(120,105,4.5,112),(60,50,4.5,55),
         (92,82.5,4.5,85),(50,40,4.3,45),(30,24,3.2,26)]
SEAT = {'Hole pitch':'Pitch','Hole diameter':'Hole','Clear opening':'Opening'}


def mounting(p, body, pitch='Pitch', hole='Hole', prefix='Frame'):
    drill(p,body,[pitch+'/2',pitch+'/2',-1],hole,'Height+2 mm',prefix+' hole')
    pattern(p,prefix+' pattern',prefix+' hole',4)


def housing(p, radial):
    box(p,'Shroud',['-Side/2','-Side/2',0],'Side','Side','Height')
    if radial:
        # Enclosed scroll chamber with an open inlet and tangential side outlet.
        drill(p,'Shroud',[0,0,'Height*.85'],'Inlet','Height*.2','Axial intake')
        drill(p,'Shroud',[0,0,'Height*.1'],'Opening','Height*.8','Wheel chamber')
        box(p,'Shroud',[0,'-Opening/2','Height*.1'],'Side*.7','Outlet','Height*.8','Side discharge','cut')
        for i,k in enumerate(['','-']):
            drill(p,'Shroud',[k+'Pitch/2','Pitch/2',-1],'Hole','Height+2 mm',f'Fixing {i+1}')
    else:
        drill(p,'Shroud',[0,0,-1],'Opening','Height+2 mm','Air passage')
        mounting(p,'Shroud')
        box(p,'Shroud',[0,'-Rib/2',0],'(Opening+Side)/4','Rib','Height*.1','Motor stay')
        pattern(p,'Motor stays','Motor stay',4)
        p.cylinder('Motor base','Opening*.38','Height*.13',0,'join')
    p.cylinder('Center axle','Opening*.1','Height*.76',0,'join')
    polymer(p,['Shroud'],'Frame plastic','#414c59',1.17)


def fan(d):
    p = rotary(d)
    radial = 'Outlet' in d
    housing(p,radial)
    p.add('component.create',name='Wheel',grounded=False)
    p.cylinder('Impeller hub','Opening*.44','Height*.68','Height*.16',body_name='Impeller')
    if radial:
        p.cylinder('Impeller base','Opening*.94','Height*.1','Height*.16','join')
        box(p,'Impeller',['Opening*.217','-Blade/2','Height*.24'],
            'Opening*.245','Blade','Height*.58','Vane')
        pattern(p,'Straight vanes','Vane',16)
    else:
        # Each blade is a sloping, closed cross-section in a plane normal to its span.
        lengths(p, HalfChord='Opening*.105')
        p.add('sketch.create',name='Blade section',plane='YZ',offset='Opening*.18')
        p.add('sketch.line',closed=True,infer=False,points=[
            ['-HalfChord','Height*.27'],['-HalfChord','Height*.27+Blade'],
            ['HalfChord','Height*.79'],['HalfChord','Height*.79-Blade']])
        p.add('sketch.finish')
        p.add('solid.extrude',name='Pitched blade',operation='join',targets=['Impeller'],distance='Opening*.29')
        pattern(p,'Fan blades','Pitched blade',7)
    drill(p,'Impeller',[0,0,'Height*.15'],'Opening*.1+.2 mm','Height*.63','Axle seat')
    polymer(p,['Impeller'],'Rotor plastic','#8998ac',1.15)
    p.add('component.activate',component='root')
    axis = dict(point=[0,0,0],z=[0,0,1],x=[1,0,0])
    p.add('joint.create',name='Fan shaft',type='revolute',flip=True,values=['ShaftAngle'],
          a=dict(occurrence='root',**axis),b=dict(occurrence='Wheel:1',**axis))
    p.add('motion.study',name='One impeller turn',steps=72,
          keys=[dict(joint='Fan shaft',points=[[0,0],[72,360]])])
    return p


def verify_rotor(path):
    test = Part()
    test.add('motion.trace', occurrence='Wheel:1', point=[1, 0, 0], study='One impeller turn', samples=5)
    test.add('joint.list')
    trace, joints = run(test.steps, '--in', path)
    assert not any(joints[key] for key in ('errors', 'conflicts', 'floating')), path
    assert trace['stopped_at'] is None and len(trace['points']) == 5, path
    for index, point in enumerate(trace['points']):
        angle = index * math.pi / 2
        assert math.dist(point, [math.cos(angle), math.sin(angle), 0]) < .001, path


def fitting(d):
    p = Part(**d)
    if 'SmallSide' in d:
        lengths(p, Opening='SmallSide-2*Border')
    box(p,'Plate',['-Side/2','-Side/2',0],'Side','Side','Height')
    drill(p,'Plate',[0,0,-1],'Opening','Height+2 mm','Cutout')
    mounting(p,'Plate')
    if 'SmallPitch' in d:
        mounting(p,'Plate','SmallPitch','SmallHole','Inner')
    elif 'Foot' in d:
        box(p,'Plate',['-Side/2','-Side/2','-Foot'],'Side','Height','Foot','Bracket foot')
        for i,s in enumerate(['','-']):
            drill(p,'Plate',[s+'Pitch/2','-Side/2-1 mm','-Foot/2'],'Hole','Height+2 mm',f'Foot hole {i+1}','Y')
    elif 'Outlet' in d:
        p.add('solid.cone',name='Tapered shroud',base=[0,0,'Height'],diameter='Opening+2*Wall',
              top_diameter='Outlet+2*Wall',height='Rise',operation='join',targets=['Plate'])
        p.cylinder('Outlet neck','Outlet+2*Wall','Neck','Rise+Height','join')
        p.add('solid.cone',name='Duct bore',base=[0,0,'Height'],diameter='Opening',
              top_diameter='Outlet',height='Rise',operation='cut',targets=['Plate'])
        drill(p,'Plate',[0,0,'Height+Rise-.5 mm'],'Outlet','Neck+1 mm','Outlet bore')
    p.finish('Plate',AL,material='Aluminum')
    return p


def generate():
    rows = [dict(Side=s,Pitch=p,Hole=b,Opening=o,Height=h,Blade=round(h*.074,2),
                 Rib=round(o*.05,2),ShaftAngle=0)
            for s,p,b,o in SIZES for h in {30:[10],40:[10,20],50:[10,15],60:[15,25],
                                          80:[25,15],92:[25],120:[25,38]}[s]]
    data = dict(source='Assembly',bodies=2,units={'ShaftAngle':'deg'},
                notes={'ShaftAngle':'Turn the impeller in degrees. The case stays fixed.'})
    principle = ('Play One impeller turn or edit ShaftAngle to rotate the impeller on its axle. '
                 'Motor windings, bearings and wiring are omitted. This model is for mounting clearance.')
    make(GROUP,'axial-fan','Square axial fan',fan,rows,**data,
         description='Square housing with four motor supports, a shaft and a seven-blade rotor.',
         application='Lay out a ventilation opening and check the four fixing holes against a fan grille.',
         principle=principle,keywords=['cooler','axial cooling fan','кулер','осьовий вентилятор','вентилятор охолодження'],
         options={'Fan size':'Side','Depth':'Height'},seat=SEAT,specs={'Blades':'7','Material':'Polymer'})
    rows = [dict(Side=s,Pitch=p,Hole=b,Opening=o,Height=h,Inlet=i,Outlet=w,Blade=t,ShaftAngle=0)
            for s,p,b,o,h,i,w,t in [(50,42,3.4,45,15,30,16,1),(40,32,3.4,36,10,24,12,.8),
                                     (60,50,4.5,55,20,36,19,1.2),(75,64,4.5,68,25,45,23,1.5)]]
    make(GROUP,'radial-blower','Centrifugal blower',fan,rows,**data,
         description='Sixteen-vane radial impeller with a circular inlet and a rectangular side outlet.',
         application='Reserve space for a compact side-discharge blower and its outlet duct.',
         principle=principle,keywords=['blower fan','radial fan','відцентровий вентилятор','равлик','турбіна'],
         options={'Width':'Side','Depth':'Height'},seat={'Hole pitch':'Pitch','Hole diameter':'Hole',
         'Inlet diameter':'Inlet','Outlet width':'Outlet'},specs={'Blades':'16','Material':'Polymer'})
    make(GROUP,'fan-angle-mount','Right-angle fan bracket',fitting,
         [dict(Side=s,Pitch=p,Hole=b,Opening=o,Height=t,Foot=f)
          for (s,p,b,o),t,f in zip(SIZES[:5],[2,1.5,2.5,2,2],[18,12,24,16,20])],
         description='Face plate with a perpendicular foot drilled for a pair of mounting screws.',
         application='Mount a fan upright along the edge of a base plate.',
         principle='Height is the plate thickness. Foot measures the return below the rear face. The bend is square.',
         keywords=['fan bracket','кронштейн вентилятора','кутовий тримач'],
         options={'Fan size':'Side','Thickness':'Height'},seat={**SEAT,'Foot depth':'Foot'},specs={'Material':'Aluminum'})
    make(GROUP,'fan-adapter-plate','Fan pattern adapter plate',fitting,
         [dict(Side=s,Pitch=p,Hole=b,Border=(small-o)/2,Height=3,SmallSide=small,SmallPitch=p2,SmallHole=b2)
          for (s,p,b,_),(small,p2,b2,o) in [(SIZES[i],SIZES[j]) for i,j in [(0,3),(2,0),(3,1),(4,0),(2,4)]]],
         description='Flat conversion plate with two concentric square bolt patterns and one air passage.',
         application='Fit a smaller fan to an existing enclosure opening.',
         principle='Side measures the outside edge. Pitch and SmallPitch set the two bolt patterns. '
                   'The clear opening follows the smaller fan size row.',
         keywords=['fan converter','перехідна пластина','адаптер вентилятора'],
         options={'Fan size':'Side','Small fan':'SmallSide'},seat={**SEAT,'Inner pitch':'SmallPitch','Inner holes':'SmallHole',
             'Clear opening':lambda d:mm(d['SmallSide']-2*d['Border'])},
         specs={'Thickness':'Height','Material':'Aluminum'})
    make(GROUP,'fan-duct-reducer','Tapered fan duct reducer',fitting,
         [dict(Side=s,Pitch=p,Hole=b,Opening=o,Height=t,Wall=wall,Outlet=out,Rise=r,Neck=n)
          for (s,p,b,o),t,wall,out,r,n in zip(SIZES[:5],[3,2,4,2,3],[2,1.5,2,1.5,2],
                                               [50,25,80,40,60],[32,20,48,28,36],[15,10,22,12,17])],
         description='Open cone between a square mounting flange and a smaller cylindrical outlet.',
         application='Transition from a fan cutout to a smaller round extraction duct.',
         principle='Outlet measures the inside diameter. Adjust Rise for the taper and Neck for the straight connection.',
         keywords=['fan funnel','duct transition','перехідник вентилятора','повітропровід'],
         options={'Fan size':'Side','Outlet':'Outlet'},seat=SEAT,specs={'Cone length':'Rise','Neck length':'Neck','Wall':'Wall','Material':'Aluminum'})


if __name__ == '__main__':
    generate()
    for slug in ('axial-fan', 'radial-blower'):
        if not sys.argv[1:] or slug in sys.argv[1:]:
            for path in (ROOT.parent / GROUP / slug).rglob('*.sc'):
                verify_rotor(path)
