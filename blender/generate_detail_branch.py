"""Adaptador Blender de la rama de detalle, con los materiales de producción."""
import json
from pathlib import Path
import sys
import bpy

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT/'src'), str(ROOT/'blender')]
from foliage_canopy_lab import export_tree
from foliage_lab import write
from generate_oak import mesh_report
from oak_bark import apply_pigment
from oak_crossed_trial import atlas_material
from oak_painted_sample import painted
from pine_painted_sample import create


def export(folder, data, key, cards):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bark = painted('Painted_Bark', ROOT/data['bark'])
    leaf = atlas_material(ROOT/data['textures'][key])
    leaf.name = 'Painted_Foliage'
    pieces = [(m, 0, m['uv']) for m in data['wood']] + [(m, 1, m['uv']) for m in cards]
    obj = create('OakBranch', pieces, [bark, leaf])
    apply_pigment(obj.data, data['wood'], cards)
    flags = [f for m, _, _ in pieces for f in m.get('smooth', [False]*len(m['polygons']))]
    for poly, flag in zip(obj.data.polygons, flags, strict=True):
        poly.use_smooth = flag
    for image in bpy.data.images:
        if image.source == 'FILE':
            image.pack()
    metrics = mesh_report(obj.data, triangle_limit=6999)
    folder.mkdir()
    export_tree(obj, folder)
    write(folder/'metrics.json', dict(metrics, blender=bpy.app.version_string))


out = Path(sys.argv[sys.argv.index('--')+1])
job = json.loads((out.parent/'sample.json').read_text())
for name, foliage in job['variants'].items():
    export(out/name, job, name, foliage)
