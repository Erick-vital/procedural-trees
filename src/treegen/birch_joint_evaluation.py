"""Integridad del pie y reserva de solape de las ramas del abedul."""
from collections import Counter
import math

from .oak_wind import xyz
from .surface_evaluation import point_triangle_distance


def geometry(data):
    trunk = data['wood'][0]
    edges = Counter((a,b) for f in trunk['polygons'] for a,b in zip(f,f[1:]+f[:1]))
    if (any(count != 1 or edges[b,a] != 1 for (a,b),count in edges.items())
            or len(trunk['vertices'])-len(edges)//2+len(trunk['polygons']) != 2):
        raise ValueError('Tronco sin cierre orientado')
    if 'roots' in trunk:
        roots = trunk['roots']
        above, ground = trunk['vertices'][:roots['base']], trunk['vertices'][roots['base']:]
        width = roots['width']+1
        footprint = ground
    else:
        width = trunk['sides']
        ground, above = trunk['vertices'][:width], trunk['vertices'][width:]
        footprint = [v for m in data['wood'][1:5] for v in m['vertices']]
    if len(ground) != width or any(p[2] != 0 for p in ground) or min(p[2] for p in above) <= 0:
        raise ValueError('El pie no coincide con el plano de suelo')
    origin = {}
    clearance = []
    for branch,body in zip(data['structure']['branches'],data['wood'],strict=True):
        origin[branch['id']] = body
        if not branch['parent_id'] or branch['role'] == 'root':
            continue
        # El centro de arranque permanece en el eje del padre. Incluso la
        # esfera que contiene el anillo inicial debe caber en la madera.
        host = origin[branch['parent_id']]
        p = branch['points_m'][0]
        radius = max(math.dist(p,v) for v in body['vertices'][:branch['sides']])
        nearest = min(point_triangle_distance(p,*(host['vertices'][i] for i in f)) for f in host['polygons'])
        clearance.append(nearest-radius)
    if len(clearance) != 126 or min(clearance) < .0001:
        raise ValueError('Un arranque queda expuesto')
    return dict(shared_trunk_edges=len(edges)//2, ground_vertices=len(ground),
                reach_m=max(math.hypot(x,y) for x,y,_ in footprint), hidden_rims=len(clearance),
                min_clearance_m=min(clearance), main_collars=sum('neck_t' in m for m in data['wood']))


def exported_foot(rows, mesh):
    points = {xyz(p) for p in mesh['vertices']}
    edges = Counter()
    for face in rows['Painted_Bark']:
        tri = [p[:3] for p in face]
        if all(p in points for p in tri):
            edges.update(tuple(sorted((a,b))) for a,b in zip(tri,tri[1:]+tri[:1]))
    if not edges or set(edges.values()) != {2} or len(edges)*2 != 3*len(mesh['polygons']):
        raise ValueError('Tronco abierto en el GLB')
    return len(edges)
