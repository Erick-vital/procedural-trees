"""Aplicar pigmento por vértice y proyección plana en los cortes de madera."""
from treegen.oak_bark import cap_uv


def apply_pigment(mesh, wood, foliage):
    if 'colors' not in wood[0]:
        return
    layer = mesh.color_attributes.new(name='Pigment', type='FLOAT_COLOR', domain='POINT')
    values = [c for m in wood for c in m['colors']]
    if 'colors' in foliage[0]:
        values.extend(c for card in foliage for c in card['colors'])
        if len(values) != len(layer.data):
            raise ValueError('Color de hoja incompleto')
    for i, value in enumerate(layer.data):
        value.color = values[i] if i < len(values) else (1, 1, 1, 1)
    offset = 0
    for m in wood:
        for i, smooth in enumerate(m['smooth']):
            if not smooth:
                for j, loop in enumerate(mesh.polygons[offset+i].loop_indices):
                    mesh.uv_layers.active.data[loop].uv = cap_uv(j, m['sides'])
        offset += len(m['polygons'])


def blend_collars(mesh, wood, branches):
    """Acercar las normales del cuello a las del tronco sin tocar tapas ni hojas."""
    if not any('collar' in m for m in wood):
        return
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    trunk = next(m for m,b in zip(wood,branches) if b['id']=='trunk')
    tree = BVHTree.FromPolygons(trunk['vertices'],trunk['polygons'])
    normals = [(0.,0.,0.)]*len(mesh.loops)
    offset = face_offset = 0
    for m in wood:
        if 'collar' in m:
            n = m['sides']
            targets = {}
            for j, weight in enumerate([.85]*n + [.78]*n + [.19]*n):
                point = Vector(m['vertices'][j])
                _, normal, _, _ = tree.find_nearest(point)
                v = mesh.vertices[offset+j]
                if v.normal.dot(normal) > -.85:
                    # Reservar la normal por vértice solo para los laterales del cuello.
                    targets[offset+j] = tuple(v.normal.lerp(normal,weight).normalized())
            for k in range(3*n):
                for corner in mesh.polygons[face_offset+k].loop_indices:
                    vertex = mesh.loops[corner].vertex_index
                    if vertex in targets:
                        normals[corner] = targets[vertex]
        offset += len(m['vertices'])
        face_offset += len(m['polygons'])
    mesh.normals_split_custom_set(normals)
