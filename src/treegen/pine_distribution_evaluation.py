"""Comprobar caras, UV y tallos de las cruzadas de pino en el GLB."""
import math
from collections import Counter

from .birch_distribution_evaluation import f32, inspect_materials
from .oak_foliage_evaluation import barycentric_uv
from .pine import point_on
from .pine_distribution import STEM_U
from .pine_painted_sample import ROW_CENTERS


def inspect(path, wood, groups, resources, atlas, image):
    rows, normals = inspect_materials(path,wood,resources)
    faces = Counter(rows['Painted_Foliage'])
    errors, alpha = [], []
    for g in groups:
        corners = [(f32(x),f32(z),f32(-y),f32(u),f32(1-f32(v)))
                   for (x,y,z),(u,v) in zip(g['vertices'],g['uv'],strict=True)]
        per_plane = len(g['polygons'])//2
        for start in (0,per_plane):
            hits = []
            for face in g['polygons'][start:start+per_plane]:
                tri = tuple(sorted(corners[i] for i in face))
                if not faces[tri]:
                    raise ValueError('Falta una cara o cambió el atlas del pino')
                faces[tri] -= 1
                if len(groups) == 9:
                    continue  # La referencia histórica usa también guías secundarias sin madera.
                uv = STEM_U, 1-ROW_CENTERS[g['atlas_variant']]
                weights = barycentric_uv(uv,tri)
                if weights:
                    alpha.append(image.getpixel((int(uv[0]*image.width),int(uv[1]*image.height)))[3])
                    p = [sum(w*v[i] for w,v in zip(weights,tri)) for i in range(3)]
                    x,y,z = point_on(wood[0],g['anchor_t'])
                    hits.append(math.dist(p,(x,z,-y)))
            if len(groups) != 9:
                if not hits:
                    raise ValueError('El tallo cae fuera de la lámina')
                errors.append(max(hits))
    if +faces or len(rows['Painted_Foliage']) != (54 if len(groups)==9 else 84):
        raise ValueError('Geometría de follaje imprevista')
    if errors and (max(errors) > 1e-6 or min(alpha) < 128):
        raise ValueError('Anclaje o pintura incorrectos')
    check = dict(stems=len(errors), max_axis_error_m=max(errors), min_alpha=min(alpha)) if errors else None
    triangles = {k:len(v) for k,v in rows.items()}
    return dict(contacts=check,triangles=triangles), (rows['Painted_Bark'],normals['Painted_Bark'])
