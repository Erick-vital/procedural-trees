"""Ensanchamiento local de las ramas principales sin desplazar sus extremos."""
import math
from .branch_structure import add, sub, mul, dot
from .oak_growth import unit, cross

VERSIONS = {'3.12.0': '3.9.0', '3.13.0': '3.10.0', '3.14.0': '3.11.0'}


def _exit(start, delta, trunk):
    """Primera intersección del eje con los costados de la malla del tronco."""
    hits = []
    for face, smooth in zip(trunk['polygons'], trunk['smooth']):
        if not smooth:
            continue
        a, b, c, d = (trunk['vertices'][i] for i in face)
        for end, tip in ((b,c), (c,d)):
            x, y = sub(end,a), sub(tip,a)
            p = cross(delta,y)
            det = dot(x,p)
            if abs(det) < 1e-10:
                continue
            offset = sub(start,a)
            q = cross(offset,x)
            u, v = dot(offset,p)/det, dot(delta,q)/det
            t = dot(y,q)/det
            if u >= -1e-7 and v >= -1e-7 and u+v <= 1.0000001 and 0 < t < 1:
                hits.append(t)
    return min(hits, default=None)


def _mix(a, b, t):
    return list(add(a, mul(sub(b,a),t)))


def _flare(vertical):
    return .15 + .14*vertical**2 + .23*max(0,-vertical)


def _insert(branch, mesh, trunk):
    start, end = branch['points'][:2]
    delta = sub(end,start)
    ratio = branch['radii'][0]/math.dist(start,end)
    hit = _exit(start, delta, trunk)
    if hit is None or hit < .12 or hit > .85 or abs(unit(delta)[2]) > .85:
        return False
    n = branch['sides']
    # Dos anillos dentro del primer tramo. El primero nace junto a la corteza;
    # el segundo devuelve la sección a su diámetro original de forma gradual.
    radial = unit((delta[0],delta[1],0))
    extra = {'vertices': [], 'uv': [], 'colors': []}
    times = []
    for j in range(n):
        offset = sub(_mix(mesh['vertices'][j],mesh['vertices'][n+j],hit),add(start,mul(delta,hit)))
        vertical = unit(offset)[2]
        flare = _flare(vertical)
        # Inclinar cada sección hacia la tangente del tronco. El lado inferior
        # de una rama ascendente toca la madera antes que el superior.
        shift = -(1+flare)*dot(offset,radial)/dot(delta,radial)
        root = max(.07,min(.81,hit+max(-.65*ratio,min(.55*ratio,shift))-.12*ratio))
        neck = min(.94,root+1.02*ratio)
        times.append((root,neck))
    for ring, strength in enumerate((1.,.21)):
        for j, pair in enumerate(times):
            t = pair[ring]
            center = add(start,mul(delta,t))
            for key in extra:
                value = _mix(mesh[key][j],mesh[key][n+j],t)
                if key == 'vertices':
                    offset = sub(value,center)
                    vertical = unit(offset)[2]
                    flare = _flare(vertical)
                    value = list(add(center,mul(offset,1+strength*flare)))
                extra[key].append(value)
    for key, values in extra.items():
        mesh[key][n:n] = values
    faces = [[i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j]
             for i in range(3) for j in range(n)]
    mesh['polygons'] = faces + [[j+2*n for j in face] for face in mesh['polygons'][n:]]
    mesh['smooth'][:0] = [True]*(2*n)
    mesh['collar'] = dict(exit=hit, rings=times)
    return True


def apply(result, meshes):
    branches, ledger = result['wood'], result['ledger']
    trunk = next(m for b,m in zip(branches,meshes) if b['id']=='trunk')
    room = min(6999-ledger['tree_projected_triangles'],
               ledger.get('family_wood_upper_bound',6999)-ledger['tree_wood_triangles'])
    added, ids = 0, []
    for branch, mesh in zip(branches,meshes):
        if branch['parent_id'] != 'trunk' or not branch['id'].startswith('p:'):
            continue
        cost = 4*branch['sides']
        if cost > room-added:
            continue
        start, end = branch['points'][:2]
        protected = math.dist(start,end)+2*branch['radii'][0]
        anchors = [g['anchor_m'] for g in result['groups'] if g['parent_branch_id']==branch['id']]
        anchors.extend(b['points'][0] for b in branches if b['parent_id']==branch['id'])
        if any(math.dist(start,p) <= protected for p in anchors):
            continue
        if _insert(branch,mesh,trunk):
            ids.append(branch['id'])
            added += cost
    ledger['collar_branches'] = ids
    ledger['collar_triangles'] = added
    ledger['tree_projected_triangles'] += added
    ledger['tree_wood_triangles'] += added
