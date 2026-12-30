"""G0: exportación Blender del contrato de muestra ya preparado por el host."""
import json
from pathlib import Path
import sys
import bpy
ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT/'src'),str(ROOT/'blender')]
from pine_painted_sample import create
from oak_crossed_trial import atlas_material
from foliage_canopy_lab import export_tree
from foliage_lab import sha,write
from generate_oak import mesh_report

def main(job):
    data=json.loads(Path(job).read_text());out=Path(data['output']);out.mkdir(parents=True,exist_ok=False)
    for seed in data['seeds']:
        bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
        for mat in list(bpy.data.materials):bpy.data.materials.remove(mat)
        geometry=data['geometry'][str(seed)]
        mat=atlas_material(ROOT/data['texture']);mat.name='Painted_Foliage'
        obj=create('Original',[(p,0,p['uv']) for p in geometry['panels']],[mat])
        for im in bpy.data.images:
            if im.source=='FILE':im.pack()
        folder=out/str(seed);folder.mkdir();export_tree(obj,folder)
        write(folder/'manifest.json',{'version':geometry['version'],'seed':seed,'geometry':geometry,
              'metrics':mesh_report(obj.data,triangle_limit=12),'texture_sha256':sha(ROOT/data['texture']),
              'glb_sha256':sha(folder/'tree.glb'),'blender':bpy.app.version_string,'blender_build':bpy.app.build_hash.decode()})

if __name__=='__main__':main(sys.argv[sys.argv.index('--')+1])
