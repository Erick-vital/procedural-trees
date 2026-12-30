"""Exportar la misma muestra M1 con cada pintura de corteza."""
import json
from pathlib import Path
import sys
import bpy

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT/'src'), str(ROOT/'blender')]
from foliage_canopy_lab import export_tree
from foliage_lab import write
from generate_oak import mesh_report
from oak_bark import apply_pigment, blend_collars
from oak_crossed_trial import atlas_material
from oak_painted_sample import painted
from pine_painted_sample import create


def export(folder, data, bark_path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    wood, cards = data['wood'], data['foliage']
    pieces = [(m, 0, m['uv']) for m in wood] + [(m, 1, m['uv']) for m in cards]
    leaf = atlas_material(ROOT/data['atlas'])
    leaf.name = 'Painted_Foliage'
    obj = create('Oak_Fork', pieces, [painted('Painted_Bark', bark_path), leaf])
    apply_pigment(obj.data, wood, cards)
    flags = (flag for m, _, _ in pieces for flag in m['smooth'])
    for poly, flag in zip(obj.data.polygons, flags, strict=True):
        poly.use_smooth = flag
    blend_collars(obj.data, wood, data['branches'])
    for image in bpy.data.images:
        if image.source == 'FILE':
            image.pack()
    folder.mkdir()
    write(folder/'metrics.json', mesh_report(obj.data, triangle_limit=6999))
    export_tree(obj, folder)


if __name__ == '__main__':
    out = Path(sys.argv[-1])
    sample = json.loads((out.parent/'sample.json').read_text())
    for name in sample['styles']:
        export(out/name, sample, out.parent/(name+'.png'))
    write(out/'blender.json', dict(version=bpy.app.version_string, build=bpy.app.build_hash.decode()))
