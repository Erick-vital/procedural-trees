"""Auditar las uniones de las ramillas desde los triángulos exportados."""
import math
import struct
from collections import Counter

from .oak_crossed_evaluation import channels, validate_wood_faces
from .oak_foliage_evaluation import audit_contacts, barycentric_uv
from .surface_evaluation import point_triangle_distance


def contacts(rows, cards, groups, image):
    anchors = {}
    for g in groups:
        x, y, z = g['anchor_m']
        p = (x, z, -y)
        anchors[g['id']] = p
    wood = rows['Painted_Bark']
    # Cajas en dos ejes con margen de redondeo. No descartar una cara
    # que pueda estar dentro de la tolerancia de contacto.
    boxes = [(min(xs)-1e-5, max(xs)+1e-5, min(ys)-1e-5, max(ys)+1e-5, tri)
             for tri in wood for xs,ys,*_ in [zip(*tri)]]
    errors = []
    for p in anchors.values():
        nearby = (t for x0,x1,y0,y1,t in boxes if x0 <= p[0] <= x1 and y0 <= p[1] <= y1)
        errors.append(min((point_triangle_distance(p, *(v[:3] for v in t)) for t in nearby), default=math.inf))
    # Asociar cada triángulo con su panel por posición y UV, incluso cuando
    # dos grupos usan el mismo dibujo en puntos de madera muy cercanos.
    def f32(x):
        return struct.unpack('<f', struct.pack('<f', x))[0]
    leaves = Counter(rows['Painted_Foliage'])
    alpha = []
    for card in cards:
        u, v = card['root_uv']
        root = (u, 1-v)
        alpha.append(image.getpixel((int(u*image.width), int((1-v)*image.height)))[3])
        corners = [(f32(x),f32(z),f32(-y),f32(s),f32(1-f32(t)))
                   for (x,y,z),(s,t) in zip(card['vertices'], card['uv'], strict=True)]
        hits = []
        for face in card['polygons']:
            tri = tuple(sorted(corners[i] for i in face))
            if not leaves[tri]:
                raise ValueError('Falta una cara de la ramilla en el GLB')
            leaves[tri] -= 1
            weights = barycentric_uv(root, tri)
            if weights:
                p = [sum(w*v[j] for w,v in zip(weights,tri)) for j in range(3)]
                hits.append(math.dist(p, anchors[card['source_support_id']]))
        if not hits:
            raise ValueError('Raíz fuera de la lámina')
        errors.extend(hits)
    if +leaves or max(errors) >= 1e-5 or min(alpha) < 192:
        raise ValueError('Falló el anclaje del tallo en el GLB')
    return dict(maximum_error_m=max(errors), minimum_alpha=min(alpha), passed=True)


def inspect_branch(path, data, key, image, hashes):
    cards = data['variants'][key]
    doc, rows, _, images = channels(path, foliage=cards)
    if (len(doc['materials']) != 2 or sorted(images) != sorted(hashes)
            or not all(m.get('doubleSided') for m in doc['materials'])):
        raise ValueError('Pinturas o materiales incorrectos')
    for i, (material, meshes) in enumerate([('Painted_Bark', data['wood']), ('Painted_Foliage', cards)]):
        validate_wood_faces(rows[material], [(m, i, m['uv']) for m in meshes])
    if key == 'actual':
        result = audit_contacts(path, data['groups'], image)
    else:
        result = contacts(rows, cards, data['groups'], image)
    if not result['passed']:
        raise ValueError('Contacto inválido')
    return dict(contact_error_m=result['maximum_error_m'], triangles={k:len(v) for k,v in rows.items()})


def audit_crown(rows, data, image, resolved):
    from .oak_detail import atlas_for
    from .oak_detail_branch import distribution
    from .oak_foliage_central import minimum_radius_below

    cards, groups = data['foliage'], data['groups']
    atlas = atlas_for(resolved['resources'], resolved['source']['resources'])
    height = max(p[2] for b in data['structure']['branches'] for p in b['points'])
    _, folds = distribution(groups, len(rows['Painted_Bark']), height, limit=resolved['limits']['triangles'])
    expected = {(g['id'], i): g['parent_branch_id'] for g in groups for i in range(3)}
    for card in cards:
        key, i = card['source_support_id'], card['plane']
        x,y = atlas['tiles'][card['tile']]['root_px']
        uv = [(x+.5)/1254, 1-(y+.5)/1254]
        if (expected.pop((key,i), None) != card['source_branch_id'] or card['root_uv'] != uv
                or len(card['polygons']) != (4 if i == 0 and key in folds else 2)):
            raise ValueError('Ramilla incompatible con la distribución aprobada')
    if expected or len(folds) != data['ledger']['folds']:
        raise ValueError('Pliegues o soportes incompletos')
    triangles = rows['Painted_Foliage']
    limit = 1.19 * resolved['parameters']['base']['height_m']
    if any(not 0 <= v[1] <= limit + 1e-5 for t in triangles for v in t):
        raise ValueError('Altura de follaje inválida')
    core = data['central_protection']
    if core:
        faces = [dict(vertices=[(v[0],-v[2],v[1]) for v in t], polygons=[[0,1,2]]) for t in triangles]
        if minimum_radius_below(faces, core['maximum_protected_z_m']) < core['radius_m'] - 1e-5:
            raise ValueError('Horquilla invadida por las ramillas')
    return contacts(rows, cards, groups, image)
