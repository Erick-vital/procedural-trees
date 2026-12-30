"""P1. Tres distribuciones de acículas sobre una primaria real del pino 2.3.0."""
import math
import random

from . import pine_painted
from .pine import add, sub, mul, cross, unit, point_on, seed
from .pine_painted_cards import OUTLINE, FACES
from .pine_painted_sample import ROW_CENTERS, canonical_hash

VERSION = 'pine-distribution-0.1.2'
PRIMARY = 'pine:p:0:0'
VARIANTS = ('actual', 'abanico', 'cascada', 'estratificada')
# Corte a la altura del último vértice superior. El contorno UV queda intacto.
BENT = ((.05,-.155),(.65,-.155),(.97,-.155),(.97,.12),(.65,.155),(.05,.155))
SECTIONS = ((0,1,4),(0,4,5),(1,2,3),(1,3,4))
STEM_U = .06


def projection(resolved):
    if (resolved['blueprint_id'],resolved['blueprint_version']) != ('pino_conico','2.3.0'):
        raise ValueError('Se requiere el pino pintado 2.3.0')
    base = resolved['parameters']['base']
    if base != resolved['blueprint_definition']['parameters']['base'] or resolved['parameters_differ_from_profile']:
        raise ValueError('Muestra fuera del perfil cónico')
    count = base['whorl_count']*base['branches_per_whorl']
    wood = resolved['budget_upper_bound']['wood_triangles']
    foliage = count*84 + 3*6
    if count != 48 or wood+foliage > 6999 or resolved['limits']['materials'] < 2:
        raise ValueError('Presupuesto del adulto excedido')
    return dict(primaries=count, wood_max=wood, foliage=foliage, total_max=wood+foliage, materials=2)


def layout(key):
    """Anclaje, azimut, inclinación, longitud relativa, ancho y giro distal en grados."""
    if key == 'abanico':
        for i in range(6):
            for sign in (-1,1):
                yield .19+.118*i+.034*sign, sign*(62-6*i), -12+3*i, .44-.028*i, .43, 0
    elif key == 'cascada':
        for i in range(3):
            for sign in (-1,1):
                yield .215+.207*i+.055*sign, sign*(49-5*i), -45+5*i+sign*5, .49-.034*i, .47, 58
                if i < 2:
                    yield .32+.24*i-.04*sign, sign*39, -5+6*i, .365, .43, 0
    elif key == 'estratificada':
        for i in range(3):
            for sign in (-1,1):
                offset = (.025,.074,.047)[i]*sign
                yield .19+.22*i+offset, sign*(56-6*i), -25+3*i+sign*7, .49-.035*i, .54, 43
                if i < 2:
                    yield .265+.26*i-.056*sign, sign*(31+6*i), 18-6*i+sign*5, .43, .52, 0
    else:
        raise ValueError('Distribución de pino desconocida')
    yield .714, -13, 13, .31, .42, 0
    yield .825, 9, 18, .285, .45, 0


def tuft(branch, index, spec, rng, paint):
    t, spread, pitch, size, width, lift = spec
    t += rng.uniform(-.019,.019)
    origin = point_on(branch,t)
    tangent = unit(sub(point_on(branch,t+.01),point_on(branch,t-.01)))
    azimuth = math.atan2(tangent[1],tangent[0])+math.radians(spread+rng.uniform(-6,6))
    angle = .38*math.asin(tangent[2])+math.radians(pitch+rng.uniform(-6,6))
    roll = rng.uniform(-.72,.72)
    length = math.dist(branch['points_m'][0],branch['points_m'][-1])*size*rng.uniform(.91,1.09)
    side = [-math.sin(azimuth),math.cos(azimuth),0]
    radial = [math.cos(azimuth),math.sin(azimuth),0]

    def heading(a):
        return add(mul(radial,math.cos(a)),[0,0,math.sin(a)])

    axis, tip = heading(angle), heading(angle+math.radians(lift))
    atlas = int(canonical_hash([paint,branch['id'],index])[:8],16)%3
    vertices, uv, faces = [], [], []
    contour, triangles = (BENT,SECTIONS) if lift else (OUTLINE,FACES)
    for turn in (roll,roll+math.pi/2):
        offset = len(vertices)
        for u,v in contour:
            # En la fila central, el borde inferior histórico invade las
            # acículas de la tercera fila. El canal transparente pasa por y=840.
            # Recorte común a las tres UV para separar geometría y semilla de pintura.
            v = max(v,1-840/1254-ROW_CENTERS[1])
            # Las dos láminas giran en la misma bisagra, con la normal bisectriz.
            distal = max(0,u-.65)
            center = add(origin,mul(add(mul(axis,u-STEM_U-distal),mul(tip,distal)),length/(.97-STEM_U)))
            direction = tip if distal else unit(add(axis,tip))
            across = add(mul(side,math.cos(turn)),mul(cross(direction,side),math.sin(turn)))
            vertices.append(add(center,mul(across,length*width*v/.31)))
            uv.append([u,ROW_CENTERS[atlas]+v])
        faces.extend([[offset+a,offset+c,offset+b] for a,b,c in triangles])
    return dict(group_id=f"{branch['id']}:spray:{index}",support_id=branch['id'],anchor_t=t,
                origin_m=origin,atlas_variant=atlas,vertices=vertices,polygons=faces,uv=uv)


def prepare(resolved):
    bounds = projection(resolved)
    pine_painted.validate_resources(resolved['resources'])
    branches,wood,groups = pine_painted.build(resolved)
    primary = next(b for b in wood if b['id'] == PRIMARY)
    supports = {PRIMARY} | {b['id'] for b in branches if b['parent_id'] == PRIMARY}
    variants = {'actual':[g for g in groups if g['support_id'] in supports]}
    if len(variants['actual']) != 9:
        raise ValueError('Referencia de pino inesperada')
    for key in VARIANTS[1:]:
        rng = random.Random(seed(resolved['base_seeds']['structure'],PRIMARY))
        groups = [tuft(primary,i,spec,rng,resolved['paint_seed']) for i,spec in enumerate(layout(key))]
        if sum(len(g['polygons']) for g in groups) != 84:
            raise ValueError('Presupuesto de rama incorrecto')
        variants[key] = groups
    return dict(version=VERSION,seeds=resolved['instance_request']['seeds'],source=resolved['resolved_sha256'],
                wood=[primary],projection=bounds,variants=variants)
