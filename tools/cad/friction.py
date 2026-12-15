"""Rolling-contact pairs with the rotation constraint stored in the native model."""
from pathlib import Path
import sys

from component import build
from motion import Part, ROOT, STEEL, run
from special_bearings import polymer


def rotation(p, output):
    p.add('parameters.add', name='DriveAngle', expression='15 deg', unit='deg')
    p.add('parameters.add', name='OutputAngle', expression=output, unit='deg')


def rotor(p, name, diameter, width, z, tire=False):
    radius = f'({diameter})/2'
    blank = f'{diameter}-2*Rim' if tire else diameter
    p.cylinder(name+' blank', blank, width, z, body_name=name)
    p.cylinder(name+' shaft', 'Journal', '2*Reach', '-Reach', 'join', targets=[name])
    p.add('solid.box',name=name+' drive flat',corner=['Journal*0.38','-Journal/2','Reach-Journal'],
          length='Journal',width='Journal',height='Journal+1 mm',operation='cut',targets=[name])
    p.add('solid.cylinder', name=name+' timing mark', diameter='Journal*0.35', height=2,
          base=[radius+'*0.68',0,f'({z})+({width})-0.8 mm'],operation='cut',targets=[name])
    p.finish(name,STEEL if tire else '#b78d52')
    if tire:
        p.cylinder('Tread',diameter,width,z,body_name='Tire')
        p.cylinder('Tread seat',blank,f'({width})+2 mm',f'({z})-1 mm','cut',targets=['Tire'])
        polymer(p,['Tire'],'Polyurethane','#405360',1.2)


def pair(d):
    p=Part(**d,CenterDistance='(Driver+Driven)/2',Rim='Driver/12',Reach='Width/2+Journal*2')
    rotation(p,'-DriveAngle*Driver/Driven')
    rotor(p,'Input','Driver','Width','-Width/2',True)
    p.add('solid.move',name='Driver spin',bodies=['Input','Tire'],axis=[0,0,1],angle='DriveAngle')
    rotor(p,'Output','Driven','Width','-Width/2')
    p.add('solid.move',name='Follower spin',bodies=['Output'],axis=[0,0,1],
          angle='OutputAngle',translate=['CenterDistance',0,0])
    p.add('solid.box',name='Bearing bridge',length='CenterDistance+4*Journal',
          width='3*Journal',height='Journal',corner=['-2*Journal','-1.5*Journal','-Width/2-Journal-0.3 mm'],
          body_name='Bridge')
    for label,x in [('Input',0),('Output','CenterDistance')]:
        p.add('solid.cylinder',name=label+' bearing bore',diameter='Journal+0.1 mm',
              base=[x,0,'-Reach-1 mm'],height='Reach+1 mm',operation='cut',targets=['Bridge'])
    for label,x in [('Left','-1.4*Journal'),('Right','CenterDistance+1.4*Journal')]:
        p.add('solid.cylinder',name=label+' fixing',diameter='Journal*0.55',
              base=[x,0,'-Reach-1 mm'],height='Reach+1 mm',operation='cut',targets=['Bridge'])
    p.finish('Bridge','#93aaba',material='Aluminum')
    return p


def variator(d):
    # Input disc is flat at Z=0. The follower journal is carried horizontally,
    # contacting the disc at radius Track. The underside of the wheel rolls +Y.
    p=Part(**d,Rim='Roller/12',Track='max(Width, min(ContactRadius, Disc/2-Width/2))',
           Reach='Width/2+2*Journal',Base='-Width/2')
    rotation(p,'DriveAngle*2*Track/Roller')
    p.cylinder('Driving disc','Disc','Width/2','Base',body_name='Disc')
    p.cylinder('Disc spindle','Journal','Journal*3','Base-3*Journal','join',targets=['Disc'])
    p.add('solid.cylinder',name='Rim index',diameter='Journal*0.35',height='Width',
          base=['Disc/2-Journal*0.35',0,'-Width*0.65'],operation='cut',targets=['Disc'])
    p.finish('Disc','#b18b5f')
    p.add('solid.move',name='Disc spin',bodies=['Disc'],axis=[0,0,1],angle='DriveAngle')
    rotor(p,'Follower','Roller','Width','-Width/2',True)
    p.add('solid.move',name='Wheel spin',bodies=['Follower','Tire'],axis=[0,0,1],angle='OutputAngle')
    p.add('solid.move',name='Contact position',bodies=['Follower','Tire'],axis=[0,1,0],
          angle=90,translate=['Track',0,'Roller/2'])
    # Sliding fork with two support cheeks and a bridge, leaving a gap over the tread.
    p.add('solid.box',name='Fork bridge',body_name='Fork',length='Width+2*Journal+1 mm',
          width='1.7*Journal',height='Journal/2',corner=['Track-Width/2-Journal-0.5 mm','-0.85*Journal','Roller+1 mm'])
    for label,x in [('Inner','Track-Width/2-Journal-0.5 mm'),('Outer','Track+Width/2+0.5 mm')]:
        p.add('solid.box',name=label+' support',length='Journal',width='1.7*Journal',
              height='Roller/2+Journal+1 mm',corner=[x,'-0.85*Journal','Roller/2-Journal'],
              operation='join',targets=['Fork'])
    p.add('solid.cylinder',name='Cross bore',axis='X',base=['Track-Reach',0,'Roller/2'],
          height='Reach*2',diameter='Journal+0.1 mm',operation='cut',targets=['Fork'])
    p.finish('Fork','#86aabe',material='Aluminum')
    return p


def check(slug):
    for f in (ROOT/'friction-drives'/slug).rglob('*.sc'):
        p=Part()
        for angle in (0,63,270):
            p.add('parameters.change',changes={'DriveAngle':f'{angle} deg'})
            p.add('inspect.interference')
            p.add('inspect.measure')
        out=run(p.steps,'--in',f)
        assert all(not change['errors'] for change in out[::3]), f
        assert all(len(report['bodies'])==4 for report in out[2::3]), f
        assert out[2]['bodies'][0]['center_of_mass'] != out[5]['bodies'][0]['center_of_mass'], f


def generate(only):
    for slug,title,make,rows,options,ratio,description,application,principle in [
        ('friction-wheel-pair','Parallel friction wheels',pair,
         [dict(Driver=a,Driven=b,Width=w,Journal=j) for a,b,w,j in [(30,60,12,8),(20,30,8,5),(40,100,16,10)]],
         {'Input diameter':'Driver','Output diameter':'Driven','Face width':'Width'},
         lambda d:d['Driven']/d['Driver'],
         'Two parallel spindles on a common bearing bridge. The input tire rolls against a metal wheel.',
         'Study a quiet transmission or a pair of counter-rotating feed rollers.',
         'Change DriveAngle to rotate both spindles. OutputAngle reverses direction and scales by the diameter ratio. The model assumes pure rolling.'),
        ('disc-variator','Disc and roller variator',variator,
         [dict(Disc=a,Roller=b,ContactRadius=r,Width=w,Journal=j) for a,b,r,w,j in [(80,30,25,10,6),(60,24,12,8,5),(120,40,40,14,8)]],
         {'Disc diameter':'Disc','Roller diameter':'Roller','Contact radius':'ContactRadius'},
         lambda d:d['Roller']/(2*d['ContactRadius']),
         'A sliding fork carries a rubber-tired roller on the face of a rotating disc.',
         'Explore speed adjustment by changing the running radius of a friction wheel.',
         'Change ContactRadius to slide the wheel radially. DriveAngle rotates the disc and roller together under the no-slip assumption. Track stays between Width and the outside radius minus half the wheel width.')
    ]:
        if only and slug not in only:
            continue
        build('motion/friction-drives',slug,title,make,rows,options=options,
              source='Assembly',family='friction-drive',bodies=4,
              specs={'Ratio':lambda d:f'{ratio(d):.3g}:1','Shaft diameter':'Journal'},
              description=description,application=application,principle=principle,
              notes={'DriveAngle':'Turn the input in degrees. OutputAngle follows automatically.'},
              keywords=['friction drive','фрикційна передача','фрикційні передачі','варіатор' if make==variator else 'фрикційні колеса'])
        check(slug)


if __name__ == '__main__':
    generate(sys.argv[1:])
