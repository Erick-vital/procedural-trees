"""Exportación de las uniones A3 o A4 y control A2."""
import json
from pathlib import Path
import sys

import bpy
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT/'src'), str(ROOT/'blender')]
from export_birch_clusters import export, painted, create, write, mesh_report, export_tree


def blend_normals(mesh, data):
    # Prolongar la luz de la madera madre, sin llevar las normales de la
    # tapa del suelo a los flancos ni modificar los planos de follaje.
    parents = {}
    offset = 0
    targets = {}
    for branch,m in zip(data['structure']['branches'],data['wood'],strict=True):
        n = branch['sides']
        if branch['parent_id'] and branch['role'] != 'root':
            parent = parents[branch['parent_id']]
            weights = [.94,.76] if 'neck_t' in m else [.62]
            for ring,weight in enumerate(weights):
                for j in range(n):
                    v = mesh.vertices[offset+ring*n+j]
                    # Buscar la cara en dirección de salida de la rama.
                    target = v.co if ring else v.co.lerp(mesh.vertices[offset+n+j].co,.84)
                    _,normal,_,_ = parent.find_nearest(target)
                    if normal.dot(v.normal) > -.85:
                        targets[v.index] = tuple(v.normal.lerp(normal,weight).normalized())
        if branch['role'] in ('trunk','main'):
            parents[branch['id']] = BVHTree.FromPolygons(m['vertices'],m['polygons'],all_triangles=True)
        offset += len(m['vertices'])
    mesh.normals_split_custom_set([targets.get(loop.vertex_index,(0.,0.,0.)) for loop in mesh.loops])


def candidate(folder, data):
    foot = data["wood"][0]
    faces = foot["polygons"]
    tree = BVHTree.FromPolygons(foot["vertices"],faces,all_triangles=True)
    if any(not set(faces[i]).intersection(faces[j]) for i,j in tree.overlap(tree)):
        raise ValueError("Autointersección de la base")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    pieces = [(m,0,m['uv']) for m in data['wood']]+[(m,1,m['uv']) for m in data['foliage']]
    obj = create('PaintedBirch', pieces, [painted('Painted_Bark','bark.png'),
                                          painted('Painted_Foliage','foliage.png',True)])
    layer = obj.data.color_attributes.new(name='Pigment',type='FLOAT_COLOR',domain='POINT')
    colors = (c for m,_,_ in pieces for c in m.get('colors', [(1.,1.,1.,1.)]*len(m['vertices'])))
    for item,c in zip(layer.data,colors,strict=True):
        item.color = c
    for face in obj.data.polygons:
        flat_cap = 'roots' in foot and all(obj.data.vertices[i].co.z == 0 for i in face.vertices)
        face.use_smooth = face.material_index == 0 and not flat_cap
    obj.data.update()
    blend_normals(obj.data,data)
    for image in bpy.data.images:
        if image.source == 'FILE':
            image.pack()
    folder.mkdir()
    metrics = mesh_report(obj.data, triangle_limit=6999)
    export_tree(obj,folder)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(folder/'tree.glb'))
    meshes = [o.data for o in bpy.context.scene.objects if o.type == 'MESH']
    if len(meshes) != 1 or len(meshes[0].polygons) != metrics['triangles'] or len(meshes[0].materials) != 2:
        raise ValueError('Falló la reimportación')
    write(folder/'metrics.json',metrics)


if __name__ == '__main__':
    folder = Path(sys.argv[-1])
    sample = json.loads((folder.parent/'sample.json').read_text())
    variants = {'birch-joints-0.1.2': ('a3',127), 'birch-joints-0.2.0': ('a4',131)}
    key, count = variants.get(sample['version'], (None,None))
    if (len(sample['wood']) != count
            or len(sample['foliage']) != 1305 or len(sample['original']) != 131):
        raise ValueError('Muestra fuera de contrato')
    export(folder/'a2',sample['original'],sample['foliage'])
    candidate(folder/key,sample)
    write(folder/'blender.json',dict(version=bpy.app.version_string, build=bpy.app.build_hash.decode()))
