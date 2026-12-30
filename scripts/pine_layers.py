"""P2. Exportar los cuatro pinos estratificados y comparar con 2.3.0 en Godot."""
import argparse
import os
from pathlib import Path
import shutil

from PIL import Image
from birch_clusters import ROOT, BLENDER, generate, read, write, review, sha, write_attributes
from treegen.blueprints import canonical_hash, load_blueprint, resolve_blueprint
from treegen.oak_crossed_evaluation import channels, validate_wood_faces
from treegen.pine_layers import VERSION, prepare
from treegen.pine_layers_evaluation import audit
from treegen.pine_wind import attributes
from treegen.birch_distribution_evaluation import inspect_materials

MATRIX = ROOT/'configs/verification/pine-painted-cards-v1.json'
RECIPE = ROOT/'configs/verification/pine-layers.json'
CONTROL = ROOT/'docs/evidence/pino-pintado/pp4-laminas/user-acceptance.json'
APPROVAL = ROOT/'docs/evidence/pino-pintado/distribucion-01/user-acceptance.json'
VARIANTS = ('actual','estratificada')


def inspect(folder,project,data,resources,item,key):
    name = folder.name+'-'+key
    glb, binary = project/(name+'.glb'), project/(name+'.wind')
    shutil.copyfile(folder/'models'/key/'tree.glb',glb)
    if sha(glb) != sha(folder/'repeat'/key/'tree.glb'):
        raise ValueError('Repetición distinta en '+name)
    new = key == VARIANTS[1]
    wood = data['wood' if new else 'reference_wood']
    leaves = data['foliage' if new else 'reference']
    rows,normals = inspect_materials(glb,[dict(mesh=m,uv=m['uv']) for m in wood],resources)
    validate_wood_faces(rows['Painted_Foliage'],[(m,1,m['uv']) for m in leaves])
    triangles = {k:len(v) for k,v in rows.items()}
    if sum(triangles.values()) > 6999:
        raise ValueError('Exceso de triángulos')
    result = dict(triangles=triangles,glb=sha(glb),repeat_identical=True)
    if new:
        if triangles != {'Painted_Bark':2700,'Painted_Foliage':4050}:
            raise ValueError('Presupuesto exportado incorrecto')
        write_attributes(binary,*attributes(data))
        image = Image.open(ROOT/resources['foliage']['path']).convert('RGBA')
        result['wind'] = audit(binary,data,rows,image)
    else:
        approved = read(CONTROL)
        original = ROOT/approved['study']/item/'tree.glb'
        if original.is_file():
            if (sha(original) != approved['approved_cases_glb_sha256'][item]
                    or channels(original)[1:3] != (rows,normals)):
                raise ValueError('El control difiere de 2.3.0')
            result['reference_geometry'] = sha(original)
        write_attributes(binary,*[{p[:3]:(0.,)*12 for face in rows[k] for p in face}
                                   for k in ('Painted_Bark','Painted_Foliage')])
    return dict(**result,attributes=sha(binary))


def build(out):
    matrix,recipe = read(MATRIX),read(RECIPE)
    blueprint = load_blueprint(ROOT/matrix['blueprint'])
    if [c['instance']['seeds']['base'] for c in matrix['cases']] != list(range(5100,5104)):
        raise ValueError('Se requieren los cuatro pinos')
    project = out/'godot'
    out.mkdir(parents=True)
    project.mkdir()
    cases = {}
    for item in matrix['cases']:
        resolved = resolve_blueprint(blueprint,item['instance'])
        data = prepare(resolved,recipe)
        seed = str(data['seeds']['base'])
        folder = out/seed
        folder.mkdir()
        write(folder/'sample.json',data)
        for batch in ('models','repeat'):
            (folder/batch).mkdir()
            generate([os.environ.get('BLENDER_BIN',BLENDER),'--background','-noaudio','--factory-startup',
                      '--threads','1','--python-exit-code','1','--python',ROOT/'blender/export_pine_layers.py',
                      '--',folder/batch],folder/(batch+'.log'),dict(os.environ))
        checks = {k:inspect(folder,project,data,resolved['resources'],item['id'],k) for k in VARIANTS}
        cases[seed] = dict(**checks,seeds=data['seeds'],source=data['source'],sample=canonical_hash(data),
                           blender=read(folder/'models/blender.json'),budget=data['budget'])
        print(seed,'geometría y viento verificados',flush=True)
    write(out/'models.json',dict(version=VERSION,recipe=recipe,resources=blueprint['resources'],cases=cases))
    write(project/'cameras.json',{s:dict(variants=VARIANTS,triangles=[sum(c[k]['triangles'].values())
          for k in VARIANTS]) for s,c in cases.items()})


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output',type=Path)
    stages = parser.add_mutually_exclusive_group()
    stages.add_argument('--build-only',action='store_true')
    stages.add_argument('--review-only',action='store_true')
    parser.add_argument('--video',action='store_true')
    args = parser.parse_args()
    out = args.output.resolve()
    if not args.review_only:
        build(out)
    if not args.build_only:
        sources = [Path(__file__).resolve(),CONTROL,APPROVAL,ROOT/read(MATRIX)['blueprint'],
                   ROOT/'blender/export_pine_layers.py',*(ROOT/'src/treegen'/(name+'.py') for name in (
                   'pine_distribution','pine_layers','pine_layers_evaluation','pine_wind','pine_structure_v2',
                   'pine_painted','pine_painted_sample','pine_painted_cards','pine_painted_volume','pine_painted_wood',
                   'birch_distribution_evaluation','oak_foliage_evaluation'))]
        review(out,args.video,recipe=RECIPE,matrix=MATRIX,variants=VARIANTS,extra_sources=sources)
