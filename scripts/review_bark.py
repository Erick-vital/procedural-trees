"""Estudio aislado de corteza sobre la horquilla baja del híbrido 3100."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

from PIL import Image
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from treegen.bark_study import sample, VERSION
from treegen.blueprints import load_blueprint, load_instance, resolve_blueprint
from treegen.oak_central_production import prepare
from treegen.oak_crossed_evaluation import channels
from treegen.oak_foliage_evaluation import audit_contacts
from treegen.runner import BLENDER
from review_pine_painted import sha, write, read, run, camera
from verify_foliage_unit import GODOT
from foliage_evidence import sheet

ASSETS = Path('assets/corteza-roble/v0.1.0')
NAMES = ('actual','a','b','c')


def generate(out):
    out.mkdir(parents=True,exist_ok=False)
    recipe = load_blueprint(ROOT/'blueprints/roble_copa_ancha/3.8.0.json')
    instance = load_instance(ROOT/'presets/blueprints/consolidacion/hibrido.json')
    resolved = resolve_blueprint(recipe, instance)
    manifest = read(ROOT/ASSETS/'manifest.json')
    if manifest['version'] != VERSION:
        raise ValueError('Versión de corteza distinta')
    textures = {'actual':recipe['resources']['bark']['path']}
    for name in NAMES[1:]:
        path = ASSETS/(name+'.png')
        if sha(ROOT/path) != manifest['sha256'][path.name]:
            raise ValueError('Pintura modificada')
        textures[name] = str(path)
    data = sample(prepare(resolved),instance['seeds']['paint'])
    data.update(textures=textures, foliage_path=recipe['resources']['foliage']['path'],resolved=resolved)
    write(out/'sample.json',data)
    for folder in ('models','repeat'):
        dest = out/folder
        dest.mkdir()
        shutil.copyfile(out/'sample.json',dest/'sample.json')
        with (out/(folder+'.log')).open('w') as log:
            subprocess.run([os.environ.get('BLENDER_BIN',BLENDER),'--background','--factory-startup',
                            '--threads','1','--python-exit-code','1','--python',
                            ROOT/'blender/generate_bark_study.py','--',dest],
                           stdout=log,stderr=subprocess.STDOUT,timeout=120,check=True)
    audit(out)


def audit(out):
    data = read(out/'sample.json')
    models = out/'models'
    metrics = read(models/'metrics.json')
    foliage = ROOT/data['foliage_path']
    image = Image.open(foliage).convert('RGBA')
    cases = {}
    for name in NAMES:
        path = models/(name+'.glb')
        doc, rows, normals, images = channels(path)
        contacts = audit_contacts(path,data['groups'],image)
        m = metrics[name]
        if name == 'actual':
            original = normals
            leaves = rows['Painted_Foliage']
        else:
            wood = next(p for p in doc['meshes'][0]['primitives']
                        if doc['materials'][p['material']]['name']=='Painted_Bark')
            if 'COLOR_0' not in wood['attributes']:
                raise ValueError('Falta pigmento por vértice')
            if name == 'a':
                reference_uv = rows['Painted_Bark']
            if reference_uv != rows['Painted_Bark']:
                raise ValueError('Las variantes nuevas deben compartir UV')
        checks = dict(geometry=normals==original, leaves=rows['Painted_Foliage']==leaves,
                      contacts=contacts['passed'], materials=len(doc['materials'])==2,
                      textures=set(images)=={sha(foliage),sha(ROOT/data['textures'][name])},
                      budget=sum(map(len,rows.values()))==m['triangles']<=6999,
                      repeat=sha(path)==sha(out/'repeat'/path.name))
        if not all(checks.values()):
            raise ValueError((name,checks))
        cases[name]=dict(checks=checks,sha256=sha(path),triangles=m['triangles_by_material'],
                         contact_error_m=contacts['maximum_error_m'])
    write(out/'verification.json',dict(version=VERSION,blender=read(models/'blender.json'),
          instance=data['resolved']['instance_request'],groups=len(data['groups']),cases=cases,
          sample_sha256=sha(out/'sample.json'),artistic_acceptance='pending-user'))
    print('Verificadas cuatro exportaciones y sus repeticiones',flush=True)


def review(out):
    audit(out)
    project = out/'godot'
    captures = out/'captures'
    project.mkdir()
    captures.mkdir()
    for filename in ['project.godot','verify_oak.gd','review_painted_pine.gd']:
        shutil.copy2(ROOT/'godot'/filename,project)
    # Adaptar la verificación de dimensiones a los dos atlas del roble.
    script = project/'review_painted_pine.gd'
    token = 'im.get_width()==1254 and im.get_height()==1254'
    source = script.read_text()
    if source.count(token)!=1:
        raise ValueError('Cambió el visor')
    script.write_text(source.replace(token,'im.get_size()==(Vector2i(2000,2000) if foliage else Vector2i(1254,1254))'))
    metrics = read(out/'models/metrics.json')
    assets = []
    for name in NAMES:
        shutil.copy2(out/'models'/(name+'.glb'),project)
        assets.append(dict(id=name,resource=f'res://{name}.glb',metrics=metrics[name]))
    shots = []
    def add(name,center,direction,scale,light=(-35,-25,0),receiver=False):
        shots.append(dict(id=name,camera=camera(center,12,direction,scale),background='#E7E4DB',
                          light=light, receiver=receiver))
    add('base',[0,0,1.55],[.38,-1,.08],3.3)
    add('fork',[0,.3,3.15],[.35,-1,.12],4.8)
    add('back',[0,.2,3.2],[-.6,1,.13],5.6,(-42,155,0))
    add('side',[0,0,2.8],[1,-.2,.15],6,(-45,-85,0))
    add('branch',[5,1.8,4.25],[.2,-1,.25],5)
    add('context',[0,.6,3.25],[.28,-1,.15],10)
    add('full',[0,1.5,4.6],[.1,-1,.22],21)
    add('shadow',[0,.3,3.0],[.35,-1,.28],7,(-48,45,0),True)
    config = out/'review.json'
    report = out/'godot.json'
    write(config,dict(assets=assets,shots=shots,output=str(captures),report=str(report),
                      center=[0,0,0],original_low=[0,0,0],span=20))
    godot = os.environ.get('GODOT_BIN',GODOT)
    env = dict(os.environ,XDG_DATA_HOME=str(out/'data'),XDG_CONFIG_HOME=str(out/'config'),XDG_CACHE_HOME=str(out/'cache'))
    run([godot,'--headless','--path',project,'--editor','--import'],out/'import.log',env)
    run([godot,'--path',project,'--audio-driver','Dummy','--script','res://review_painted_pine.gd',
         '--',config,'--visual'],out/'review.log',env)
    results = read(report)
    if not results['passed'] or len(results['captures'])!=len(assets)*len(shots):
        raise ValueError('Revisión incompleta')
    labels = ['Referencia','A  /  Veta suave','B  /  Surcos','C  /  Liquen']
    for label, views in [('comparacion',['fork','context','branch']),('detalle',['base','side','back']),
                         ('conjunto',['full','shadow'])]:
        sheet(out,out/(label+'.jpg'),4,[[(f'captures/{k}--{v}.png',t)
              for k,t in zip(NAMES,labels)] for v in views])
    result = read(out/'verification.json')
    result.update(godot=results['godot'],captures={p.name:sha(p) for p in captures.glob('*.png')},
                  sources={str(p.relative_to(ROOT)):sha(p) for p in [Path(__file__).resolve(),
                    ROOT/'src/treegen/bark_study.py',ROOT/'blender/generate_bark_study.py',
                    ROOT/'godot/review_painted_pine.gd',ROOT/'godot/verify_oak.gd']})
    write(out/'verification.json',result)
    print('Godot:',len(results['captures']),'capturas')


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--stage',choices=('generate','review','audit'),required=True)
    args=parser.parse_args()
    if args.stage=='generate':
        generate(args.output.resolve())
    elif args.stage=='audit':
        audit(args.output.resolve())
    else:
        review(args.output.resolve())
