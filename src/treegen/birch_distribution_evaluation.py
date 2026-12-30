"""Comprobar geometría, pintura y anclajes de A1 en los GLB."""
from collections import Counter
import math
import struct

from .oak_crossed_evaluation import channels, validate_wood_faces
from .oak_foliage_evaluation import barycentric_uv
from .pine import point_on


def f32(x):
    return struct.unpack('<f', struct.pack('<f', x))[0]


def anchors(rows, groups, supports, atlas, image):
    """Reconstruir el pie de cada tallo a partir de las UV del GLB."""
    leaves = Counter(rows)
    errors, alpha = [], []
    for group in groups:
        support = supports[group['support_id']]
        if support['wood_optimization']['retained_rings'] != list(range(len(support['points_m']))):
            raise ValueError('La comprobación axial requiere todos los anillos en esta rama')
        if not 0 < group["anchor_t"] < 1:
            raise ValueError("Anclaje fuera del soporte")
        x, y, z = point_on(support, group['anchor_t'])
        ax, ay = atlas['regions'][group['atlas_variant']]['anchor']
        alpha.append(image.getpixel((int(ax), int(ay)))[3])
        root = ax/image.width, ay/image.height
        corners = [(f32(i), f32(k), f32(-j), f32(u), f32(1-f32(v)))
                   for (i,j,k), (u,v) in zip(group['vertices'], group['uv'], strict=True)]
        for plane in range(3):
            hits = []
            for face in group['polygons'][2*plane:2*plane+2]:
                tri = tuple(sorted(corners[i] for i in face))
                if not leaves[tri]:
                    raise ValueError('Falta un triángulo o cambió la UV')
                leaves[tri] -= 1
                weights = barycentric_uv(root, tri)
                if weights:
                    p = [sum(w*v[i] for w,v in zip(weights, tri)) for i in range(3)]
                    hits.append(math.dist(p, (x,z,-y)))
            if not hits:
                raise ValueError('Tallo fuera de la lámina')
            errors.append(max(hits))
    if +leaves or len(errors) != 66 or max(errors) > 1e-6 or min(alpha) < 128:
        raise ValueError('Error de contacto o de cobertura alfa')
    return dict(stems=len(errors), max_axis_error_m=max(errors), min_alpha=min(alpha))


def inspect_materials(path, wood, resources):
    doc, rows, normals, images = channels(path)
    if len(doc['materials']) != 2 or len(images) != 2 or set(rows) != {'Painted_Bark', 'Painted_Foliage'}:
        raise ValueError('Materiales o texturas incorrectos')
    for mat in doc['materials']:
        leaf = mat['name'] == 'Painted_Foliage'
        tex = mat['pbrMetallicRoughness']['baseColorTexture']['index']
        if (not mat['doubleSided'] or mat.get('alphaMode', 'OPAQUE') != ('MASK' if leaf else 'OPAQUE')
                or mat.get('alphaCutoff', .5) != .5
                or images[doc['textures'][tex]['source']] != resources['foliage' if leaf else 'bark']['sha256']):
            raise ValueError('Pintura o recorte alterados')
    validate_wood_faces(rows['Painted_Bark'], [(b['mesh'], 0, b['uv']) for b in wood])
    return rows, normals


def inspect(path, wood, groups, resources, atlas, image):
    rows, normals = inspect_materials(path, wood, resources)
    check = anchors(rows['Painted_Foliage'], groups, {b['id']: b for b in wood}, atlas, image)
    triangles = {k:len(v) for k,v in rows.items()}
    if triangles != {'Painted_Bark':204, 'Painted_Foliage':132}:
        raise ValueError('Presupuesto inesperado')
    return dict(contacts=check, triangles=triangles), (rows['Painted_Bark'], normals['Painted_Bark'])
