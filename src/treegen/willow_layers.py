"""S3–S4. Dos muestreos de la misma copa y sus cortinas."""
import math
import random

from . import willow_dome as dome, willow_openings
from .birch_sample import wood_uv
from .pine import add, sub, mul, unit, cross
from .seeds import derive_seed
from .willow import validate_resources
from .willow_cascade import card, on_strand, project

VERSION = 'willow-layers-0.1.0'
LIMITS = {'optimized': dict(triangles_min=1, triangles_max=6999, materials=2),
          'detail': dict(triangles_min=10000, triangles_max=12000, materials=2)}
CURVED = 12
STATIONS = 446
ACCENTS = 154
EXTRA_FOLDS = 300
STRANDS = dome.LAYOUT['strand'][0]


def budget(recipe, quality):
    if quality not in LIMITS or recipe != dict(version=VERSION, source=dome.VERSION, **LIMITS):
        raise ValueError('Receta de calidades del sauce incompatible')
    detail = quality == 'detail'
    wood = sum(n*(2*r*s-4) for k,(n,r,s) in dome.LAYOUT.items() if k != 'strand')
    rings = STRANDS*7 if detail else STRANDS*3+CURVED
    wood += 6*rings-4*STRANDS
    shoulder = dome.LAYOUT['fork'][0]*(6 if detail else 3)
    crown = sum(dome.LAYOUT[k][0]*n for k,n in dome.CROWN.items())+shoulder
    hanging = STATIONS + (ACCENTS if detail else 0)
    folds = shoulder+hanging+EXTRA_FOLDS if detail else STRANDS*2
    total = wood+6*(crown+hanging)+2*folds
    limits = LIMITS[quality]
    if not limits['triangles_min'] <= total <= limits['triangles_max']:
        raise ValueError('Presupuesto de sauce excedido')
    return dict(wood=wood, crown=crown, hanging=hanging, folds=folds, triangles=total)


def allocate(weights, count, low, high):
    """Dividir las estaciones por longitud útil sin exceder el cupo global."""
    result = dict.fromkeys(weights, low)
    if not low*len(weights) <= count <= high*len(weights):
        raise ValueError('Cupo de estaciones imposible')
    for _ in range(count-low*len(weights)):
        key = max((k for k in weights if result[k] < high), key=lambda k: weights[k]/(result[k]+.5))
        result[key] += 1
    return result


def guide(branch, seed):
    # La misma deriva lateral para las hebras hermanas y un desfase por hebra.
    key = branch['id']
    rng = random.Random(derive_seed(seed, VERSION+key))
    a, elbow, bend, end = branch['points_m']
    height = elbow[2]-end[2]
    angle = math.tau*derive_seed(seed, branch['parent_id'])/2**31 + rng.uniform(-.42,.42)
    swing = dome.polar(angle, min(.38, height*.095)*rng.uniform(.62,1.13))
    bow = sub(bend, add(elbow, mul(sub(end,elbow),.48)))

    def path(t):
        p = add(elbow, mul(sub(end,elbow),t))
        return add(add(p, mul(bow,4*t*(1-t))), mul(swing,math.sin(math.tau*t)))

    points = [a,elbow]+[path(i/5) for i in range(1,5)]+[end]
    arc = sum(math.dist(x,y) for x,y in zip(points,points[1:]))
    # Error de sustituir la curva por una recta, ponderado por exposición.
    errors = [math.dist(points[i+1],add(elbow,mul(sub(end,elbow),i/5))) for i in range(1,5)]
    worst = errors.index(max(errors))+2
    return dict(points=points, worst=worst, error=max(errors)*(1+.09*math.hypot(*end[:2])),
                weight=arc**.78*rng.uniform(.92,1.08), swing=unit(swing))


def resample(branch, guide, detail, curved):
    indices = list(range(7)) if detail else [0,1,guide['worst'],6] if curved else [0,1,6]
    radii = [.009,.006,.0048,.0037,.0028,.0021,.0015]
    axis = dict(branch,points_m=[guide['points'][i] for i in indices],radii_m=[radii[i] for i in indices])
    body = dome.mesh(axis)
    body['uv'] = wood_uv(dict(axis,mesh=body))
    return axis, body


def fan(branch, atlas, seeds, key, point, axis, length, width, folds, role):
    """Tres planos con apertura gradual, pigmento común y pliegues fuera del plano."""
    rng = random.Random(derive_seed(seeds['canopy'], VERSION+key))
    group = dict(id=key, parent_branch_id=branch['id'], anchor_m=project(branch,point),
                 role=role, length_m=length)
    side = unit(cross(axis, [0,1,0] if abs(axis[2])>.9 else [0,0,1]))
    normal = cross(axis,side)
    phase = rng.random()*math.pi
    tile = derive_seed(seeds['paint'],key)%4
    value = rng.uniform(.74,.98)
    panels = []
    for plane, tilt in enumerate((0.,-.32,.27)):
        angle = phase + plane*math.pi/3 + rng.uniform(-.12,.12)
        radial = add(mul(side,math.cos(angle)),mul(normal,math.sin(angle)))
        growth = unit(add(axis,mul(cross(axis,radial),tilt)))
        scale = (1.,rng.uniform(.66,.84),rng.uniform(.78,.97))[plane]
        bend = rng.uniform(.10,.21) * rng.choice((-1,1))
        direction = cross(growth,radial)
        if role == 'shoulder':
            # Al pasar el borde de la copa el segundo tramo cae hacia el suelo.
            direction = [0,0,-1]
            bend = abs(bend)*1.65
        v = value*rng.uniform(.92,1.03)
        panels.append(card(group,plane,atlas,(tile+plane)%4,growth,radial,length*scale,
                           width*rng.uniform(.86,1.08),bend if plane < folds else 0.,
                           [v*.88,v,v*.87],fold_direction=direction))
    return group, panels


def prepare(resolved, source, recipe, quality, *, openings=None):
    bounds = budget(recipe,quality)
    if openings is not None:
        willow_openings.validate(openings, VERSION)
    master = dome.prepare(resolved,source)
    axes = master['structure']['branches']
    if openings is not None:
        willow_openings.separate(axes, openings)
    seeds = master['seeds']
    atlas = validate_resources(resolved['resources'])
    detail = quality == 'detail'
    guides = {b['id']:guide(b,seeds['base']) for b in axes if b['role']=='strand'}
    curved = set(sorted(guides,key=lambda k:guides[k]['error'],reverse=True)[:CURVED])
    weights = {k:g['weight'] for k,g in guides.items()}
    counts = allocate(weights,STATIONS,3,9)
    accents = allocate(weights,ACCENTS,0,4)
    doubles = allocate(weights,EXTRA_FOLDS,1,7)
    # Se conserva la copa S2 completa, incluidos sus anclajes y pigmentos.
    groups = [g for g in master['groups'] if g['role']=='crown']
    keep = {g['id'] for g in groups}
    cards = [c for c in master['foliage'] if c['source_support_id'] in keep]
    wood = master['wood']
    forks = {b['id']:b for b in axes if b['role']=='fork'}
    for i,b in enumerate(axes):
        if b['role'] != 'strand':
            continue
        key = b['id']
        g = guides[key]
        axes[i],wood[i] = resample(b,g,detail,key in curved)
        branch = dict(axes[i],mesh=wood[i])
        rng = random.Random(derive_seed(seeds['canopy'],key))
        start, elbow = branch['points_m'][:2]
        reach = sub(elbow,start)
        outward = unit(reach[:2]+[0.])
        inner = math.hypot(*forks[b['parent_id']]['points_m'][-1][:2]) < source['structure']['radius_m']*.6
        index = int(key.rsplit('/s',1)[1])
        # Tres puentes por horquilla. El segundo abanico interior nace más abajo.
        for j in range(2 if inner else 1):
            if (j or (not inner and index%2==0)) and not detail:
                continue
            point = add(start,mul(reach,.78 if j else .26))
            direction = unit(add(outward,[0,0,-1.12 if j else -.54]))
            length = rng.uniform(1.15,1.62) if not j else 1.04
            group,panels = fan(branch,atlas,seeds,key+'/edge'+str(j),point,direction,
                               length,length*1.44,int(detail),'shoulder')
            groups.append(group)
            cards.extend(panels)
        count = counts[key]
        n = count+(accents[key] if detail else 0)
        if doubles[key] > n and detail:
            raise ValueError('Exceso de pliegues en una hebra')
        rng = random.Random(derive_seed(seeds['canopy'],VERSION+key))
        for j in range(n):
            fine = j >= count
            t = ((j-count+.61)/accents[key] if fine else (j+.32)/count)
            t += rng.uniform(-.09,.09)/count
            point,arc = on_strand(branch,t)
            ahead,_ = on_strand(branch,min(1.,t+.55/count))
            tangent = unit(sub(ahead,point))
            drift = mul(g['swing'],.22*math.cos(math.tau*t))
            axis = unit(add(add(mul(tangent,.53),[0,0,-.58]),drift))
            length = min(1.95,arc/count*rng.uniform(1.36,1.72))
            width = min(1.52,length*1.14)*(1-.52*t**2)
            if fine:
                axis = unit(add(axis,mul(g['swing'],rng.choice((-1,1))*.51)))
                length *= .88
                width *= .58
            if j == count-1:
                length *= rng.uniform(.71,.97)
            length = min(length,.78*(point[2]-.19))
            width = min(width,length*1.25)
            folds = 1+int(j<doubles[key]) if detail else int(j in (1,count-1))
            group,panels = fan(branch,atlas,seeds,key+'/fall'+str(j),point,axis,length,
                               width,folds,'accent' if fine else 'curtain')
            groups.append(group)
            cards.extend(panels)
    if (len(groups) != bounds['crown']+bounds['hanging'] or
            sum(len(m['polygons']) for m in wood+cards) != bounds['triangles'] or
            min(p[2] for c in cards for p in c['vertices']) < .05):
        raise ValueError('Cortinas fuera de presupuesto o en contacto con el suelo')
    version = VERSION if openings is None else willow_openings.VERSION
    return dict(version=version,quality=quality,structure=dict(branches=axes),wood=wood,
                seeds=seeds,groups=groups,foliage=cards,budget=bounds)
