"""LOD de ramillas del maduro D. Toda decisión se toma en el espacio del maestro."""
from collections import defaultdict
from itertools import accumulate
import math

from .bark_study import paint
from .branch_structure import add, sub, dot, mul
from .oak_adaptive import attach, count_triangles
from .oak_growth import sample
from .oak_growth_joins import fit_root_rings

VERSION = 'oak-lod-0.1.0'
LIMITS = (12000, 6999, 3500, 1200)
DISTANCES = (15, 35, 65, 120)


def priority(groups, cards):
    """Muestreo progresivo del volumen. Favorecer ramillas grandes y aisladas."""
    centers, sizes = {}, {}
    for group in groups:
        key = group['id']
        points = [p for card in cards[key] for p in card['vertices']]
        centers[key] = tuple(sum(axis)/len(points) for axis in zip(*points))
        sizes[key] = sum(math.dist(card['vertices'][0], card['vertices'][1])**2 for card in cards[key])
    spacing = {key: math.dist(p, (0, 0, 7)) for key, p in centers.items()}
    order = []
    while spacing:
        key = max(spacing, key=lambda k: (spacing[k]+.18)*sizes[k]**.46)
        order.append(key)
        del spacing[key]
        for k in spacing:
            spacing[k] = min(spacing[k], math.dist(centers[k], centers[key]))
    return order, centers, sizes


def knots(branch, count):
    """Añadir primero el anillo de mayor error de eje o de radio."""
    points, radii = branch['points'], branch['radii']
    distances = [0., *accumulate(math.dist(a,b) for a,b in zip(points, points[1:]))]
    if not 2 <= len(points) <= 32 or min(b-a for a,b in zip(distances, distances[1:])) < 1e-6:
        raise ValueError('Eje inválido')
    selected = [0, len(points)-1]
    while len(selected) < count:
        candidates = []
        for i, j in zip(selected, selected[1:]):
            for k in range(i+1, j):
                t = (distances[k]-distances[i])/(distances[j]-distances[i])
                axis = add(points[i], mul(sub(points[j], points[i]), t))
                error = math.dist(points[k], axis) + abs(radii[k]-radii[i]*(1-t)-radii[j]*t)
                candidates.append((error, k))
        if not candidates:
            break
        selected.append(max(candidates)[1])
        selected.sort()
    return selected


def topology(model, level, order):
    branches = model['structure']['branches']
    index = {b['id']:b for b in branches}
    groups = {g['id']:g for g in model['groups']}
    # Coste inicial de tronco y primarias. Cada eje adicional necesita, como
    # mínimo, dos secciones triangulares y la tapa distal (7 triángulos).
    layout = {}
    budget = LIMITS[level]
    for branch, mesh in zip(branches, model['wood'], strict=True):
        if branch['order'] > 1:
            continue
        if level == 1:
            budget -= count_triangles([mesh])
            layout[branch['id']] = None
        else:
            n, rings = (((6, 7), (5, 5)) if branch['order'] == 0 else
                        ((5, 5), (3, 3)))[level-2]
            layout[branch['id']] = [n, rings]
            budget -= 2*n*(rings-1)+(n-2)*(2 if branch['order'] == 0 else 1)
    kept = []
    pool = list(order)
    while pool:
        # A gran distancia, reutilizar ejes ya visibles tras cubrir los extremos.
        # Reservar la segunda mitad del presupuesto a densidad en esas masas.
        key = pool[0]
        if level == 3 and len(kept) >= 32:
            key = next((k for k in pool[:70] if groups[k]['parent_branch_id'] in layout), key)
        pool.remove(key)
        missing = []
        parent = groups[key]['parent_branch_id']
        while parent not in layout:
            missing.append(parent)
            parent = index[parent]['parent_id']
        cost = 6 + 7*len(missing)
        if cost > budget or len(kept) >= (0, 510, 244, 112)[level]:
            break
        budget -= cost
        kept.append(key)
        for name in missing:
            layout[name] = [3, 2]

    # Repartir el resto entre curvatura y grosor sin recortar las puntas.
    deviations = {}
    while budget >= 3:
        choices = []
        for key, size in layout.items():
            if size is None or index[key]['order'] < 2:
                continue
            n, rings = size
            branch = index[key]
            points = branch['points']
            if rings < len(points) and budget >= 2*n:
                if (key, rings) not in deviations:
                    reduced = [points[j] for j in knots(branch, rings)]
                    deviations[key, rings] = max(math.dist(sample(points, t)[0], sample(reduced, t)[0])
                                                  for t in (.25,.5,.75))
                choices.append((deviations[key, rings], key, 1, 2*n))
            if n < branch['sides'] and budget >= 2*rings-1:
                choices.append((branch['radii'][0]/(n-2), key, 0, 2*rings-1))
        if not choices:
            break
        _, key, axis, cost = max(choices)
        layout[key][axis] += 1
        budget -= cost
    return layout, kept


def scaffold(model, layout, seed):
    branches, meshes, axes = [], [], {}
    for source, mesh in zip(model['structure']['branches'], model['wood'], strict=True):
        key = source['id']
        if key not in layout:
            continue
        branch = dict(source)
        if layout[key]:
            n, rings = layout[key]
            ids = knots(source, rings)
            points = [source['points'][i] for i in ids]
            radii = [source['radii'][i] for i in ids]
            if source['order'] > 0:
                parent = axes[source['parent_id']]
                points[0] = sample(parent['points'], source['parent_t'])[0]
            else:
                radii[0] *= 1.4
            branch.update(points=points, radii=radii, sides=n)
        axes[key] = branch
        branches.append(branch)
        meshes.append(mesh)
    # El encaje solo afecta al nacimiento. Los radios distales siguen siendo
    # los del maestro incluso si el padre ahora tiene tres lados.
    fitted = [dict(b, parent_id=b['parent_id'] if layout[b['id']] else None) for b in branches]
    fit_root_rings(fitted)
    for i, (b, fitted_branch) in enumerate(zip(branches, fitted)):
        if layout[b['id']]:
            b['radii'][0] = fitted_branch['radii'][0]
            meshes[i] = paint(b, seed)
    return branches, meshes


def panel(source, origin, pivot, factor):
    """Colapsar el pliegue conservando la punta y la raíz UV."""
    values = {}
    for field in ('vertices', 'colors', 'uv'):
        a, b, c, d, *rest = source[field]
        if rest:
            # Conservar la punta doblada y recentrar el tallo en su UV.
            c, d = rest
            if field == 'vertices':
                t = (source['root_uv'][1]-source['uv'][0][1])/.242
                delta = mul(sub(sub(source['vertices'][2], a), mul(sub(c,a), .54)), t/.54)
                a,b,c,d = (add(v, delta) for v in (a,b,c,d))
        values[field] = [a,b,c,d]
    offsets = [sub(p, origin) for p in values['vertices']]
    for v in offsets:
        if v[2] < 0:
            factor = min(factor, (pivot[2]-.01)/-v[2])
        elif v[2] > 0:
            factor = min(factor, (14.28-pivot[2])/v[2])
    if factor <= 0:
        raise ValueError('Lámina fuera del volumen')
    values['vertices'] = [add(pivot, mul(v, factor)) for v in offsets]
    return dict(source, **values, polygons=[[0,1,3],[0,3,2]], smooth=[True, True], lod_scale=factor)


def derive(model, seed):
    groups = model['groups']
    if (type(seed) is not int or not 0 <= seed < 2147483647
            or model['version'] != 'adaptive-sprigs-0.1.0' or not 1 <= len(groups) <= 720
            or len(model['foliage']) != 3*len(groups) or not 1 <= len(model['wood']) <= 360
            or model['structure']['preset']['stage'] != 'maduro'
            or not 10000 <= count_triangles(model['wood']+model['foliage']) <= LIMITS[0]):
        raise ValueError('Se requiere el maestro D maduro')
    axes = {}
    for branch, mesh in zip(model['structure']['branches'], model['wood'], strict=True):
        key, order, parent = branch['id'], branch['order'], branch['parent_id']
        if (key in axes or type(order) is not int or order not in range(5)
                or (not order and (axes or parent is not None))
                or (order and axes.get(parent) != order-1)
                or not 2 <= len(branch['points']) <= 32 or not 3 <= branch['sides'] <= 12
                or len(mesh['vertices']) > 1024):
            raise ValueError('Jerarquía de madera inválida')
        axes[key] = order
    if any(axes.get(g['parent_branch_id'], -1) < 2 or not 0 <= g['parent_t'] <= 1 for g in groups):
        raise ValueError('Soporte fuera del eje secundario')
    cards = defaultdict(list)
    for card in model['foliage']:
        cards[card['source_support_id']].append(card)
    if (len({g['id'] for g in groups}) != len(groups)
            or any({(c['plane'], c['source_branch_id']) for c in cards[g['id']]}
                   != {(i, g['parent_branch_id']) for i in range(3)} for g in groups)):
        raise ValueError('Grupos incompletos')
    order, centers, sizes = priority(groups, cards)
    candidates = order
    for level in range(1, 4):
        layout, kept = topology(model, level, candidates)
        candidates = kept
        branches, wood = scaffold(model, layout, seed)
        index = {b['id']:(b,m) for b,m in zip(branches,wood)}
        if len(kept) < 40:
            raise ValueError('Copa insuficiente')
        area = {k:sizes[k] for k in kept}
        for k in (k for k in order if k not in area):
            near = min(kept, key=lambda j: math.dist(centers[k], centers[j]))
            area[near] += sizes[k]
        anchors, leaves = [], []
        mean = math.sqrt(sum(sizes.values())/sum(sizes[k] for k in kept))
        for group in groups:
            key = group['id']
            if key not in area:
                continue
            branch, mesh = index[group['parent_branch_id']]
            start = group['anchor_m']
            pivot = attach(branch, mesh, group['parent_t'], sub(group['center_m'], start))
            anchors.append(dict(group, anchor_m=pivot))
            local = math.sqrt(area[key]/sizes[key])
            factor = min((0.,1.17,1.28,1.43)[level], 1 + (0., 1., .42, .45)[level]*(.65*mean+.35*local-1))
            leaves.extend(panel(c, start, pivot, factor) for c in cards[key])
        total = count_triangles(wood+leaves)
        if total > LIMITS[level]:
            raise ValueError('Desbordamiento del LOD')
        yield dict(version=model['version'], structure=dict(branches=branches), wood=wood,
                   groups=anchors, foliage=leaves, level=level, triangles=total)
