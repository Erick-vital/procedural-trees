"""Comprobar los atributos binarios de viento con las UV y caras exportadas."""
import math
import struct

from .oak_foliage_evaluation import barycentric_uv
from .oak_wind import mix, xyz
from .surface_evaluation import point_triangle_distance


def read_channels(path):
    with path.open('rb') as stream:
        if stream.read(4) != b'OW01':
            raise ValueError('Formato de viento desconocido')
        tables = []
        for _ in range(2):
            count, = struct.unpack('<I', stream.read(4))
            if not 1 <= count <= 20000:
                raise ValueError('Demasiados atributos')
            table = {}
            for _ in range(count):
                row = struct.unpack('<15f', stream.read(60))
                if not all(map(math.isfinite, row)) or row[:3] in table:
                    raise ValueError('Atributo no finito o repetido')
                table[row[:3]] = row[3:]
            tables.append(table)
        if stream.read(1):
            raise ValueError('Datos adicionales de viento')
        return tables


def audit(path, model, rows):
    wood, leaves = read_channels(path)
    for table, key in zip((wood, leaves), ('Painted_Bark', 'Painted_Foliage')):
        if set(table) != {v[:3] for tri in rows[key] for v in tri}:
            raise ValueError('Los atributos no cubren el GLB')
    trunk = model['wood'][0]
    roots = (trunk['vertices'][trunk['roots']['start']:] if 'roots' in trunk
             else trunk['vertices'][:trunk['sides']])
    if not roots or any(any(wood[xyz(p)]) for p in roots):
        raise ValueError('Movimiento de raíces')
    # En el shader la madera se desplaza linealmente con los siete coeficientes.
    # Probar cada eje por separado sobre el triángulo exportado de apoyo.
    faces = {}
    for face in rows['Painted_Bark']:
        tri = tuple(v[:3] for v in face)
        for vertex in tri:
            faces.setdefault(vertex, []).append(tri)
    parents = {}
    for branch, mesh in zip(model['structure']['branches'], model['wood'], strict=True):
        parents[branch['id']] = {t for v in mesh['vertices'] for t in faces[xyz(v)]}
    contacts = {}
    for group in model['groups']:
        p = xyz(group['anchor_m'])
        nearby = parents[group['parent_branch_id']]
        contacts[group['id']] = min(nearby, key=lambda tri: point_triangle_distance(p, *tri))

    corners = {v[:3]: v for tri in rows['Painted_Foliage'] for v in tri}
    max_error = max_arm = max_wave = 0.
    checked = 0
    for card in model['foliage']:
        u, v = card['root_uv']
        vertices = [corners[xyz(p)] for p in card['vertices']]
        tri = contacts[card['source_support_id']]
        hits = 0
        for face in card['polygons']:
            points = [vertices[i] for i in face]
            weights = barycentric_uv((u, 1-v), points)
            if not weights:
                continue
            hits += 1
            data = [leaves[p[:3]] for p in points]
            if len({d[7] for d in data}) != 1:
                raise ValueError('Fase variable en el tallo')
            coeff = mix(data, weights)
            max_arm = max(max_arm, math.hypot(*coeff[8:11]))
            max_wave = max(max_wave, abs(coeff[11]))
            root = mix(points, weights)[:3]
            for i in range(7):
                def move(p, values):
                    return p[0]+values[i], p[1], p[2]
                error = point_triangle_distance(move(root, coeff), *(move(p, wood[p]) for p in tri))
                max_error = max(max_error, error)
        if not hits:
            raise ValueError('Tallo fuera de la ramilla')
        checked += 1
    if max(max_error, max_arm, max_wave) >= 1e-5:
        raise ValueError('Pérdida del contacto durante la flexión')
    return dict(cards=checked, fixed_roots=len(roots), max_basis_distance_m=max_error,
                max_pivot_residual_m=max_arm, max_wave_residual=max_wave)
