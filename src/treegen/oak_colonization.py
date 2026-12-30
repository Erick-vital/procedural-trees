"""Colonización de copa sobre la topología presupuestada de O5."""
import copy
import math
from .branch_structure import add, sub, mul, length
from .oak_growth import sample, unit
from .oak_growth_joins import fit_root_rings
from .seeds import derive_seed

VERSION = 'oak-colonization-0.1.0'
COUNT = 512


def attractors(seed, height, shape):
    """Muestreo de una envolvente elíptica con lóbulos compartidos por altura."""
    def draw(i, key):
        return derive_seed(seed, f'{VERSION}:{i}:{key}') / 2147483647

    phase = math.tau * draw(0, 'phase')
    for i in range(COUNT):
        u = draw(i, 'height')
        angle = math.tau * draw(i, 'yaw')
        # Espesor mayor en el tercio medio. Los lóbulos no siguen los brazos.
        dome = (1 - (2*u - 1)**2) ** shape['roundness']
        lobes = .62*math.cos(3*angle + phase) + .38*math.sin(5*angle - phase)
        radius = (.32 + .43*dome) * math.sqrt(.23 + .77*draw(i, 'radius'))
        radius *= 1 + shape['asymmetry']*lobes
        yield (height*(radius*shape['width']*math.cos(angle) + u*shape['lean']),
               height*radius*shape['depth']*math.sin(angle), height*(.34 + .66*u))


def advance(a, b, tip, votes, shape, height):
    # Conservar cotas verticales de la madera y no plegar una rama sobre sí misma.
    dx, dy, _ = sub(b, a)
    span = math.hypot(dx, dy)
    if span < 1e-8:
        return (tip[0], tip[1], b[2])
    x = dx*shape['width'] + shape['lean']*(b[2]-a[2])
    y = dy*shape['depth']
    if votes:
        mean = mul(tuple(map(sum, zip(*votes))), 1/len(votes))
        x += span * shape['pull'] * mean[0]
        y += span * shape['pull'] * mean[1]
    # Curvar la parte alta gradualmente hacia la cima desplazada.
    top = max(0., b[2]/height - .73)
    bend = shape['roundness']*top*span/height
    x -= bend*(tip[0] - height*shape['lean'])
    y -= bend*tip[1]
    scale = min(1.16*span, max(.86*span, math.hypot(x, y))) / max(1e-9, math.hypot(x, y))
    return (tip[0]+scale*x, tip[1]+scale*y, b[2])


def colonize(structure, shape):
    """Crecer por órdenes, asignando cada punto libre a una única punta activa."""
    h = structure['preset']['height_m']
    cloud = list(attractors(structure['seed'], h, shape))
    branches = structure['branches']
    first = shape['first_order']
    protected = {b['id']: copy.deepcopy(b) for b in branches if b['order'] < first}
    index = {b['id']: b for b in branches}
    stats = dict(version=VERSION, controls=dict(shape), points=COUNT, steps=0, guided=0)
    if len(branches) > 512 or any(len(b['points']) > 32 for b in branches):
        raise ValueError('Topología fuera del límite de colonización')
    occupied = [q for b in protected.values() for q in b['points']]
    for order in range(first, 5):
        paths = {}
        for b in branches:
            if b['order'] != order:
                continue
            paths[b['id']] = b['points']
            parent = index[b['parent_id']]
            root, _ = sample(parent['points'], b['parent_t'])
            b['points'] = [root]
            occupied.append(root)
        for step in range(1, max(map(len, paths.values()), default=1)):
            tips = {k: index[k]['points'][-1] for k, path in paths.items() if step < len(path)}
            votes = {k: [] for k in tips}
            remaining = []
            for point in cloud:
                if any(math.dist(point, q) < .085*h for q in occupied):
                    continue
                remaining.append(point)
                distance, owner = min((math.dist(point, q), k) for k, q in tips.items())
                if distance < .36*h:
                    votes[owner].append(unit(sub(point, tips[owner])))
            cloud = remaining
            occupied = []
            for key, tip in tips.items():
                a, b = paths[key][step-1:step+1]
                q = advance(a, b, tip, votes[key], shape, h)
                index[key]['points'].append(q)
                occupied.append(q)
                stats['steps'] += 1
                stats['guided'] += bool(votes[key])
    stats['consumed'] = COUNT - sum(all(math.dist(p, q) >= .085*h for q in occupied) for p in cloud)
    fit_root_rings(branches)
    for b in branches:
        if b['id'] in protected:
            b.update(protected[b['id']])
    structure['colonization'] = stats
