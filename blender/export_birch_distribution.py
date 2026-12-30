"""Exportar y reimportar una rama pintada con cuatro distribuciones."""
import json
from pathlib import Path
import sys

import bpy

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT/'src'), str(ROOT/'blender')]
from birch_sample import painted as birch_material
from foliage_canopy_lab import export_tree
from foliage_lab import write
from generate_oak import mesh_report
from pine_painted_sample import create, painted as pine_material
from treegen import birch_distribution, pine_distribution


def export(out):
    data = json.loads((out.parent/'sample.json').read_text())
    if data['version'] == pine_distribution.VERSION and len(data['wood']) == 1:
        recipe, painted, counts, limit = pine_distribution, pine_material, (9,14,12,12), 128
    elif data['version'] == birch_distribution.VERSION and len(data['wood']) == 6:
        recipe, painted, counts, limit = birch_distribution, birch_material, (22,)*4, 340
    else:
        raise ValueError('Muestra de rama incorrecta')
    for name,count in zip(recipe.VARIANTS,counts,strict=True):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        groups = data['variants'][name]
        if len(groups) != count:
            raise ValueError('Cantidad de grupos inesperada')
        pieces = [(b['mesh'], 0, b['uv']) for b in data['wood']] + [(g, 1, g['uv']) for g in groups]
        obj = create('BirchBranch' if recipe is birch_distribution else 'PineBranch', pieces, [painted('Painted_Bark', 'bark.png'),
                                             painted('Painted_Foliage', 'foliage.png', True)])
        for face in obj.data.polygons:
            face.use_smooth = recipe is birch_distribution and face.material_index == 0
        for image in bpy.data.images:
            if image.source == 'FILE':
                image.pack()
        folder = out/name
        folder.mkdir()
        metrics = mesh_report(obj.data, triangle_limit=limit)
        export_tree(obj, folder)
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.import_scene.gltf(filepath=str(folder/'tree.glb'))
        meshes = [o.data for o in bpy.context.scene.objects if o.type == 'MESH']
        if len(meshes) != 1 or len(meshes[0].polygons) != metrics['triangles'] or len(meshes[0].materials) != 2:
            raise ValueError('La rama reimportada difiere de la original')
        write(folder/'metrics.json', metrics)
    write(out/'blender.json', dict(version=bpy.app.version_string, build=bpy.app.build_hash.decode()))


if __name__ == '__main__':
    export(Path(sys.argv[-1]))
