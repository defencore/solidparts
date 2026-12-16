"""Immersion bed for the two moving wire heads. Z=165 is the fixed work datum."""
from itertools import product
from math import hypot

from machine_water import (STEEL, BLUE, DARK, DI, WASTE, BRASS, make, conduit,
                           reservoir, circulation, treatment, headers, header_parts)


def cabinet(c):
    # Both levels can be anchored through the exposed edge flange. The filter
    # brackets use shorter screws under the thinner top deck.
    base,floor='Base plate','Service base'
    c.box(base,(-330,-248,-22),(740,468,12),DARK)
    c.box(floor,(-330,-248,-490),(740,468,18),DARK)
    for x,y in product((-308,388),(-226,198)):
        post=f'Bath post {x} {y}'
        c.box(post,(x-16,y-16,-472),(32,32,450),STEEL)
        for z in (-473,-40):
            c.hole(post,(x,y,z),8,19)
        c.hole(base,(x,y,-23),9,14)
        c.hole(floor,(x,y,-491),9,20)
    for x,y in product((-270,333),(-226,198)):
        c.hole(floor,(x,y,-491),11,20)
    c.hole(base,(-78,-213,-23),28,14)
    c.hole(base,(0,-213,-23),16,14)
    make(c,'bath-bed','Immersion bath support plate','740 × 468 × 12 mm tooling plate',
         'Surface the tank pad. Bore for the two vertical risers and tap M6 from underneath for the filter bridges.',
         [base],Grid='696 × 424 mm on four Ø9 bores')
    make(c,'bath-floor','Water service plinth','740 × 468 × 18 mm tooling plate',
         'Anchor the full base on a rigid, diagonally braced service cabinet. Clear both pump foot seals below the reservoir.',
         [floor],Mount='Four Ø11 on 603 × 424 mm centers')
    make(c,'bath-post','Undercounter support column','32 mm square stainless bar × 450 mm',
         'Machine all four supports together. Tap M8 at both ends.',[post],4,Tap='M8 × 18 mm')
    c.screws('m8-25',4,'Secure the bath bed plate to the four columns.')
    c.screws('m8-30',4,'Fix the columns through the plinth.')
    c.covers.append(base)


def basin(c):
    tub='Immersion tank'
    c.box(tub,(-285,-185,-10),(570,370,250),BLUE)
    c.cut(tub,(-275,-175,0),(550,350,241))
    # Integral pickup box, full-width spillway lip and through-wall ports.
    c.join_box(tub,(-125,-241,157),(94,58,74))
    c.cut(tub,(-120,-236,162),(84,51,70))
    c.cut(tub,(-113,-186,197),(70,12,24))
    c.hole(tub,(-78,-213,156),24,7)
    for z in (142,182):
        c.hole(tub,(0,-186,z),10,12,'Y')
    for sign in (-1,1):
        c.join_box(tub,(-276 if sign<0 else 240,-85,140),(36,170,13))
        for y in (-65,65):
            c.hole(tub,(sign*257,y,139),6,15)
    c.covers.append(tub)
    make(c,'bath-tank','Immersion tank and skimming box','Welded 316L · 570 × 370 × 250 mm plus outlet trough',
         'Weld the work supports before machining their seating faces together. Passivate the welds and leak-test before mounting the motion system. Fit retaining stops at the bed.',
         [tub],Cavity='550 × 350 × 240 mm',Datum='Clear floor Z0. Support pads Z153',
         Return='70 mm spillway at Z197. Seal drain and both rinse inlets.',
         Level='197 mm static at the lip. Measure rise at maximum return flow.')
    drain=conduit(c,'Waste downpipe',[(-78,-213,162),(-78,-213,-142),(-78,-80,-142),(-78,-80,-257)],24,20,WASTE)
    make(c,'bath-drain','Immersion overflow downpipe','PP Ø24 × 2 mm and two elbows',
         'Seal the skimming box and leave the receiver vented. Support the elbows and fit a break union for cleaning.',
         [drain],Bore='Ø20 mm, free discharge into the dirty compartment')
    distributor=conduit(c,'Jet distributor',[(224,-38,-75),(224,-213,-75),(0,-213,-75),(0,-213,142),(0,-213,182),(0,-175,182)],
                        10,6,DI,[((0,-213,142),(0,-175,142))])
    make(c,'bath-distributor','Twin wash supply header','PP Ø10 × 2 mm tubing with supply tee',
         'Pass both outlets through sealed wall glands to the spray bars. Confirm balanced flow with the workpiece in place.',
         [distributor],Bore='Ø6 mm',Feeds='Z142 and Z182 at X0, front wall')
    for z,tag,target in [(142,'Lower',156),(182,'Upper',186)]:
        bar=tag+' jet bar'
        c.cyl(bar,(-119,-157,z),16,238,DI,'X')
        c.join_cyl(bar,(0,-175,z),10,14,'Y')
        c.hole(bar,(0,-176,z),6,19,'Y')
        c.hole(bar,(-115,-157,z),10,230,'X')
        # At Y−61 the lower axes pass Z150.56, clearing the underside of
        # the fixture at Z153. The upper bank clears a 16 mm blank.
        slope=(target-z)/157
        norm=hypot(1,slope)
        for x in range(-100,101,25):
            c.hole(bar,(x,-157,z),1.5,11,(0,1/norm,slope/norm))
        make(c,'bath-'+tag.lower()+'-bar',tag+' crossflow spray bar','PP Ø16 × 238 mm with two sealed end plugs',
             'Drill nine Ø1.5 jets on 25 mm centers and close the ends after deburring. Restrain the inlet in its wall gland.',
             [bar],Rise=f'{target-z} mm over 157 mm',Aim=f'Z{target} at Y0',Header='Ø10 through gallery with 4 mm plugs')


def clamp_screw(c,name,x,y,z):
    c.cyl(name,(x,y,z-25),6,25,DARK)
    c.join_cyl(name,(x,y,z),10,6)
    c.hex_socket(name,(x,y,z+6),5,3)
    c.parts[name]['material']='Steel'


def workholding(c):
    plate='Window fixture'
    c.box(plate,(-274,-85,153),(548,170,12),STEEL)
    c.cut(plate,(-112,-61,152),(224,122,14))
    for x,y in product((-257,257),(-65,65)):
        c.hole(plate,(x,y,152),6.6,14)
        clamp_screw(c,f'Fixture fixing {x} {y}',x,y,165)
    for x,y in product(range(-100,101,50),(-73,73)):
        c.hole(plate,(x,y,152),5,14)
    make(c,'bath-fixture','Fixed submerged work bridge','316L plate · 548 × 170 × 12 mm',
         'Face the underside and bolt to the tank ledges. Indicate the top from both wire guides and provide a dedicated work connection.',
         [plate],Window='224 × 122 mm',Stops='Ten M5 taps on two rows 146 mm apart. Three pairs of M6 jaw taps.',
         Mount='4 × Ø6.6 holes on 514 × 130 mm centers')
    # Bolt-down jaws with a separate jacking screw. Slots allow ±9 mm travel.
    for tag,x0,length,x in [('Fixed',-144,24,-132),('Sliding',120,40,140),('Thrust',174,20,184)]:
        jaw=tag+' vise jaw'
        c.box(jaw,(x0,-42,165),(length,84,16),STEEL)
        for y in (-28,28):
            c.hole(plate,(x,y,152),6,14)
            if tag=='Sliding':
                c.cut(jaw,(x-9,y-3.3,164),(18,6.6,18))
                for dx in [-9,9]:
                    c.hole(jaw,(x+dx,y,164),6.6,18)
            else:
                c.hole(jaw,(x,y,164),6.6,18)
            clamp_screw(c,f'{tag} vise screw {y}',x,y,181)
        if tag=='Thrust':
            c.hole(jaw,(173,0,173),6,22,'X')
        make(c,'bath-'+tag.lower()+'-jaw',tag+' vise jaw',f'316L bar · {length} × 84 × 16 mm',
             {'Fixed':'Set the inner face as the X datum before locking the bolts.',
              'Sliding':'Snug the jaw against the blank with the horizontal screw, then lock both slot bolts.',
              'Thrust':'Tap the transverse M6 hole through the centreline for the jacking screw.'}[tag],
             [jaw],Bolt='2 × M6 on 56 mm centers',Adjustment='18 mm slots' if tag=='Sliding' else 'Fixed')
    c.cyl('Vise jacking screw',(0,0,0),6,40,DARK)
    c.join_cyl('Vise jacking screw',(0,0,40),10,6)
    c.hex_socket('Vise jacking screw',(0,0,46),5,3)
    c.rotate('Vise jacking screw',90,'Y')
    c._edit('Vise jacking screw','move',translate=[160,0,173])
    c.parts['Vise jacking screw']['material']='Steel'
    c.screws('m6-25',10,'Attach the bridge and lock all three jaw blocks. Use stainless hardware in the bath.')
    c.screws('m6-40',1,'Advance the sliding jaw through the threaded thrust block. Use a stainless screw.')


def install(c):
    cabinet(c)
    basin(c)
    workholding(c)
    reservoir(c)
    circulation(c)
    treatment(c,bolt='m6-35')
    header_parts(c,*headers(c))
    c.tags.extend(['immersion','dielectric','filter','flushing','занурення','промивання','деіонізація','фільтр'])
    c.specs.update({'Working plane':'Z165 mm, fixed vise on a 224 × 122 mm through window',
                    'Bath':'550 × 350 mm clear, spillway at Z197. About 38 L before displacement',
                    'Flushing':'Two banks of nine Ø1.5 jets feed above and below the work',
                    'Return':'Open overflow → Ø20 gravity line → settling weir → screened pump',
                    'Water circuit':'1 µm nominal full-flow filter, metered mixed-bed side loop with conductivity probe'})
    c.seat.update({'Vise':'240 mm nominal span. Check clamp overlap and wire approach before starting the cycle.',
                   'Level':'The operating water line rises above the spillway lip with flow. Qualify pump flow, head, overflow and freeboard together.',
                   'Process checks':'Provide a guarded cell, isolated process supply, gap control and independent trips for high level, dry run and loss of wire tension.'})
    c.steps.extend(['Level and anchor the cabinet. Seat the immersion tank, then indicate the fixed work plane and align both jaw faces.',
                    'Connect the screened pump through the sediment filter. Feed the wash bars from the tee and return the metered resin branch to the clean chamber.',
                    'With process power isolated, verify drainage, water rise at maximum flow, pressure drop, conductivity and level switch operation. Check submerged parts for leaks.',
                    'Recheck head travel above and below the work with clamps installed. Confirm wire straightness and wash balance at both travel limits.'])
