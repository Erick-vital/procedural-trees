"""A2. Abedul de 10 m con ramillas en racimos y brotes interiores."""
import math
import random

from . import birch, birch_distribution
from .birch_sample import wood_uv
from .pine import add, mul, sub, point_on, unit, tube
from .pine_painted_sample import canonical_hash
from .seeds import derive_seed
from .willow_cascade import project
from .willow_dome import mesh, polar

VERSION = 'birch-clusters-0.1.0'
# Cantidad, secciones y lados por tubo, grupos en cada tubo.
LAYOUT = {'trunk': (1,13,8,3), 'root': (4,3,5,0), 'main': (18,9,6,2),
          'twig': (90,3,4,4), 'inner': (18,3,4,2)}


def budget(recipe):
    fixed = dict(version=VERSION, source='abedul_pintado@1.0.0', distribution=birch_distribution.VERSION,
                 pattern='racimos', height_m=10, limits=dict(triangles=6999, materials=2))
    if (set(recipe) != set(fixed) | {'lean_m','arch_m'} or any(recipe[k] != v for k,v in fixed.items())
            or any(type(recipe[k]) not in (int,float) or not 0 <= recipe[k] <= bound
                   for k,bound in [('lean_m',.65), ('arch_m',.24)])):
        raise ValueError('Receta de abedul A2 incompatible')
    wood = sum(n*(2*r*s-4) for n,r,s,_ in LAYOUT.values())
    groups = sum(n*g for n,_,_,g in LAYOUT.values())
    if wood+6*groups > recipe['limits']['triangles']:
        raise ValueError('Demasiados triángulos')
    return dict(wood=wood, groups=groups, foliage=6*groups, triangles=wood+6*groups, materials=2)


def structure(resolved, recipe):
    """Conservar raíces y alturas de arranque. Curvar los ejes en dos planos."""
    base = birch.structure(resolved['parameters'], resolved['base_seeds']['structure'])
    rng = random.Random(derive_seed(resolved['base_spec']['seed'], VERSION))
    phase = rng.uniform(0, math.tau)
    branches = []

    def grow(role, key, parent, points, radii):
        _, rings, sides, _ = LAYOUT[role]
        if len(points) != rings or len(radii) != rings:
            raise ValueError('Secciones de abedul incompatibles')
        b = dict(id=key, parent_id=parent, role=role, points_m=points, radii_m=radii, sides=sides)
        b['mesh'] = (tube(points, radii, sides, role == 'trunk') if role in ('trunk','root') else mesh(b))
        branches.append(b)
        return b

    axis = []
    for i,p in enumerate(base[0]['points_m']):
        t = i/12
        bend = polar(phase, recipe['lean_m']*t**1.35)
        twist = polar(phase+1.57, recipe['arch_m']*math.sin(2.5*math.pi*t)*t)
        axis.append(add(p, add(bend,twist)))
    trunk = grow('trunk', 'birch:trunk', None, axis, base[0]['radii_m'])
    for root in base[1:5]:
        grow('root', root['id'], trunk['id'], root['points_m'], root['radii_m'])
    for i,original in enumerate(base[5::6]):
        level = i/17
        origin = point_on(trunk, original['points_m'][0][2]/10)
        dx,dy,dz = sub(original['points_m'][-1],original['points_m'][0])
        yaw = math.atan2(dy,dx)
        length = math.hypot(dx,dy) * (1.08-.22*level)
        lift = min(9.62-origin[2], dz*(.60+.56*level)+length*rng.uniform(-.13,.16))
        bend = rng.uniform(-.45,.45)
        arch = (.23-.13*level)*length
        points = [add(origin,polar(yaw+bend*t, length*t, lift*t+4*t*(1-t)*arch))
                  for t in (j/8 for j in range(9))]
        main = grow('main', original['id'], trunk['id'], points, original['radii_m'])
        for k in range(6):
            inner = k == 5
            t = .19 if inner else .30+.135*k+rng.uniform(-.04,.04)
            start = point_on(main, t)
            side = (-1)**(i if inner else k)
            angle = yaw+bend*t+side*(1.85 if inner else rng.uniform(.72,1.32))
            extent = (.28 if inner else .38)*length*rng.uniform(.82,1.12)
            rise = min(9.69-start[2], .58+extent*.5) if inner else -extent*rng.uniform(.27,.69)
            arc = .13*extent
            end = add(start, polar(angle+.13*side,extent,rise))
            mid = add(start, polar(angle,.51*extent,rise*.5+arc))
            radius = original['radii_m'][0]*(1-t)**1.15*.47+.0013
            grow('inner' if inner else 'twig', main['id']+f':s:{k}', main['id'],
                 [start,mid,end], [radius,radius*.53,.0013])
    return branches


def distribute(resolved, branches):
    # Mantener la secuencia original de sorteos para las 18 primarias y
    # 90 secundarias. Reservar un flujo distinto para los brotes interiores.
    supports = {b['id']:b for b in branches}
    seed = resolved['canopy_spec']['seed']
    frames = birch.distribute([b for b in branches if b['role'] != 'inner'],resolved['parameters'],seed)
    frames = [birch_distribution.redirect(f, supports[f['support_id']], 'racimos') for f in frames]
    rng = random.Random(derive_seed(seed, VERSION))
    for b in branches:
        if b['role'] != 'inner':
            continue
        dx,dy,_ = sub(b['points_m'][-1], b['points_m'][0])
        for j,t in enumerate((.50,.93)):
            axis = unit(polar(math.atan2(dy,dx)+(-1)**j*.55,1,.76-j*.85))
            frames.append(dict(id=b['id']+f':g:{j}', support_id=b['id'], anchor_t=t,
                               origin_m=point_on(b,t), axis=axis, length_m=rng.uniform(.41,.56),
                               phase=rng.uniform(0,math.pi)))
    for f in frames:
        b = supports[f['support_id']]
        if not 0 < f['anchor_t'] < 1:
            raise ValueError('Tallo fuera de su recorrido')
        # El pivote de flexión está sobre un triángulo real de la rama.
        target = add(f['origin_m'], mul(f['axis'], .004))
        f['origin_m'] = project(b, target)
    return frames


def cards(groups, atlas, trunk):
    """Separar planos alrededor del anclaje común y graduar la luz interior."""
    result = []
    for group in groups:
        region = atlas['regions'][group['atlas_variant']]
        ax,ay = region['anchor']
        w,h = atlas['atlas_size']
        p = group['origin_m']
        radius = math.dist(p,point_on(trunk,p[2]/10))
        light = min(1., radius*.39 + .37*(p[2]/10)**3)
        for i in range(3):
            colors = []
            for k in range(4):
                tone = .63+.24*light+(.13 if k >= 2 else 0)
                colors.append([round(c*65535)/65535 for c in (tone, .92*tone+.08, .93*tone)]+[1.])
            result.append(dict(source_support_id=group['id'], plane=i, root_uv=[ax/w,1-ay/h],
                               span_uv=(region['tip_y']-ay)/h, colors=colors,
                               vertices=group['vertices'][4*i:4*i+4], uv=group['uv'][4*i:4*i+4],
                               polygons=[[0,1,2],[0,2,3]]))
    return result


def prepare(resolved, recipe):
    bounds = budget(recipe)
    frozen = resolved.copy()
    digest = frozen.pop('resolved_sha256')
    if (digest != canonical_hash(frozen) or resolved['blueprint_id'] != 'abedul_pintado'
            or resolved['blueprint_version'] != '1.0.0' or resolved['profile'] != 'adulto'
            or resolved['parameters'] != resolved['blueprint_definition']['parameters']
            or resolved['budget_upper_bound'] != birch.budget(resolved['parameters'], resolved['limits'])):
        raise ValueError('Se requiere el perfil adulto 1.0.0 intacto')
    atlas = birch.validate_resources(resolved['resources'])
    branches = structure(resolved, recipe)
    frames = distribute(resolved, branches)
    groups = birch.represent(frames, atlas, resolved['paint_seed'], recipe['height_m'])
    foliage = cards(groups, atlas, branches[0])
    wood = []
    for b in branches:
        uv = wood_uv(b)
        wood.append(dict(b.pop('mesh'), uv=uv, sides=b['sides']))
    if (len(groups) != bounds['groups'] or len(foliage)*2 != bounds['foliage']
            or sum(len(m['polygons']) for m in wood) != bounds['wood']
            or any(not 0 <= v[2] <= 10.000001 for m in wood+foliage for v in m['vertices'])):
        raise ValueError('Geometría de abedul fuera de los límites')
    anchors = [dict(id=g['id'], parent_branch_id=g['support_id'], anchor_m=g['origin_m'],
                    anchor_t=g['anchor_t'], tile=g['atlas_variant']) for g in groups]
    return dict(version=VERSION, seeds=resolved['instance_request']['seeds'], source=digest, budget=bounds,
                recipe=recipe, structure=dict(branches=branches), wood=wood, groups=anchors, foliage=foliage)
