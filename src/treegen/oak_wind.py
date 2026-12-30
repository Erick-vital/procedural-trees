"""Viento para ramillas D/E. Coeficientes lineales en metros, ejes de Godot."""
from collections import Counter, defaultdict
import math
import struct

from .branch_structure import add, dot, mul, sub
from .oak_growth import sample
from .seeds import derive_seed
from .surface_evaluation import closest_point_on_triangle

VERSION = 'oak-wind-0.1.0'
ZERO = (0.,) * 7


def xyz(point):
    x, y, z = point
    return struct.unpack('<3f', struct.pack('<3f', x, z, -y))


def phase(seed, key):
    return math.tau * derive_seed(seed, VERSION + ':' + key) / 2147483647


def mix(rows, weights):
    return tuple(sum(w*x for w, x in zip(weights, axis, strict=True)) for axis in zip(*rows, strict=True))


def support(anchor, triangles):
    """Punto sobre el GLB y pesos de sus tres esquinas, también junto a aristas."""
    def candidate(tri):
        point = closest_point_on_triangle(anchor, *tri)
        return math.dist(point, anchor), tri, point

    error, tri, p = min(map(candidate, triangles))
    a, b, c = tri
    u, v, delta = sub(b, a), sub(c, a), sub(p, a)
    uu, uv, vv = dot(u, u), dot(u, v), dot(v, v)
    det = uu*vv - uv*uv
    if error >= 1e-5 or det <= 0:
        raise ValueError('Tallo sin apoyo en su rama')
    s = (dot(delta, u)*vv - dot(delta, v)*uv) / det
    t = (dot(delta, v)*uu - dot(delta, u)*uv) / det
    return tri, (1-s-t, s, t)


def curve(branch, inherited, seed, load):
    """Una traslación por sección. Sumar fase como coeficientes de seno y coseno."""
    points = branch['points']
    spans = [math.dist(a, b) for a, b in zip(points, points[1:])]
    radius = branch['radii'][0]
    if not 2 <= len(points) <= 64 or min(spans) <= 0 or not 0 < radius < 5:
        raise ValueError('Eje de viento inválido')
    length = sum(spans)
    order = branch['order']
    angle = phase(seed, branch['id'])
    # Flexibilidad estilizada, acotada incluso para los brotes muy delgados.
    slenderness = min(1., length/(40*radius))
    flex = (.55 + .45*slenderness) * (1 + .15*min(load/12, 1.))
    amplitude = min(.32, length*.045) if order == 1 else min(.16, length*.065)
    gain = amplitude * flex
    wave = (gain, gain*math.cos(angle), gain*math.sin(angle))
    if order == 0:
        mode = (.18, 0., 0., 0., 0., 0., 0.)
    elif order == 1:
        mode = (0., *wave, 0., 0., 0.)
    else:
        mode = (0., 0., 0., 0., *wave)
    # Los hijos muestrean la misma interpolación lineal que el tubo triangulado.
    knots = [sum(spans[:i])/length for i in range(len(points))]
    values = [add(inherited, mul(mode, t**1.65)) for t in knots]
    return knots, values


def at(knots, values, t):
    if not 0 <= t <= 1:
        raise ValueError('Nacimiento fuera de la rama')
    i = next(i for i in range(1, len(knots)) if t <= knots[i])
    f = (t-knots[i-1]) / (knots[i]-knots[i-1])
    return mix(values[i-1:i+1], (1-f, f))


def rings(mesh, branch, values):
    n = branch['sides']
    if mesh['sides'] != n or not 3 <= n <= 12:
        raise ValueError('Sección incompatible')
    if 'roots' in mesh:
        roots = mesh['roots']
        body = [v for v in values[roots['level']:] for _ in range(n)]
        if len(body) != roots['start'] or branch['order'] != 0:
            raise ValueError('Arranque de raíces incorrecto')
        return body + [ZERO]*(len(mesh['vertices'])-len(body))
    result = [v for v in values for _ in range(n)]
    if 'collar' in mesh:
        result[n:n] = [mix(values[:2], (1-t, t)) for ring in zip(*mesh['collar']['rings']) for t in ring]
    return result


def attributes(model, bark_faces, seed):
    """Dos mapas por posición exacta float32. Las costuras UV comparten movimiento."""
    branches = model['structure']['branches']
    cards = model['foliage']
    groups = model['groups']
    if (model['version'] != 'adaptive-sprigs-0.1.0' or type(seed) is not int or not 0 <= seed < 2**31
            or not 1 <= len(branches) <= 360 or not 1 <= len(groups) <= 720
            or len(cards) != 3*len(groups) or not 1 <= len(bark_faces) <= 12000):
        raise ValueError('Contrato de viento incompatible')
    load = Counter(g['parent_branch_id'] for g in groups)
    axes, curves, owners, wood, leaves = {}, {}, {}, {}, {}
    for branch, mesh in zip(branches, model['wood'], strict=True):
        key, parent, order = branch['id'], branch['parent_id'], branch['order']
        if key in axes or order not in range(5) or (order == 0 and (axes or parent is not None)):
            raise ValueError('Jerarquía de ramas inválida')
        inherited = ZERO
        if order:
            if parent not in axes or axes[parent]['order'] != order-1:
                raise ValueError('Padre ausente o desordenado')
            t = branch['parent_t']
            start = sample(axes[parent]['points'], t)[0]
            if math.dist(start, branch['points'][0]) > 1e-6:
                raise ValueError('Rama separada del padre')
            inherited = at(*curves[parent], t)
        axes[key] = branch
        curves[key] = curve(branch, inherited, seed, load[key])
        weights = rings(mesh, branch, curves[key][1])
        for vertex, coeff in zip(mesh['vertices'], weights, strict=True):
            p = xyz(vertex)
            if p in owners:
                raise ValueError('Posición ambigua en la madera')
            owners[p] = key
            wood[p] = (*coeff, 0., 0., 0., 0., 0.)

    faces = defaultdict(list)
    for face in bark_faces:
        tri = tuple(v[:3] for v in face)
        keys = {owners[p] for p in tri}
        if len(keys) != 1:
            raise ValueError('Triángulo entre ramas distintas')
        faces[keys.pop()].append(tri)
    anchors = {}
    expected = {}
    for group in groups:
        key, parent = group['id'], group['parent_branch_id']
        p = xyz(group['anchor_m'])
        tri, weights = support(p, faces[parent])
        anchors[key] = p, mix([wood[v][:7] for v in tri], weights)
        for i in range(3):
            expected[key, i] = parent
    for card in cards:
        key, plane = card['source_support_id'], card['plane']
        if (expected.pop((key, plane), None) != card['source_branch_id']
                or len(card['vertices']) not in (4, 6)):
            raise ValueError('Lámina sin grupo o repetida')
        pivot, coeff = anchors[key]
        angle = phase(seed, f'{key}:{plane}')
        for vertex, (_, v) in zip(card['vertices'], card['uv'], strict=True):
            p = xyz(vertex)
            if p in leaves:
                raise ValueError('Posición ambigua en el follaje')
            # El signo bajo el tallo importa. Al interpolar en root_uv debe dar cero.
            distance = (v-card['root_uv'][1])/.242
            leaves[p] = (*coeff, angle, *sub(p, pivot), distance)
    return wood, leaves
