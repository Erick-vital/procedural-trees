"""Muestra de corteza. La topología y los puntos de anclaje se conservan."""
import math
from .oak_growth_mesh import tube
from .seeds import derive_seed

VERSION = 'oak-bark-study-0.1.0'


def paint(branch, seed):
    if type(seed) is not int or not 0 <= seed < 2147483647:
        raise ValueError('Semilla de pintura inválida')
    points, radii, sides = branch['points'], branch['radii'], branch['sides']
    if (not 2 <= len(points) <= 32 or len(radii) != len(points)
            or type(sides) is not int or not 3 <= sides <= 16
            or not all(math.isfinite(r) and 0 < r <= 4 for r in radii)):
        raise ValueError('Anillos de corteza inválidos')
    distances = [0.]
    for a, b in zip(points, points[1:]):
        step = math.dist(a, b)
        if not 1e-6 < step < 20:
            raise ValueError('Tramo de corteza inválido')
        distances.append(distances[-1]+step)
    def variation(key):
        return derive_seed(seed, f"{VERSION}:{branch['id']}:{key}") / 2147483647

    mesh = tube(branch)
    uv, colors = [], []
    # En las ramas gruesas la vuelta es completa. Blender desdobla la
    # costura en UV por esquina. Las ramillas leen una fracción del motivo.
    cylindrical = max(radii) >= .18 and sides >= 5
    grain = 0.
    width = min(.76, .77*math.sqrt(2*max(radii)))
    left = .02 + (.96-width)*variation('offset')
    shift = int(sides*variation('azimuth'))
    split = sides//2
    span = min(.82, distances[-1]/(1.3+3.4*math.sqrt(max(radii))))
    start = .09+(.82-span)*variation('start')
    tint = variation('hue')-.5
    phase = math.tau*variation('flow')
    for i, distance in enumerate(distances):
        if i:
            girth = math.pi*(radii[i]+radii[i-1])
            grain += (distance-distances[i-1])/max(1.55,1.1*girth)
        taper = .6+.4*math.sqrt(radii[i]/max(radii))
        base = max(0., 1-points[i][2]/1.8)
        for j in range(sides):
            k = (j+shift)%sides
            u = k/split if k <= split else (sides-k)/(sides-split)
            # Desfasar las vetas de cada cara para que no formen chevrones.
            angle = math.tau*k/sides
            fraction = distance/distances[-1]
            wave = math.sin(angle + phase + 4*fraction)
            skew = .12*math.sin(angle) + .06*wave
            local = u + 4*u*(1-u)*skew
            if cylindrical:
                uv.append([k/sides, variation('start')+grain+.08*math.sin(angle+phase)])
            else:
                uv.append([left+width*(.5+(local-.5)*taper),
                           start+span*(fraction+.09*math.sin(angle))])
            # Pigmento en RGB lineal. La base es más terrosa, sin luz horneada.
            value = .86+.08*wave-.10*(1-fraction)
            colors.append([value+.06*tint-.17*base, value-.08*base, value-.08*tint-.20*base, 1.])
    mesh.update(uv=uv, colors=colors, sides=sides)
    return mesh


def sample(model, seed):
    # Dos brazos opuestos del mismo roble. Solo grupos completos del soporte.
    branches = [b for b in model['structure']['branches']
                if b['id'] == 'trunk' or b['id'].split('/')[0] in ('p:0','p:1')]
    selected = {b['id'] for b in branches}
    groups, cards = [], []
    for i, group in enumerate(model['groups']):
        if group['parent_branch_id'] in selected:
            groups.append(group)
            cards.extend(model['foliage'][3*i:3*i+3])
    if not 3 <= len(branches) <= 256 or not 1 <= len(groups) <= 216 or len(cards) != 3*len(groups):
        raise ValueError('Muestra incompleta')
    return dict(version=VERSION, seed=seed, groups=groups, foliage=cards,
                reference=[tube(b) for b in branches], wood=[paint(b,seed) for b in branches])
