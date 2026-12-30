"""Geometría común de ramillas pintadas y estudio de rama aislada."""
import math

from .branch_structure import add, mul, sub
from .oak_adaptive import sky
from .oak_growth import cross, frame, sample, unit
from .seeds import derive_seed

VERSION = '0.1.0'
ATLAS = 'assets/roble-detalle/v0.1.0'
UP = (0., 0., 1.)


def fold_budget(wood, count, *, limit=12000):
    """Reservar primero la madera y tres láminas completas por grupo."""
    if type(wood) is not int or type(count) is not int or wood <= 0 or not 1 <= count <= 1000:
        raise ValueError('Presupuesto de detalle inválido')
    base = wood + 6 * count
    if type(limit) is not int or limit not in (6999, 12000):
        raise ValueError('Límite de ramillas no admitido')
    if base > limit or (limit == 12000 and base < 10000):
        raise ValueError('Referencia fuera del presupuesto de ramillas')
    return min(count, (limit - base) // 2)


def distribution(groups, wood, height, *, limit=12000):
    """Priorizar el pliegue en ramillas expuestas con longitud suficiente."""
    count = fold_budget(wood, len(groups), limit=limit)
    cloud = [g['center_m'] for g in groups]
    light = {g['id']: sky(g['anchor_m'], cloud, height)[1] for g in groups}
    if len(light) != len(groups):
        raise ValueError('Identificadores repetidos')
    def priority(g):
        score = (.4 + light[g['id']]) * max(g['size_m'])
        if limit == 6999:
            # Con pocos pliegues, favorecer extremos y contornos laterales.
            x, y, _ = g['anchor_m']
            score *= .6 + .5*g['parent_t'] + math.hypot(x, y)/height
        return -score, g['id']

    order = sorted(groups, key=priority)
    return light, {g['id'] for g in order[:count]}


def panel(anchor, axis, width, size, tile, root, exposure, bend, diagonal=0.):
    """El origen del tallo cae en la madera aun si la pintura es asimétrica."""
    if (not 0 <= tile < 16 or not 0 < size < 20 or not 0 <= exposure <= 1
            or not 0 <= bend < math.pi/2 or not 0 <= diagonal < math.pi/2 or (bend and diagonal)):
        raise ValueError('Parámetros de lámina inválidos')
    x, y = root
    u0, v0 = (x + .5) / 1254, 1 - (y + .5) / 1254
    col, row = tile % 4, tile // 4
    left, bottom = col / 4 + .004, 1 - (row + 1) / 4 + .004
    span = .242
    if not (left < u0 < left + span and bottom < v0 < bottom + .035):
        raise ValueError('Tallo fuera de su celda')
    normal = unit(cross(width, axis))
    # La parte distal se inclina hacia abajo sin estirar la textura.
    angle = math.copysign(bend, -normal[2])
    tip = add(mul(axis, math.cos(angle)), mul(normal, math.sin(angle)))
    vertices, uv, faces, colors = [], [], [], []
    levels = (0., .54, 1.) if bend else (0., 1.)
    for t in levels:
        v = bottom + t * span
        distal = max(0., t - .54) if bend else 0.
        delta = add(mul(axis, (v - v0) / span - distal), mul(tip, distal))
        strength = .56 + .26 * exposure + .18 * t
        tint = (strength * (.62 + .11*t), .65 * strength, strength * (.91 - .15*t))
        for u in (left, left + span):
            vertices.append(add(anchor, mul(add(delta, mul(width, (u-u0) / span)), size)))
            uv.append((u, v))
            colors.append([round(min(1., c)*65535)/65535 for c in tint] + [1.])
        i = len(vertices) - 4
        if i >= 0:
            faces.extend([[i, i+1, i+3], [i, i+3, i+2]])
    if diagonal:
        # Giro rígido de la esquina superior izquierda alrededor de la
        # diagonal 0–3. La primera cara contiene el tallo y queda intacta.
        hinge = unit(sub(vertices[3], vertices[0]))
        middle = mul(add(vertices[0], vertices[3]), .5)
        arm = sub(vertices[2], middle)
        rotation = math.copysign(diagonal, -normal[2])
        vertices[2] = add(middle, add(mul(arm, math.cos(rotation)), mul(cross(hinge, arm), math.sin(rotation))))
    return dict(vertices=vertices, polygons=faces, uv=uv, colors=colors, tile=tile,
                root_uv=[u0, v0], smooth=[bool(bend or diagonal)]*len(faces))


def sprig(group, parent, tiles, seed, exposure, occupied, *, curved, folded, scale=1., optimized=False):
    """Separar brotes vecinos alrededor de la tangente de la rama."""
    key, anchor = group['id'], group['anchor_m']
    _, tangent = sample(parent['points'], group['parent_t'])
    a, b = frame(tangent)

    def draw(label):
        return derive_seed(seed, f'detail-{VERSION}:{key}:{label}') / 2147483647

    phase = math.tau * draw('phase')
    length = max(group['size_m']) ** .7 * .80 * scale
    length *= {'grande': 1.10, 'media': 1., 'fina': .83}[group['tier']]
    nearby = [p for p in occupied if math.dist(p, anchor) < 2.4 * length]

    def direction(angle, forward):
        radial = add(mul(a, math.cos(angle)), mul(b, math.sin(angle)))
        return unit(add(add(radial, mul(tangent, forward)), mul(UP, .21 + .16*exposure)))

    def score(angle):
        axis = direction(angle, .55)
        end = add(anchor, mul(axis, length*.78))
        gap = min((math.dist(end, p) / length for p in nearby), default=1.)
        return min(gap, 1.) + .16 * axis[2]

    phase = max((phase + i * math.tau/9 for i in range(9)), key=score)
    for i, offset in enumerate((0., 1.12, -1.31)):
        axis = direction(phase + offset, (.68, .18, -.21)[i] + .36*draw(f'angle{i}'))
        side, up = frame(axis)
        roll = (i-1)*.89 + .7*(draw(f'roll{i}')-.5)
        width = unit(add(mul(side, math.cos(roll)), mul(up, math.sin(roll))))
        size = length * (1., .83, .71)[i] * (.93 + .14*draw(f'size{i}'))
        # B domina el cuerpo, A abre los extremos y C cierra la cara interior.
        if optimized and i == 1 and exposure < .45 and group['tier'] != 'fina':
            row = 3
        elif i == 2 and (exposure < (.72 if optimized else .42) or group['tier'] == 'grande'):
            row = 3
        elif i == 0 and (group['tier'] == 'fina' or group['parent_t'] > .76):
            row = 0
        else:
            row = 1 if exposure + .36*axis[2] > .57 else 2
        if optimized:
            # Conservar la escala de los brotes finos y llenar detrás de las puntas.
            size *= (.81, .98, 1.08, 1.20)[row]
        else:
            size *= (.88, .98, 1.04, 1.13)[row]
        occupied.append(add(anchor, mul(axis, size*.78)))
        tile = row * 4 + (int(draw('column')*4) + i) % 4
        bend = math.radians(20 + 16*draw('bend')) if curved and folded and i == 0 else 0.
        diagonal = math.radians(15 + 10*draw(f'diagonal{i}')) if curved and not bend else 0.
        card = panel(anchor, axis, width, size, tile, tiles[tile]['root_px'], exposure, bend, diagonal)
        yield dict(card, source_support_id=key, plane=i, source_branch_id=parent['id'])


def study(model, atlas, seed, branch_id='p:5/1'):
    branches = model['structure']['branches']
    if (atlas['version'] != VERSION or len(atlas['tiles']) != 16 or atlas['size_px'] != [1254, 1254]
            or type(seed) is not int or not 0 <= seed < 2**31 or not 1 <= len(branches) <= 1024):
        raise ValueError('Atlas, semilla o estructura inválidos')
    index = {b['id']: b for b in branches}
    if branch_id not in index or index[branch_id]['order'] != 2:
        raise ValueError('Se requiere una rama de segundo orden')
    ids = {branch_id}
    for b in sorted(branches, key=lambda b: b['order']):
        if b['parent_id'] in ids:
            ids.add(b['id'])
    wood = [m for b, m in zip(branches, model['wood'], strict=True) if b['id'] in ids]
    groups = [g for g in model['groups'] if g['parent_branch_id'] in ids]
    old = [c for c in model['foliage'] if c['source_branch_id'] in ids]
    if not 1 <= len(groups) <= 100 or len(old) != 3*len(groups):
        raise ValueError('Cantidad de ramillas fuera del ensayo')
    height = max(p[2] for b in branches for p in b['points'])
    wood_count = model['ledger']['tree_wood_triangles']
    light, folded = distribution(model['groups'], wood_count, height)
    variants = {'actual': old}
    for variant in ('plana', 'curva'):
        occupied = []
        variants[variant] = [card for g in groups for card in sprig(
            g, index[g['parent_branch_id']], atlas['tiles'], seed, light[g['id']],
            occupied, curved=variant == 'curva', folded=g['id'] in folded)]
    return dict(version=VERSION, seed=seed, branch=branch_id, wood=wood, groups=groups,
                variants=variants, projected_triangles=wood_count + 6*len(model['groups']) + 2*len(folded))
