"""C4: tres soportes centrales ligeros, patrón OF11 sobre el bare centenario."""
import copy
import math
from .oak_growth import sample
from .oak_growth_joins import fit_root_rings
from .oak_growth_mesh import tube
from .seeds import derive_seed

VERSION='oak-centenarian-crown-0.1.0'
ADDED_TRIANGLES=237


def extend(structure,excluded_arms):
    if structure.get('version')!='oak-growth-0.5.0' or structure['preset']['stage']!='centenario':
        raise ValueError('C4 requiere bare centenario O5')
    result=copy.deepcopy(structure);h=structure['preset']['height_m']
    index={b['id']:b for b in result['branches']};trunk=index['trunk']
    wood=[sample(b['points'],t)[0] for b in structure['branches'] if b['order'] in (1,2) for t in (.4,.65,.9)]
    phase=derive_seed(structure['seed'],VERSION+':phase')/2147483647*2*math.pi
    yaw=max((min(math.dist((h*.13*math.cos(a),h*.13*math.sin(a),h*.78),q) for q in wood),-i,a)
            for i in range(16) for a in [phase+i*math.pi/8])[2]
    forward=(math.cos(yaw),math.sin(yaw));side=(-forward[1],forward[0]);added=[];records=[]
    def branch(identity,parent,t,end,sides,points,radius,tip_radius,order,offset):
        start,_=sample(parent['points'],t)
        curve=[[start[k]*(1-u)+end[k]*u+(side[k]*offset*math.sin(math.pi*u) if k<2 else 0)
                for k in range(3)] for u in [j/(points-1) for j in range(points)]]
        return {'id':identity,'parent_id':parent['id'],'order':order,'parent_t':t,'points':curve,
                'radii':[radius*(1-u)+tip_radius*u for u in [j/(points-1) for j in range(points)]],
                'sides':sides,'vigor':parent['vigor']*.9,'phase':yaw,'role':'centenarian_crown_support',
                'join_radius_scale':1.,'space_availability':1.}
    used=set()
    for axis in range(3):
        if axis==0:
            parent=trunk;t=.88;end=[h*.12*forward[0],h*.12*forward[1],h*.79]
        else:
            options=[]
            for b in structure['branches']:
                if b['order']!=1 or b['id'] in excluded_arms or b['id'] in used:continue
                for t0 in (.34,.48,.62):
                    start,_=sample(b['points'],t0)
                    if not h*.25<=start[2]<=h*.62:continue
                    # Rejuvenecimiento interior alto desde un brazo activo existente.
                    end0=[start[0]*.42+side[0]*h*.075*(-1 if axis==1 else 1),
                          start[1]*.42+side[1]*h*.075*(-1 if axis==1 else 1),h*(.78+.035*axis)]
                    separation=min([math.dist(end0,q) for q in wood]+[math.dist(end0,b0['points'][-1]) for b0 in added])
                    options.append((separation,b['id'],t0,end0))
            if not options:raise ValueError('Sin brazo activo para soporte central C4')
            _,bid,t,end=max(options,key=lambda x:x[:3]);parent=index[bid];used.add(bid)
        identity=f'crown:{axis}'
        main=branch(identity,parent,t,end,5,5,h*.009,h*.0028,1 if axis==0 else 2,h*.018*(-1 if axis==1 else 1));added.append(main)
        records.append({'id':identity,'parent_id':parent['id'],'parent_t':t})
        for j,sign in enumerate((-1,1)):
            tip=[end[0]+side[0]*h*.10*sign+forward[0]*h*.025,
                 end[1]+side[1]*h*.10*sign+forward[1]*h*.025,end[2]+h*(.035+.025*j)]
            added.append(branch(identity+f'/{j}',main,.64+.16*j,tip,4,3,h*.0032,h*.0008,main['order']+1,sign*h*.012))
    parents=[]
    for b in result['branches']:
        if b['id'] in {'trunk',*used}:
            parent=copy.deepcopy(b);parent['parent_id']=None;parents.append(parent)
    fit_root_rings([*parents,*added])
    actual=sum(len(f)-2 for b in added for f in tube(b)['polygons'])
    if actual!=ADDED_TRIANGLES:raise ValueError('Cota de soporte central C4 incoherente')
    result['branches'].extend(added);result['version']=VERSION
    result['central_extension']={'version':VERSION,'branch_ids':[b['id'] for b in added],
        'added_wood_triangles':actual,'structural_axes':3,'angular_candidates':16,'records':records}
    return result
