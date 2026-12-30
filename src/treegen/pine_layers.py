"""P2. Adulto cónico con ramas estratificadas P1 y madera por altura."""
import math
import random

from . import pine_distribution as sample, pine_painted
from .pine import point_on, sub, add, mul, lerp, tube, seed
from .pine_painted_sample import ROW_CENTERS
from .pine_painted_wood import root_cap_inside

VERSION = 'pine-layers-0.1.1'


def budget(recipe):
    if (recipe['version'] != VERSION or recipe['source'] != 'pino_conico@2.3.0'
            or recipe['branch'] != sample.VERSION or recipe['variant'] != 'estratificada'
            or not -.2 <= recipe['lower_slope'] <= 0 or not .25 <= recipe['upper_slope'] <= .55
            or len(recipe['reach_by_level']) != 8 or not all(.85 <= x <= 1.45 for x in recipe['reach_by_level'])
            or not .8 <= recipe['minimum_spray_span_m'] <= 1.7
            or not 1 <= recipe['base_scale'] <= 1.25):
        raise ValueError('Receta de pino fuera del perfil P2')
    # 13 anillos de 8 lados. Cada primaria tiene cinco anillos y la tapa distal.
    wood = 12*16+12 + 48*(4*12+4)
    foliage = 48*84 + 3*6
    if (wood+foliage > min(6999,recipe['limits']['triangles']) or recipe['limits']['materials'] != 2):
        raise ValueError('Presupuesto de pino excedido')
    return dict(wood=wood,foliage=foliage,triangles=wood+foliage,materials=2)


def body(branch, trunk=False):
    points, n = branch['points_m'], branch['sides']
    mesh = tube(points,branch['radii_m'],n,vertical=trunk)
    if not trunk:
        # Solo retirar la tapa interior tras comprobar su inclusión en el tronco.
        faces = mesh['polygons']
        tail = 2*(n-2)
        mesh['polygons'] = faces[:-tail]+faces[-tail+1::2]
    lengths = [0.]
    for a,b in zip(points,points[1:]):
        lengths.append(lengths[-1]+math.dist(a,b))
    mesh['uv'] = [[i/n,s/.8] for s in lengths for i in range(n)]
    mesh['sides'] = n
    return mesh


def primary(source, trunk, recipe):
    a,b,c,d = source['points_m']
    height = source['whorl']/7
    length = math.dist(a[:2],d[:2])
    # Respetar la variación de pendiente histórica y levantar progresivamente el brote.
    slope = (recipe['lower_slope']*(1-height)+recipe['upper_slope']*height**1.65
             + .51*((d[2]-a[2])/length-.16))
    reach = recipe['reach_by_level'][source['whorl']]
    length *= reach
    sag = .30-.18*height
    pts = [a]
    for i,p in enumerate((b,c,d),1):
        t = i/3
        z = length*(slope*t-sag*t*(1-t))
        pts.append([*lerp(a,p,reach)[:2],a[2]+z])
    path = dict(id=source['id'],points_m=pts)
    r = source['radii_m'][0]
    radius = trunk['radii_m'][0]*(1-.97*a[2]/12)
    neck = min(.29,1.12*radius/length)
    collar = point_on(path,neck)
    branch = dict(id=source['id'],parent_id=trunk['id'],sides=6,whorl=source['whorl'],
                  points_m=[a,collar,*pts[1:]],radii_m=[1.38*r,1.15*r,*source['radii_m'][1:]],
                  knots=[0.,neck,1/3,2/3,1.])
    mesh = body(branch)
    if not root_cap_inside(dict(branch,mesh=mesh),trunk):
        raise ValueError('Cuello expuesto en '+source['id'])
    return path,branch,mesh


def leader(original):
    # Volver a centrar el tallo visible sin mover los tres anclajes históricos.
    g = dict(original)
    center = ROW_CENTERS[g['atlas_variant']]
    g['uv'] = [[u,max(v-center,1-840/1254-ROW_CENTERS[1])+center] for u,v in original['uv']]
    g['vertices'] = []
    for start in (0,5):
        a,b,c = original['vertices'][start:start+3]
        axis = mul(sub(b,a),1/.92)
        side = mul(sub(c,b),1/.275)
        for u,v in g['uv'][start:start+5]:
            g['vertices'].append(add(g['origin_m'],add(mul(axis,u-sample.STEM_U),mul(side,v-center))))
    return g


def prepare(resolved, recipe):
    bounds = budget(recipe)
    sample.projection(resolved)
    pine_painted.validate_resources(resolved['resources'])
    _,old,reference = pine_painted.build(resolved)
    trunk = old[0]
    foot = point_on(trunk,.038)
    axis = dict(id=trunk['id'],parent_id=None,sides=8,
                points_m=[trunk['points_m'][0],foot,*trunk['points_m'][1:]],
                radii_m=[recipe['base_scale']*trunk['radii_m'][0],.231,*trunk['radii_m'][1:]],
                knots=[0.,.038,*[i/11 for i in range(1,12)]])
    branches,wood = [axis],[body(axis,True)]
    foliage = [leader(g) for g in reference if g['support_id']==trunk['id']]
    pattern = list(sample.layout(recipe['variant']))
    for source in old[1:]:
        path,branch,mesh = primary(source,trunk,recipe)
        branches.append(branch)
        wood.append(mesh)
        rng = random.Random(seed(resolved['base_seeds']['structure'],source['id']))
        length = math.dist(path['points_m'][0],path['points_m'][-1])
        for index,spec in enumerate(pattern):
            group = sample.tuft(path,index,spec,rng,resolved['paint_seed'])
            # Las ramas cercanas a la guía son cortas. Mantener masa y transición al ápice.
            factor = max(1.,recipe['minimum_spray_span_m']/length)
            origin = group['origin_m']
            highest = max(v[2] for v in group['vertices'])
            if highest > origin[2]:
                factor = min(factor,(11.97-origin[2])/(highest-origin[2]))
            group['vertices'] = [lerp(origin,v,factor) for v in group['vertices']]
            foliage.append(group)
    if (len(branches)!=49 or len(foliage)!=579 or
            any(sum(len(m['polygons']) for m in meshes)!=bounds[key]
                for key,meshes in [('wood',wood),('foliage',foliage)]) or
            any(not 0 < v[2] <= 12 for g in foliage for v in g['vertices'])):
        raise ValueError('Geometría del adulto fuera de presupuesto o altura')
    return dict(version=VERSION,recipe=recipe,seeds=resolved['instance_request']['seeds'],
                source=resolved['resolved_sha256'],budget=bounds,branches=branches,wood=wood,foliage=foliage,
                reference=reference,reference_wood=[dict(b['mesh'],uv=b['uv']) for b in old])
