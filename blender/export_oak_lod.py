"""Exportar los tres derivados y verificar los nacimientos en sus tubos reducidos."""
from pathlib import Path
import json
import sys

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT/'src'), str(ROOT/'blender')]
from foliage_canopy_lab import export_tree
from foliage_lab import write
from generate_oak import mesh_report
from oak_bark import apply_pigment, blend_collars
from oak_crossed_trial import atlas_material
from oak_painted_sample import painted
from pine_painted_sample import create
from treegen.oak_lod import LIMITS


def export(folder, level):
    data = json.loads((folder/'prepared.json').read_text())
    wood, cards = data['wood'], data['foliage']
    branches = data['structure']['branches']
    bpy.ops.wm.read_factory_settings(use_empty=True)
    parents = {}
    worst = -1.
    for branch, mesh in zip(branches, wood, strict=True):
        if branch['parent_id'] is not None:
            parent = parents[branch['parent_id']]
            for v in mesh['vertices'][:branch['sides']]:
                point, normal, _, _ = parent.find_nearest(Vector(v))
                gap = (Vector(v)-point).dot(normal)
                if gap > 1e-5:
                    raise ValueError(f"LOD{level} unión abierta en {branch['id']} ({gap} m)")
                worst = max(worst, gap)
        parents[branch['id']] = BVHTree.FromPolygons(mesh['vertices'], mesh['polygons'])
    bark = painted('Painted_Bark', ROOT/data['bark'])
    leaf = atlas_material(ROOT/data['atlas'])
    leaf.name = 'Painted_Foliage'
    pieces = [(m, 0, m['uv']) for m in wood] + [(m, 1, m['uv']) for m in cards]
    obj = create(f'Oak_LOD{level}', pieces, [bark, leaf])
    apply_pigment(obj.data, wood, cards)
    flags = (smooth for m, _, _ in pieces for smooth in m['smooth'])
    for poly, flag in zip(obj.data.polygons, flags, strict=True):
        poly.use_smooth = flag
    blend_collars(obj.data, wood, branches)
    for image in bpy.data.images:
        if image.source == 'FILE':
            image.pack()
    metrics = mesh_report(obj.data, triangle_limit=LIMITS[level])
    export_tree(obj, folder)
    write(folder/'metrics.json', dict(metrics, max_join_m=worst, blender=bpy.app.version_string))


out = Path(sys.argv[sys.argv.index('--')+1])
for level in range(1, 4):
    export(out/f'lod{level}', level)
