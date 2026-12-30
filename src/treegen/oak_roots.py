"""Contrafuertes y raíces de superficie como prolongación de la malla del tronco."""
import math
from .seeds import derive_seed
from .oak_growth_contract import validate_seed

VERSIONS = {'3.15.0':'3.12.0', '3.16.0':'3.13.0', '3.17.0':'3.14.0'}
# Sectores dominantes y alcance adicional medido en radios de la base.
PROFILES = {'3.15.0': ((0,3,5), 1.03), '3.16.0': ((0,1,3,5,6), 1.58),
            '3.17.0': ((0,1,3,4,5,7), 2.02)}


def apply(result, meshes, version, seed):
    validate_seed(seed)
    ledger = result['ledger']
    branch, mesh = next((b,m) for b,m in zip(result['wood'],meshes) if b['id']=='trunk')
    n = branch['sides']
    if n != 8 or branch['points'][0][2] != 0:
        raise ValueError('Base de roble incompatible con raíces')
    radius = branch['radii'][0]
    # Empalme por debajo de las primeras ramas, sin tocar los anclajes.
    level = min(range(1,min(4,len(branch['points']))),
                key=lambda i: abs(branch['points'][i][2]-radius))
    height = branch['points'][level][2]
    anchors = [b['points'][0][2]-b['radii'][0] for b in result['wood'] if b['parent_id']=='trunk']
    anchors += [g['anchor_m'][2] for g in result['groups'] if g['parent_branch_id']=='trunk']
    if min(anchors,default=math.inf) <= height:
        raise ValueError('Las raíces alcanzarían un anclaje')
    room = min(6999-ledger['tree_projected_triangles'],
               ledger.get('family_wood_upper_bound',6999)-ledger['tree_wood_triangles'])
    # Transición, bandas laterales y abanico inferior, descontando la base sustituida.
    subdivisions = next((s for s in (5,3) if 8*n*s+2-2*n*level <= room),0)
    ledger.update(root_triangles=0, root_count=0)
    if not subdivisions:
        return
    sectors, reach = PROFILES[version]
    def noise(label):
        return derive_seed(seed,'surface-roots-v1:'+label)/2147483647
    rotation = int(n*noise('rotation'))
    active = {(i+rotation)%n for i in sectors}
    width = n*subdivisions
    cut = level*n
    vertices = mesh['vertices'][cut:]
    uv = mesh['uv'][cut:]
    colors = mesh['colors'][cut:]
    faces = [[i-cut for i in f] for f in mesh['polygons'][cut:-1]]
    smooth = mesh['smooth'][cut:-1]
    start = len(vertices)
    axis = branch['points'][level]
    # La cresta pierde altura y se estrecha mientras la punta se curva en planta.
    for z, run, relief in ((.62,.035,.50),(.26,.25,.48),(.056,.79,.24),(0.,1.,0.)):
        for i in range(n):
            j = (i+1)%n
            length = reach*(.42+.78*noise(f'length:{i}')) if i in active else .08
            bend = .13+.12*noise(f'bend:{i}')
            if noise(f'side:{i}') < .5:
                bend = -bend
            center = .40+.20*noise(f'crest:{i}') + bend*(math.sin(run*3.5)-.32*run)
            bias = .12*(noise(f'tip:{i}')-.5)
            for k in range(subdivisions):
                f = k/subdivisions
                x = (f-.5)*2
                # Estrechar la punta sin cambiar el orden angular de los vértices.
                taper = x*(1-.53*run*(1-x*x))
                q = center + taper*(center if x<0 else 1-center)
                # Los flancos alcanzan el suelo a media raíz. Se mantiene una
                # sección redondeada hasta el último tramo de la cresta.
                ridge = max(0.,1-abs(x-bias*run*(1-x*x))**1.9)
                weight = ridge**3*min(1.,length/reach)
                if z:
                    ridge = ridge**(1+run*.82)
                else:
                    ridge = ridge**1.18
                angle = math.pi + math.tau*(i+q)/n
                r = radius*(1-.29*z + length*run*ridge + .045*noise(f'valley:{i}')*run)
                h = height*(z+relief*weight*.42)
                vertices.append([axis[0]*z+r*math.cos(angle),axis[1]*z+r*math.sin(angle),h])
                u = (uv[i][0]+q/n)%1.
                v = uv[i][1]*(1-q)+uv[j][1]*q
                distance = math.hypot(height-h,r-branch['radii'][level])
                uv.append([u,v-distance/max(1.55,math.tau*radius)])
                shade = .77+.23*z+.12*weight
                colors.append([shade*((1-q)*a+q*b) for a,b in zip(colors[i][:3],colors[j][:3])]+[1.])
    # Cada sector enlaza el borde superior original con un arco subdividido.
    for i in range(n):
        j = (i+1)%n
        mid = subdivisions//2
        for k in range(subdivisions):
            a = i*subdivisions+k
            faces.append([start+a,start+(a+1)%width,i if k<mid else j])
        faces.append([start+i*subdivisions+mid,j,i])
    for ring in range(3):
        upper = start+ring*width
        for k in range(width):
            a,b = upper+k,upper+(k+1)%width
            faces.append([a+width,b+width,b,a])
    smooth.extend([True]*(len(faces)-len(smooth)))
    center_id = len(vertices)
    vertices.append([0.,0.,0.])
    uv.append([.5,.5])
    colors.append([.6,.55,.5,1.])
    base = start+3*width
    for k in range(width):
        faces.append([center_id,base+(k+1)%width,base+k])
        smooth.append(False)
    added = 8*width+2-2*cut
    mesh.update(vertices=vertices,uv=uv,colors=colors,polygons=faces,smooth=smooth,
                roots=dict(start=start,base=base,width=width,level=level,sectors=sorted(active)))
    ledger.update(root_triangles=added,root_count=len(active))
    ledger['tree_wood_triangles'] += added
    ledger['tree_projected_triangles'] += added
