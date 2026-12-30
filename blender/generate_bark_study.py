"""Exporta la misma rama con la referencia histórica y tres pinturas."""
import json
from pathlib import Path
import sys
import bpy

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT/'src'),str(ROOT/'blender')]
from pine_painted_sample import create
from oak_crossed_trial import atlas_material
from generate_oak import mesh_report
from foliage_lab import write


def export(out, job, name, path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bark = bpy.data.materials.new('Painted_Bark')
    bark.use_nodes = True
    nodes = bark.node_tree.nodes
    bsdf = nodes.get('Principled BSDF')
    bsdf.inputs['Roughness'].default_value = .95
    tex = nodes.new('ShaderNodeTexImage')
    tex.image = bpy.data.images.load(str(ROOT/path))
    bark.node_tree.links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])
    leaf = atlas_material(ROOT/job['foliage_path'])
    leaf.name = 'Painted_Foliage'
    old = name == 'actual'
    wood = job['reference'] if old else job['wood']
    pieces = [(m,0,m['uv']) for m in wood] + [(m,1,m['uv']) for m in job['foliage']]
    obj = create('BarkStudy',pieces,[bark,leaf])
    mesh = obj.data
    flags = [f for m,_,_ in pieces for f in m.get('smooth',[False]*len(m['polygons']))]
    for poly, flag in zip(mesh.polygons,flags):
        poly.use_smooth = flag
    if not old:
        colors = mesh.color_attributes.new(name='Pigment', type='FLOAT_COLOR', domain='POINT')
        values = [c for m in wood for c in m['colors']]
        for i, value in enumerate(colors.data):
            value.color = values[i] if i < len(values) else (1,1,1,1)
        # Las tapas usan proyección plana en lugar de una línea de UV.
        import math
        offset = 0
        for m in wood:
            sides = m['sides']
            for i, smooth in enumerate(m['smooth']):
                if smooth:
                    continue
                for j, loop in enumerate(mesh.polygons[offset+i].loop_indices):
                    angle = math.tau*j/sides
                    mesh.uv_layers.active.data[loop].uv = (.5+.12*math.cos(angle),.5+.12*math.sin(angle))
            offset += len(m['polygons'])
    metrics = mesh_report(mesh, triangle_limit=6999)
    for image in bpy.data.images:
        if image.source == 'FILE':
            image.pack()
    bpy.ops.export_scene.gltf(filepath=str(out/(name+'.glb')), export_format='GLB',
                              export_vertex_color='NONE' if old else 'ACTIVE', export_yup=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out/(name+'.blend')))
    return metrics


if __name__ == '__main__':
    out = Path(sys.argv[-1])
    job = json.loads((out/'sample.json').read_text())
    write(out/'metrics.json',{name:export(out,job,name,path) for name,path in job['textures'].items()})
    write(out/'blender.json',dict(version=bpy.app.version_string,build=bpy.app.build_hash.decode()))
