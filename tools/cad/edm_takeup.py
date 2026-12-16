"""Dry top tool. A geared waste reel comes off the fixed stud with one screw."""
from math import acos, atan2, cos, pi, sin, tan

STEEL, CAP, DRIVE, WIRE = '#b1c1cc','#38465a','#287d8b','#c18d4a'


def tooth_blank(c,name,x,z,teeth,clock,color,group):
    """20 degree involutes, module 2, with 0.10 mm tooth thinning per wheel.

    Draw in X,-Z before putting the face on the common Y=-21 datum. The
    centre distance is exactly 52, as the axle offset is 48 by 20.
    """
    radius = teeth   # m*z/2
    pressure = pi/9
    base = radius*cos(pressure)
    flank = [(radius-2.5,0)]
    for t in (0,.12,.32,.56,.78,1):
        r = base+(radius+2-base)*t
        phi = acos(min(1,base/r))
        flank.append((r,tan(phi)-phi))
    half = (pi-.10)/(2*radius)+tan(pressure)-pressure
    outline=[]
    for i in range(teeth):
        axis=clock+i*(2*pi/teeth)
        for sign,side in ((-1,flank),(1,reversed(flank))):
            for r,roll in side:
                angle=axis+sign*(half-roll)
                outline.append((x+r*cos(angle),-z+r*sin(angle)))
    c.profile(name,outline,-21,6,color,group)
    c.rotate(name,-90,'X')


def bolt(c,name,x,y,z,diameter,length,group,back=False):
    """Socket cap placed from the head seating plane, head to -Y or +Y."""
    h,key,depth={3:(5.5,2.5,1.5),4:(7,3,2),5:(8.5,4,2.5)}[diameter]
    c.cyl(name,(0,0,-length),diameter,length,STEEL,group=group)
    c.join_cyl(name,(0,0,0),h,diameter)
    c.hex_socket(name,(0,0,diameter),key,depth)
    c._edit(name,'move',axis=(1,0,0),angle=-90 if back else 90,translate=(x,y,z))
    c.parts[name]['material']='Steel'


def install(c,parent):
    drive,spool='takepinion','takeup'
    values=[0,45,90,135,180,225,270]
    c.joint(spool,'Take-up drive','Y',(24,0,280),values,parent=parent)
    c.joint(drive,'Take-up motor','Y',(-24,0,300),[-q*28/24 for q in values],parent=parent)
    c.couplings[drive]=spool
    plate='Upper tool plate'
    housing,can,shaft='Take-up worm case','Take-up motor can','Take-up D shaft'
    # Rear screws sit below the mating face so the cassette can slide off
    # its carriage. The D6 motor is a supplier item with several hole patterns.
    c.box(housing,(-40,-10.5,269),(32,22.5,46),CAP,parent)
    c.join_cyl(housing,(-24,-11.5,300),13,1,'Y')
    c.join_cyl(housing,(-24,-12.5,300),9,1,'Y')
    c.hole(housing,(-24,-13,300),6.2,8,'Y')
    c.cyl(can,(-24,-.2,238.2),24.4,30.8,STEEL,group=parent)
    c.join_cyl(can,(-24,-.2,235.7),6.4,2.5)
    for x in (-32,-16):
        c.join_box(can,(x-1.5,-.55,234.2),(3,.7,4))
    c.cyl(shaft,(-24,-24.5,300),6,17.5,STEEL,'Y',drive)
    c.cut(shaft,(-22,-25,296),(2,10,8))
    c.hole(shaft,(-24,-25,300),3,10,'Y')
    for index,(x,z) in enumerate([(-33,311.5),(-15,311.5),(-33,278.5),(-15,278.5)]):
        c.hole(housing,(x,5,z),3,8,'Y')
        c.hole(plate,(x,11,z),3.4,12,'Y')
        c.hole(plate,(x,18.8,z),6,4,'Y')
        bolt(c,'Take-up mount screw '+str(index+1),x,18.8,z,3,12,parent,True)
    c.stock('edm-take-motor','Waste reel worm gearmotor','JGY-370 · 24 V · 18 rpm · D6',
            'Confirm the output flat, axial M3 thread, rear tapped pattern, duty and torque with the supplier before drilling. Mount the motor from behind the removable plate.',
            specs={'Supply':'24 V DC','No-load speed':'18 rpm'},
            seat={'Case':'32 × 46 × 22.5 mm','Rear taps':'4 × M3 on 18 × 33 mm, upper row 11.5 above shaft',
                  'Output':'Ø6 with 1 × 9.5 mm flat, M3 axial tap, 14 mm projection from case face'},
            bodies=[housing,can,shaft])
    c.quoted.add('edm-take-motor')
    c.screws('m3-12',4,'Attach the take-up gearmotor from the rear. Recess all four heads below the mounting plane.')

    gear,reel='Take-up 24T pinion','Take-up geared spool'
    clock=atan2(20,48)
    tooth_blank(c,gear,-24,300,24,clock,'#cf7640',drive)
    c.join_cyl(gear,(-24,-24.8,300),14,3.8,'Y')
    c.hole(gear,(-24,-25,300),6.04,11,'Y')
    c.join_box(gear,(-22,-24.8,297),(2,9.8,6))
    bolt(c,'Take-up shaft screw',-24,-24.8,300,3,8,drive)
    c.screws('m3-8',1,'Retain the motor pinion against its D flat with a locking patch on the axial screw.')
    c.stock('edm-take-pinion','D-bore waste drive pinion','POM-C · Ø55 × 10 blank',
            'Broach the D seat and hob the tooth form. Verify engagement by hand through one complete mesh cycle.',
            specs={'Teeth':'24','Module':'2 mm','Pressure angle':'20°','Face':'6 mm'},
            seat={'Bore':'Ø6.04 with flat 2 mm from centre','Centres':'52 mm','Pitch thinning':'0.10 mm'},bodies=[gear])
    c.machined.add('edm-take-pinion')

    # Bearing inner rings clamp between shoulder, spacer and end washer.
    # The spindle flange is integral and uses four independent recessed bolts.
    boss='Take-up shoulder stud'
    c.cyl(boss,(24,5,280),36,7,STEEL,'Y',parent)
    c.join_cyl(boss,(24,4.5,280),12,.5,'Y')
    c.join_cyl(boss,(24,-21,280),10,25.5,'Y')
    c.hole(boss,(24,-22,280),5,12,'Y')
    for index,(x,z) in enumerate([(13,271),(35,271),(13,289),(35,289)]):
        c.hole(boss,(x,4,z),3.4,9,'Y')
        c.hole(boss,(x,4,z),6,4.2,'Y')
        c.hole(plate,(x,11,z),3,7,'Y')
        bolt(c,'Take-up stud bolt '+str(index+1),x,8.2,z,3,8,parent)
    c.screws('m3-8',4,'Fix the shoulder stud to the upper plate before fitting the reel.')
    c.stock('edm-take-stud','Flanged reel journal','Stainless steel · Ø36 × 33',
            'Turn the journal and rear shoulder in one setup. Tap M5 × 11 axially and recess the four M3 mounting screws.',
            seat={'Journal':'Ø10 × 25.5 mm','Mount':'4 × Ø3.4 on 22 × 18 mm, Ø6 × 3.2 counterbores'},bodies=[boss])
    c.machined.add('edm-take-stud')
    for label,y in [('front',-21),('rear',-.5)]:
        c.ring('Take-up '+label+' inner race',(24,y,280),12.6,10,5,STEEL,'Y',parent)
        c.ring('Take-up '+label+' sealed race',(24,y,280),19,12.6,5,CAP,'Y',spool)
    c.stock('edm-take-bearing','Sealed waste spool bearing','SKF 61800-2RS1 · 10 × 19 × 5',
            'Seat the two sealed bearings from opposite ends of the reel. Apply the clamping force to the inner rings.',2,
            seat={'Journal':'Ø10','Outer seat':'Ø19 × 5 mm'},bodies=['Take-up front inner race','Take-up front sealed race'])
    for key,desc,y,length,bore in [('spacer','Inner race sleeve',-16,15.5,10.2),('washer','Bearing clamp washer',-22.5,1.5,5.3)]:
        part='Take-up '+key
        c.ring(part,(24,y,280),12,bore,length,STEEL,'Y',parent)
        c.stock('edm-take-'+key,desc,'Stainless steel · Ø12 bar','Face both ends square. Check bearing end float with the retainer installed.',
                seat={'Bore':f'Ø{bore:g} mm','Length':f'{length:g} mm'},bodies=[part])
        c.machined.add('edm-take-'+key)
    bolt(c,'Take-up release screw',24,-22.5,280,5,10,parent)
    c.screws('m5-10',1,'The front M5 screw and washer retain only the inner race stack. Remove them and slide the reel and bearings off together.')

    tooth_blank(c,reel,24,280,28,clock+pi+pi/28,DRIVE,spool)
    c.join_cyl(reel,(24,-15,280),31,10.5,'Y')
    # Both flanges pass the pinion tips on removal (52 - 26 - 25.8 = 0.2).
    c.join_cyl(reel,(24,-4.5,280),51.6,1.5,'Y')
    c.join_cyl(reel,(24,-3,280),40,6,'Y')
    c.join_cyl(reel,(24,3,280),51.6,1.5,'Y')
    c.hole(reel,(24,-22,280),13.5,28,'Y')
    c.hole(reel,(24,-22,280),19,6,'Y')
    c.hole(reel,(24,-.5,280),19,6,'Y')
    c.hole(reel,(48.7,-5,280),1.2,3,'Y')
    for i in range(5):
        a=i*2*pi/5
        c.hole(reel,(24+19*cos(a),-22,280+19*sin(a)),6,8,'Y')
    c.ring('Take-up wire pack',(24,-3,280),47.7,40,6,WIRE,'Y',spool)
    c.stock('edm-take-reel','One-screw waste reel with 28T flange','POM-C · Ø64 × 26 blank',
            'Turn both bearing seats, cut a module 2 gear on the front face and deburr the Ø1.2 leader eye. Start the wire at the eye before winding the first layer.',
            specs={'Teeth':'28','Module':'2 mm','Pressure angle':'20°','Face':'6 mm','Core':'Ø40 × 6 mm'},
            seat={'Pitch thinning':'0.10 mm','Bearing seats':'Ø19 × 5 mm at both ends','Flange diameter':'51.6 mm'},bodies=[reel])
    c.machined.add('edm-take-reel')
    c.covers.extend([gear,reel,'Take-up wire pack'])
    c.specs['Take-up ratio']='24:28 external gearing, 15.43 rpm nominal at 18 rpm motor speed'
    c.seat['Waste reel']='Ø0.30 wire at 24 mm centre radius in this pose. Trim drive speed against measured line travel as the reel fills. Remove the front M5 screw for reel changes.'
