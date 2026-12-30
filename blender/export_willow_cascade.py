"""Dos versiones de la misma rama, con los atlas aprobados del sauce."""
from pathlib import Path
import json
import sys
import bpy

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT/'src'), str(ROOT/'blender')]
from foliage_canopy_lab import export_tree
from foliage_lab import write
from generate_oak import mesh_report
from pine_painted_sample import create
from willow_revision_sample import painted


def export(folder, data, key):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    whole = 'reference_wood' in data or 'budget' in data
    wood = data['reference_wood'] if whole and key=='reference' else data['wood']
    pieces = [(m,0,m['uv']) for m in wood] + [(m,1,m['uv']) for m in data[key]]
    mats = [painted('Painted_Bark','bark.png'), painted('Painted_Foliage','foliage.png',True)]
    obj = create('WillowTree' if whole else 'WillowBranch',pieces,mats)
    layer = obj.data.color_attributes.new(name='Pigment',type='FLOAT_COLOR',domain='POINT')
    colors = (color for m,_,_ in pieces for color in m.get('colors',[(1.,1.,1.,1.)]*len(m['vertices'])))
    for v, color in zip(layer.data,colors,strict=True):
        v.color = color
    for poly in obj.data.polygons:
        poly.use_smooth = True
    for image in bpy.data.images:
        if image.source == 'FILE':
            image.pack()
    folder.mkdir()
    limit = 12000 if data.get('quality') == 'detail' else 6999 if whole else 832
    write(folder/'metrics.json',mesh_report(obj.data, triangle_limit=limit))
    export_tree(obj, folder)


if __name__ == '__main__':
    output = Path(sys.argv[-1])
    if '--layers' in sys.argv or '--openings' in sys.argv:
        variants = ('dome','optimized','detail')
        if '--openings' in sys.argv:
            variants = ('optimized','detail','open-optimized','open-detail')
        for variant in variants:
            sample = json.loads((output.parent/(variant+'.json')).read_text())
            export(output/variant,sample,'foliage')
    else:
        sample = json.loads((output.parent/'sample.json').read_text())
        for variant in ('reference','foliage'):
            export(output/variant,sample,variant)
    write(output/'blender.json', dict(version=bpy.app.version_string,build=bpy.app.build_hash.decode()))
