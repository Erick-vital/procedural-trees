"""S1. Abanicos de copa y cortinas de una primaria del sauce adulto."""
from collections import defaultdict
import math
import random

from .pine import add, sub, mul, unit, cross
from .seeds import derive_seed
from .surface_evaluation import closest_point_on_triangle
from .willow import build, validate_resources

VERSION = 'willow-cascade-0.1.0'
# Dos grupos por hebra reciben una lámina con una sección intermedia.
BENDS = (1, 3)


def project(branch, point):
    mesh = branch['mesh']
    options = (closest_point_on_triangle(point, *(mesh['vertices'][i] for i in face))
               for face in mesh['polygons'])
    return min(options, key=lambda p: math.dist(point, p))


def on_strand(branch, fraction):
    """Muestrear por distancia recorrida, incluso en el codo de la hebra."""
    points = branch['points_m']
    spans = [math.dist(a, b) for a, b in zip(points, points[1:])]
    if not 0 <= fraction <= 1 or min(spans) < 1e-6:
        raise ValueError('Tramo de sauce inválido')
    left = fraction*sum(spans)
    for a, b, length in zip(points, points[1:], spans):
        if left <= length:
            return add(a, mul(sub(b, a), left/length)), sum(spans)
        left -= length
    return points[-1], sum(spans)


def card(group, plane, atlas, tile, axis, radial, length, width, bend, tint, *, fold_direction=None):
    region = atlas['regions'][tile]
    w, h = atlas['atlas_size']
    x0, y0, x1, y1 = region['box']
    ax, ay = region['anchor']
    span = region['tip_y']-ay
    rows = [y0+.5, y1-.5]
    if bend:
        rows.insert(1, ay+span*.48)
    vertices, uv, colors, faces = [], [], [], []
    for i, y in enumerate(rows):
        t = (y-ay)/span
        # El primer tramo es afín hasta el pliegue para no mover el tallo.
        center = add(group['anchor_m'], mul(axis, length*t))
        if bend and i == 2:
            center = add(center, mul(fold_direction or radial, bend*length))
        for x in (x0+.5, x1-.5):
            vertices.append(add(center, mul(radial, width*(x-ax)/span)))
            uv.append([x/w, 1-y/h])
            colors.append([round(min(1., c*(.82+.21*t))*65535)/65535 for c in tint]+[1.])
        if i:
            j = 2*i-2
            faces.extend([[j,j+1,j+3], [j,j+3,j+2]])
    return dict(source_support_id=group['id'], source_branch_id=group['parent_branch_id'],
                plane=plane, tile=tile, vertices=vertices, polygons=faces, uv=uv,
                colors=colors, root_uv=[ax/w, 1-ay/h], span_uv=span/h)


def cascade(branch, source, index, atlas, seed):
    rng = random.Random(derive_seed(seed, VERSION+source['id']))
    hanging = branch['role'] == 'strand'
    if hanging:
        # Cada estación enlaza con la siguiente. Reducir las puntas cerca del suelo.
        point, arc = on_strand(branch, .055+.208*index+rng.uniform(-.021,.021))
        length = min(2.2, max(1.02, arc*.299), (point[2]-.29)*.88)
        if index == 4:
            length = min(length, source['length_m']*1.22)
        width = min(1.48, length*.96)
        axis = unit([source['axis'][0]*.55, source['axis'][1]*.55, -1])
    else:
        point = source['origin_m']
        length = source['length_m']
        width = length*source['width_scale']*.97
        axis = unit(add(source['axis'], [0,0,-.14]))
    if length < .2:
        raise ValueError('Sin espacio para la caída del follaje')
    group = dict(id=source['id'], parent_branch_id=branch['id'], anchor_m=project(branch,point),
                 role=source['foliage_role'], length_m=length)
    side = unit(cross(axis, [0,1,0] if abs(axis[2]) > .9 else [0,0,1]))
    normal = cross(axis, side)
    phase = rng.random()*math.pi
    cards = []
    for plane in range(3):
        angle = phase+plane*math.pi/3+rng.uniform(-.13,.13)
        radial = add(mul(side, math.cos(angle)), mul(normal, math.sin(angle)))
        # Tres dibujos y longitudes distintos, con las puntas en varios planos.
        tilt = (.09, -.27, .34)[plane] if hanging else (.24, -.34, .31)[plane]
        growth = add(mul(axis, math.cos(tilt)), mul(cross(axis,radial), math.sin(tilt)))
        scale = (1., rng.uniform(.68,.87), rng.uniform(.81,.97))[plane] if hanging else rng.uniform(.9,1.12)
        bend = rng.choice([-.15,.15]) if hanging and index in BENDS and not plane else 0.
        value = rng.uniform(.74, .98) if hanging else rng.uniform(.64, .96)
        tint = [value*.88, value, value*.87]
        tile = (source['atlas_variant']+plane)%4
        cards.append(card(group, plane, atlas, tile, growth, radial, length*scale,
                          width*rng.uniform(.86,1.07), bend, tint))
    if min(v[2] for c in cards for v in c['vertices']) < .05:
        raise ValueError('La cortina alcanza el suelo')
    return group, cards


def prepare(resolved):
    from .blueprints import canonical_hash
    frozen = dict(resolved)
    if frozen.pop('resolved_sha256') != canonical_hash(frozen):
        raise ValueError('Resolución de sauce alterada')
    if resolved['blueprint_id'] != 'sauce_colgante' or resolved['blueprint_version'] != '1.1.0':
        raise ValueError('Se requiere el sauce adulto aprobado')
    base = resolved['parameters']['base']
    if (base['primary_count'], base['secondary_count']) != (8, 10):
        raise ValueError('Se requiere la estructura adulta de referencia')
    limit = resolved['budget_upper_bound']['triangles_max']
    projection = limit + 2*len(BENDS)*base['primary_count']*(base['secondary_count']-3)
    if projection > 6999 or resolved['parameters']['canopy']['groups_per_secondary'] != 5:
        raise ValueError('Presupuesto o estaciones incompatibles')
    atlas = validate_resources(resolved['resources'])
    _, original, leaves = build(resolved)
    key = 'willow:p:0'
    branches = [b for b in original if b['id']==key or b['parent_id']==key]
    lookup = {b['id']:b for b in branches}
    source = [g for g in leaves if g['support_id'] in lookup]
    if len(branches) != 11 or len(source) != 74:
        raise ValueError('Rama de referencia incompleta')
    wood = [dict(b['mesh'], uv=b['uv'], sides=b['sides']) for b in branches]
    groups, cards = [], []
    stations = defaultdict(int)
    for item in source:
        parent = item['support_id']
        group, panels = cascade(lookup[parent], item, stations[parent], atlas, resolved['canopy_spec']['seed'])
        stations[parent] += 1
        groups.append(group)
        cards.extend(panels)
    axes = [{k:v for k,v in b.items() if k not in ('mesh','uv')} for b in branches]
    return dict(version=VERSION, structure=dict(branches=axes), wood=wood, groups=groups,
                foliage=cards, reference=source, projection=projection,
                seeds=resolved['instance_request']['seeds'])
