"""S2. Horquillas de carga y cortinas sobre una copa asimétrica."""
import math
import random

from .birch_sample import wood_uv
from .blueprints import canonical_hash
from .branch_structure import dot
from .pine import add, sub, mul, unit, cross, point_on, tube
from .seeds import derive_seed
from .willow import validate_resources
from .willow_cascade import VERSION as CASCADE, cascade
from .willow_v2 import bezier

VERSION = 'willow-dome-0.1.0'
# Número de recorridos, secciones por recorrido y lados por sección.
LAYOUT = {'trunk':(1,8,8), 'root':(5,3,5), 'limb':(4,6,6),
          'fork':(16,5,4), 'strand':(84,4,3)}
CROWN = {'limb':8, 'fork':12}
LIMITS = {'height_m':(9.5,10.5), 'radius_m':(4.7,5.8), 'trunk_radius_m':(.45,.6),
          'lean_m':(.4,1.), 'skirt_min_m':(.6,1.), 'skirt_variation_m':(1.,2.2),
          'skirt_clearance_m':(0.,4.)}


def budget(recipe):
    if (recipe.get('version') != VERSION or recipe.get('source') != 'sauce_colgante@1.1.0'
            or recipe.get('foliage') != CASCADE or set(recipe) != {'version','source','foliage','structure','limits'}):
        raise ValueError('Receta de sauce incompatible')
    p = recipe['structure']
    if (not isinstance(p,dict) or p.keys() != LIMITS.keys() or
            any(type(p[k]) not in (int,float) or not lo <= p[k] <= hi for k,(lo,hi) in LIMITS.items())):
        raise ValueError('Parámetros de sauce fuera de rango')
    wood = sum(n*(2*r*s-4) for n,r,s in LAYOUT.values())
    crown = sum(LAYOUT[k][0]*n for k,n in CROWN.items())
    strands = LAYOUT['strand'][0]
    total = wood + crown*6 + strands*(5*6+2*2)
    if recipe['limits'] != dict(triangles=6999,materials=2) or total > 6999:
        raise ValueError('Presupuesto del sauce excedido')
    return dict(wood=wood, crown=crown, hanging=strands*5, triangles=total)


def polar(angle, radius, z=0.):
    return [radius*math.cos(angle),radius*math.sin(angle),z]


def mesh(branch):
    """Transportar la sección anterior sin girar la veta al franquear la vertical."""
    points, radii, n = branch['points_m'], branch['radii_m'], branch['sides']
    body = tube(points,radii,n)
    u = None
    for i,(p,r) in enumerate(zip(points,radii,strict=True)):
        axis = unit(sub(points[min(i+1,len(points)-1)],points[max(0,i-1)]))
        if i == 0 and branch['role'] == 'trunk':
            axis = [0,0,1]
        if u is None:
            u = unit(cross(axis,[0,1,0] if abs(axis[2])>.8 else [0,0,1]))
        else:
            u = unit(sub(u,mul(axis,dot(u,axis))))
        v = cross(axis,u)
        for j in range(n):
            angle = math.tau*j/n
            offset = add(mul(u,math.cos(angle)),mul(v,math.sin(angle)))
            body['vertices'][i*n+j] = add(p,mul(offset,r))
    body['sides'] = n
    return body


def structure(p,seed):
    rng = random.Random(derive_seed(seed,VERSION))
    phase = rng.random()*math.tau
    opening = 1.32 + random.Random(derive_seed(seed,'skirt')).uniform(-.27,.27)
    h, spread, radius = p['height_m'], p['radius_m'], p['trunk_radius_m']
    lean = p['lean_m']
    branches = []

    def grow(role,key,parent,points,radii):
        _, count, sides = LAYOUT[role]
        if len(points) != count or len(radii) != count:
            raise ValueError('Número de secciones incorrecto')
        b = dict(id=key,parent_id=parent['id'] if parent else None,role=role,
                 points_m=points,radii_m=radii,sides=sides)
        branches.append(b)
        return b

    # Base ensanchada y eje de carga desplazado hacia la horquilla dominante.
    trunk = grow('trunk','trunk',None,
        [polar(phase+a,lean*r,h*z) for r,a,z in [
            (0,0,0),(.03,0,.024),(.18,.31,.071),(.55,.34,.15),
            (.69,.17,.211),(.67,-.08,.257),(.75,-.26,.299),(1.,-.22,.355)]],
        [radius*k for k in (1.54,1.22,1.,.89,.81,.77,.71,.6)])
    for j in range(5):
        a = phase+math.tau*j/5+rng.uniform(-.27,.27)
        reach = radius*rng.uniform(2.35,3.65)
        grow('root',f'root{j}',trunk,[point_on(trunk,1/7),polar(a,reach*.55,.17),
              polar(a+rng.uniform(-.25,.25),reach,.026)],[radius*.43,.147,.024])

    for i in range(4):
        az = phase+math.pi*.5*i+rng.uniform(-.23,.23)
        start = point_on(trunk,(1.,.78,.61,.89)[i])
        lift = h*((.765,.636,.695,.56)[i]+rng.uniform(-.033,.033))
        tip = polar(az,spread*rng.uniform(.32,.49),lift)
        elbow = add(start,polar(az+rng.uniform(-.72,.72),rng.uniform(.3,.88),(lift-start[2])*.33))
        line = [start,elbow,add(tip,polar(az-.29,-.87,-.32)),tip]
        thick = radius*(.56,.44,.49,.4)[i]
        limb = grow('limb',f'b{i}',trunk,[bezier(line,j/5) for j in range(6)],
                    [thick*q for q in (1.,.95,.82,.67,.52,.33)])
        for j in range(4):
            inner = j == 3
            # Nacimientos desfasados. Una horquilla interior por brazo cierra la bóveda.
            joint = point_on(limb,(.49,.97,.69,.79)[j])
            a = az+(-.55,.03,.55,-.72)[j]+rng.uniform(-.14,.14)
            distance = spread*(rng.uniform(.28,.5) if inner else rng.uniform(.82,1.1))
            distance *= 1+.092*math.cos(2*(a-phase)+.38)
            z = h*(rng.uniform(.84,.92) if inner else .678+.072*math.cos(a-phase)+rng.uniform(-.066,.071))
            z = max(joint[2]+.16,z)
            end = polar(a,distance,z)
            delta = sub(end,joint)
            sweep = rng.uniform(-.5,.5)
            line = [joint,add(joint,add(mul(delta,.22),polar(a+math.pi/2,sweep,.68))),
                    add(end,polar(a,-.97,.32)),end]
            fork = grow('fork',f'b{i}/f{j}',limb,[bezier(line,t/4) for t in range(5)],
                        [thick*k for k in (.4,.31,.22,.13,.043)])
            for k in range(3 if inner else 6):
                # Abanico de hebras en profundidad, algunas hacia dentro y otras en el borde.
                t = (.31,.65,.96)[k] if inner else (.22,.43,.62,.78,.89,.985)[k]
                origin = point_on(fork,t+rng.uniform(-.012,.012))
                bearing = a+(-1 if k%2 else 1)*rng.uniform(.45,1.53)
                offset = polar(bearing,rng.uniform(.53,1.24))
                edge = add(origin,offset)
                theta = math.atan2(edge[1],edge[0])-phase
                contour = .49+.28*math.sin(3*theta+.8)+.18*math.cos(5*theta)
                bottom = p['skirt_min_m']+p['skirt_variation_m']*contour+rng.uniform(-.32,.55)
                # Dos claros opuestos dejan ver la horquilla a través del árbol.
                # Las hebras cercanas al eje terminan antes que las exteriores.
                gap = math.cos(theta-opening)**8
                bottom += p['skirt_clearance_m']*gap + .52*math.sin(7*theta+.68)
                if inner:
                    bottom += rng.uniform(2.8,4.5)
                elif k < 2:
                    bottom += rng.uniform(1.4,2.5)
                bottom = min(origin[2]-1.45,max(.59,bottom))
                middle = add(origin,mul(offset,.8))
                middle[2] -= .28
                end = add(edge,polar(bearing+1.45,rng.uniform(-.39,.39)))
                end[2] = bottom
                bend = add(edge,polar(bearing,.15))
                bend[2] = .52*middle[2]+.48*bottom
                grow('strand',f'{fork["id"]}/s{k}',fork,[origin,middle,bend,end],
                     [.009,.006,.003,.0015])
    return branches


def prepare(resolved, recipe):
    bounds = budget(recipe)
    frozen = dict(resolved)
    if (frozen.pop('resolved_sha256') != canonical_hash(frozen) or
            resolved['blueprint_id'] != 'sauce_colgante' or resolved['blueprint_version'] != '1.1.0'):
        raise ValueError('Referencia de sauce alterada')
    atlas = validate_resources(resolved['resources'])
    seeds = resolved['instance_request']['seeds']
    axes = structure(recipe['structure'],seeds['base'])
    wood = [mesh(b) for b in axes]
    scale = recipe['structure']['height_m']/max(v[2] for m in wood for v in m['vertices'])
    for b,m in zip(axes,wood,strict=True):
        for point in b['points_m']+m['vertices']:
            point[2] *= scale
        m['uv'] = wood_uv(dict(b,mesh=m))
    rng = random.Random(derive_seed(seeds['canopy'],VERSION))
    groups, cards = [], []
    for b,body in zip(axes,wood,strict=True):
        hanging = b['role']=='strand'
        count = 5 if hanging else CROWN.get(b['role'],0)
        for j in range(count):
            key = f"{b['id']}/g{j}"
            t = .52+.47*j/(count-1) if b['role']=='limb' else .1+.87*j/(count-1)
            angle = rng.uniform(0,math.tau)
            if hanging:
                axis = unit(polar(angle,.2,-1))
            else:
                tilt = rng.uniform(-.26,.9) - max(0., t-.65)*1.8
                axis = unit(polar(angle,1.,tilt))
            source = dict(id=key,origin_m=point_on(b,t),axis=axis,length_m=rng.uniform(1.08,1.52),
                          width_scale=rng.uniform(1.73,2.04),foliage_role='curtain' if hanging else 'crown',
                          atlas_variant=derive_seed(seeds['paint'],key)%4)
            g, panels = cascade(dict(b,mesh=body),source,j,atlas,seeds['canopy'])
            groups.append(g)
            cards.extend(panels)
    if (sum(len(m['polygons']) for m in wood+cards) != bounds['triangles']
            or len(groups) != bounds['crown']+bounds['hanging']):
        raise ValueError('La estructura no coincide con la cota')
    return dict(version=VERSION,structure=dict(branches=axes),wood=wood,groups=groups,foliage=cards,
                seeds=seeds,budget=bounds)
