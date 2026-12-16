"""Mechanical dependencies of robot cells, distinct from coordinated motion.

A parent carries the child's frame. A driver transmits one coordinate to a
follower, even if their frames are in different branches of the assembly.
Never deduce a mechanical relationship from coincident study keyframes.
"""
import math


def describe_axes(cell, axes):
    by_key={a['key']:a for a in axes}
    links=dict(getattr(cell,'couplings',{}))
    if 'left' in by_key and 'right' in by_key:
        if cell.slug=='dual-filament-printhead':
            links.update(right='left',feed='left')
        else:
            links.setdefault('right','left')
    if cell.slug=='micro-loading-arm':links['jaw2']='jaw1'
    if cell.slug in ('pallet-layer-arm','bench-level-pick'):
        links.update(bar='arm',pivot='arm',top='fore',carry='fore')
    if cell.slug in ('wafer-turnover','dual-wafer-swap'):
        for arm in ['a','b']:
            if arm+'1' in by_key:links.update({arm+'2':arm+'1',arm+'3':arm+'1'})
    if cell.slug=='cycloidal-actuator':links.update(disc='servo',carrier='servo')
    if cell.slug in ('amr-tote-roller','amr-elevating-roller'):
        # The conveying contact assumes equal surface speeds and no slip.
        for key in by_key:
            if (key.startswith('roll') and key!='roll1') or key=='load':links[key]='roll1'
        if 'lift' in by_key:links.update(mid='lift',high='lift')
    for key in by_key:
        if key.startswith('motor_'):
            stage=key.removeprefix('motor_')
            if stage in by_key:links.setdefault(stage,key)
            for prefix in ('twin_','idler_','faridler_'):
                if prefix+stage in by_key:links.setdefault(prefix+stage,key)
    for target,source in links.items():
        assert target!=source and source not in links,(cell.slug,target,source)
        follower,driver=by_key[target],by_key[source]
        index=max(range(len(driver['values'])),key=lambda i:abs(driver['values'][i]))
        ratio=follower['values'][index]/driver['values'][index]
        assert ratio and all(abs(x*ratio-y)<1e-6 for x,y in zip(driver['values'],follower['values'])),(cell.slug,target,source,ratio)
        follower.update(driver=source,ratio=ratio)
    for i,j in enumerate(axes,1):
        role='Follower' if j.get('driver') else 'Input'
        j['component']=f"{role} {i} - {j['name']}"
    assert len({j['name'] for j in axes})==len(axes),cell.slug


def control_parameters(p,axes,add):
    # An expression in joint.values would prevent the native drag solver from
    # moving a joint. In pose mode both limits coincide. Releasing them keeps
    # the pose, so the user can start a manual move at any point in the cycle.
    add(p,'Cycle','-1','', '−1 = drag or Drive Joints. 0 to 100 = hold at a cycle position. Reset with 0 then −1.')
    n=len(axes[0]['values'])-1
    add(p,'FreeMotion','max(0,min(1,-Cycle))','')
    add(p,'Phase',f'max(0,min(100,Cycle))*{n}/100','')
    for i,j in enumerate(axes,1):
        if j.get('driver'):continue
        unit='mm' if j['kind']=='slider' else 'deg'
        steps=[f'({b-a:.15g} {unit})*min(1,max(0,Phase-{k}))'
               for k,(a,b) in enumerate(zip(j['values'],j['values'][1:])) if a!=b]
        add(p,f'Pose{i}','+'.join(steps),unit)


def properties(p,cell,axes):
    by_key={j['key']:j for j in axes}
    covers=getattr(cell,'covers',[])
    assert set(covers)<=cell.parts.keys(),(cell.slug,covers)
    stock=[]
    for row in cell.purchases:
        key=row['item']
        code=cell.stock_items[key][1] if key in cell.stock_items else key+' '+row['variant']
        if hasattr(cell,'machine'):code=cell.order(row) or code
        stock.append(f"{row['quantity']} × {code}")
    equipment=', '.join(stock)
    note='Drag a moving part or choose Assemble > Drive Joints. Cycle = -1 enables manual motion. '
    if cell.flex:
        note+='Use Cycle 0–100 for variable spans. Hide the straight belt runs and cutting wire during manual tests. '
    elif covers:note+='Hide '+', '.join(covers)+' to inspect the drive. '
    project='SolidParts CNC' if hasattr(cell,'machine') else 'SolidParts Robotics'
    description=note+cell.description+' Parts: '+equipment
    if len(description.encode())>4096:
        description=note+cell.description+' See Assembly parts in each moving component for the complete list.'
    p.add('document.metadata.set',values=dict(project=project,description=description))
    for j in axes:
        parent=by_key[j['parent']]['name'] if j['parent']!='base' else 'Fixed base'
        children=[k['name'] for k in axes if k['parent']==j['key']]
        followers=[k['name'] for k in axes if k.get('driver')==j['key']]
        members=', '.join(j['bodies']) or 'Reference frame for '+', '.join(children)
        info={'Mounted on':parent,'Moving bodies':members,'Assembly parts':equipment}
        unit='mm' if j['kind']=='slider' else 'deg'
        if j.get('driver'):
            master=by_key[j['driver']]
            source=master['name']
            info['Driven by']=source
            info['Ratio']=f"{j['ratio']:.8g} {unit} per "+('mm' if master['kind']=='slider' else 'deg')
            action='Follows '+source+' at '+info['Ratio']+'.'
        else:
            action=f"Drive {j['name']} from {min(j['values']):.7g} to {max(j['values']):.7g} {unit}."
        if children:info['Carries']=', '.join(children)
        if followers:info['Drives']=', '.join(followers)
        p.add('component.metadata.set',component=j['component'],description=action+' Moves '+info['Moving bodies']+'.',properties=info)


def connect(p,cell,axes,study):
    keys=[]
    occ={'base':'root'}
    n=len(axes[0]['values'])-1
    subdivisions=max(2,math.ceil(24/n))
    by_key={j['key']:j for j in axes}
    for i,j in enumerate(axes,1):
        occ[j['key']]=j['component']+':1'
        axis=dict(point=j['origin'],z=j['axis'])
        p.add('joint.create',name=j['name'],type=j['kind'],flip=True,values=[0],
              a=dict(occurrence=occ[j['parent']],**axis),b=dict(occurrence=occ[j['key']],**axis))
        if j.get('driver'):continue
        unit='mm' if j['kind']=='slider' else 'deg'
        def bound(value):
            return f'({value:.15g} {unit})*FreeMotion+(1-FreeMotion)*Pose{i}'
        p.add('joint.limits',joint=j['name'],min=bound(min(j['values'])),max=bound(max(j['values'])))
        keys.append(dict(joint=j['name'],points=[[k*subdivisions,val] for k,val in enumerate(j['values'])]))
    for j in axes:
        if not j.get('driver'):continue
        a=by_key[j['driver']]
        if a['kind']=='revolute' and j['kind']=='slider' and 'screw' in a['name'].lower():
            p.add('joint.screw',a=a['name'],b=j['name'],pitch=abs(j['ratio'])*360,reverse=j['ratio']<0)
        else:
            p.add('joint.motion_link',a=a['name'],b=j['name'],ratio=j['ratio'])
    p.add('motion.study',name=study,steps=n*subdivisions,keys=keys)
    properties(p,cell,axes)
