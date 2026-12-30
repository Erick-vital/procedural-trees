"""Adaptador Blender de A2 y control de geometría 1.0.0 con color blanco."""
import json
from pathlib import Path
import sys
import bpy

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT/'src'), str(ROOT/'blender')]
from birch_sample import painted
from foliage_canopy_lab import export_tree
from foliage_lab import write
from generate_oak import mesh_report
from pine_painted_sample import create


def export(folder, wood, leaves, *, material=painted, name='PaintedBirch', smooth=True):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    pieces = [(m,0,m['uv']) for m in wood]+[(m,1,m['uv']) for m in leaves]
    obj = create(name, pieces, [material('Painted_Bark', 'bark.png'),
                                          material('Painted_Foliage', 'foliage.png', True)])
    layer = obj.data.color_attributes.new(name='Pigment', type='FLOAT_COLOR', domain='POINT')
    colors = (c for m,_,_ in pieces for c in m.get('colors', [(1.,1.,1.,1.)]*len(m['vertices'])))
    for item,color in zip(layer.data, colors, strict=True):
        item.color = color
    for face in obj.data.polygons:
        face.use_smooth = smooth and face.material_index == 0
    for image in bpy.data.images:
        if image.source == 'FILE':
            image.pack()
    folder.mkdir()
    metrics = mesh_report(obj.data, triangle_limit=6999)
    export_tree(obj, folder)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(folder/'tree.glb'))
    meshes = [o.data for o in bpy.context.scene.objects if o.type == 'MESH']
    if len(meshes) != 1 or len(meshes[0].polygons) != metrics['triangles'] or len(meshes[0].materials) != 2:
        raise ValueError('El GLB reimportado difiere del original')
    write(folder/'metrics.json', metrics)


if __name__ == '__main__':
    folder = Path(sys.argv[-1])
    data = json.loads((folder.parent/'sample.json').read_text())
    if (data["version"] != "birch-clusters-0.1.0" or len(data["wood"]) != 131
            or len(data["foliage"]) != 1305 or len(data["reference"]) != 399):
        raise ValueError('Muestra incorrecta')
    export(folder/'actual', data['reference_wood'], data['reference'])
    export(folder/'racimos', data['wood'], data['foliage'])
    write(folder/'blender.json', dict(version=bpy.app.version_string, build=bpy.app.build_hash.decode()))
