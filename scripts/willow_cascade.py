"""S1. Exportación de cuatro ramas, controles de contacto y visor con viento."""
import argparse
import math
import os
from pathlib import Path
import shutil

from PIL import Image, ImageChops, ImageStat
from oak_wind import ROOT, bake_models, movie, read, run, sha, write, write_attributes
from willow_revision_sample import generate, BLENDER
from treegen.blueprints import load_blueprint, load_instance, resolve_blueprint, canonical_hash
from treegen.oak_crossed_evaluation import channels, validate_wood_faces
from treegen.oak_detail_evaluation import contacts
from treegen.oak_wind_evaluation import audit
from treegen.willow_cascade import VERSION, prepare
from treegen.willow_wind import attributes


def export(out, project, preset, *, dome=None):
    recipe = load_blueprint(ROOT/'blueprints/sauce_colgante/1.1.0.json')
    request = load_instance(ROOT/'presets/blueprints/sauce-revision'/preset)
    resolved = resolve_blueprint(recipe, request)
    if dome:
        from treegen.willow_dome import prepare as adult
        from treegen.willow import build as original
        data = adult(resolved,dome)
        _, wood, data['reference'] = original(resolved)
        data['reference_wood'] = [dict(b['mesh'],uv=b['uv']) for b in wood]
        data['projection'] = data['budget']['triangles']
    else:
        data = prepare(resolved)
    seed = str(data['seeds']['base'])
    folder = out/seed
    folder.mkdir()
    write(folder/'sample.json',data)
    for batch in ('models','repeat'):
        (folder/batch).mkdir()
        generate([os.environ.get('BLENDER_BIN',BLENDER),'--background','-noaudio','--factory-startup',
                  '--threads','1','--python-exit-code','1','--python',ROOT/'blender/export_willow_cascade.py',
                  '--',folder/batch], folder/(batch+'.log'),dict(os.environ))
    resources = resolved['resources']
    atlas = Image.open(ROOT/resources['foliage']['path']).convert('RGBA')
    result = dict(request=request, sample=canonical_hash(data), source=resolved['resolved_sha256'],
                  projection=data['projection'], blender=read(folder/'models/blender.json'))
    expected = [(3172,3522),(2782,4200)] if dome else [(360,444),(360,472)]
    for key in ('reference','foliage'):
        current = key == 'foliage'
        name = seed+'-'+key
        path = folder/'models'/key/'tree.glb'
        target = project/(name+'.glb')
        shutil.copyfile(path, target)
        doc, rows, normals, images = channels(target,foliage=data[key] if current else None)
        triangles = {k:len(v) for k,v in rows.items()}
        nwood,nleaf = expected[int(current)]
        if (triangles != {'Painted_Bark':nwood, 'Painted_Foliage':nleaf}
                or sha(target) != sha(folder/'repeat'/key/'tree.glb')
                or sorted(images) != sorted(resources[k]['sha256'] for k in ('bark','foliage'))
                or len(doc['materials']) != 2 or not all(m['doubleSided'] for m in doc['materials'])):
            raise ValueError('GLB no reproducible o alterado '+name)
        meshes_wood = data['reference_wood'] if dome and not current else data['wood']
        for i, (material, meshes) in enumerate([('Painted_Bark',meshes_wood),('Painted_Foliage',data[key])]):
            validate_wood_faces(rows[material],[(m,i,m['uv']) for m in meshes])
        wind_file = project/(name+'.wind')
        if not current:
            bark = rows['Painted_Bark'], normals['Painted_Bark']
            write_attributes(wind_file,*[{p[:3]:(0.,)*12 for face in rows[k] for p in face}
                                          for k in ('Painted_Bark','Painted_Foliage')])
        else:
            if not dome and bark != (rows['Painted_Bark'],normals['Painted_Bark']):
                raise ValueError('La madera cambió')
            if dome:
                from treegen.willow_wind import dome_attributes
                weights = dome_attributes(data)
            else:
                weights = attributes(data)
            write_attributes(wind_file,*weights)
            result['contact'] = contacts(rows,data[key],data['groups'],atlas)
            result['wind'] = audit(wind_file,data,rows)
        result[key] = dict(glb=sha(target), triangles=triangles, repeat=True, attributes=sha(wind_file))
    if dome:
        result.update(center=[0,5.35,0],yaw=0.,whole=True)
        return seed,result
    # Cámara perpendicular al brazo, en coordenadas de Godot.
    a, b = data['structure']['branches'][0]['points_m'][::6]
    result['yaw'] = math.atan2(b[1]-a[1], b[0]-a[0])
    bounds = read(folder/'models/foliage/metrics.json')['bounds_blender']
    x,y,z = [(a+b)/2 for a,b in zip(*bounds)]
    result['center'] = [x,z,-y]
    return seed, result


def build(out):
    out.mkdir(parents=True)
    project = out/'godot'
    project.mkdir()
    cases = dict(export(out,project,p) for p in ('pilot.json','control-01.json','control-02.json','control-03.json'))
    write(out/'branches.json',cases)
    write(project/'cameras.json',{s:dict(center=c['center'],yaw=c['yaw']) for s,c in cases.items()})


def review(out, video, variants=('reference','foliage')):
    project = out/'godot'
    for name in ('wind','willow'):
        shutil.copytree(ROOT/'godot'/name, project/name, ignore=shutil.ignore_patterns('*.uid'))
    shutil.copyfile(project/'willow/project.template',project/'project.godot')
    cases = read(out/'branches.json')
    keys = [s+'-'+k for s in cases for k in variants]
    base, env = bake_models(out,keys,script='res://willow/bake.gd')
    shots = out/'shots'
    shots.mkdir()
    if video:
        (shots/'movie').mkdir()
    run([*base,'--fixed-fps','60','--disable-render-loop','--','--review',shots,
         *(['--video'] if video else [])],out/'review.log',env)
    if video:
        movie(out)


def evaluate(out,video):
    from treegen.willow_cascade_evaluation import intervals
    cases = read(out/'branches.json')
    shots = out/'shots'
    paths = sorted(shots.glob('*.png'))
    if len(paths) != 50 or set(cases) != {'7100','7101','7102','7103'}:
        raise ValueError('Revisión de sauce incompleta')
    for seed, case in cases.items():
        data = read(out/seed/'sample.json')
        if canonical_hash(data) != case['sample']:
            raise ValueError('Muestra alterada')
        for key in ('reference','foliage'):
            case[key]['intervals'] = intervals(data,key=='foliage')
        def frame(key):
            with Image.open(shots/(seed+'-'+key+'.png')) as image:
                if image.size != (1280,800):
                    raise ValueError('Resolución incorrecta')
                return image.convert('RGB')
        def difference(a,b):
            return sum(ImageStat.Stat(ImageChops.difference(frame(a),frame(b))).mean)/3
        if difference('cascada-frente','apagado') != 0:
            raise ValueError('Movimiento residual sin capas')
        motion = {k:difference('viento',k) for k in ('apagado','inverso','tarde')}
        if min(motion.values()) < .1:
            raise ValueError('No se aprecia movimiento en '+seed)
        case['wind'].update(rest_identical=True, motion_mae=motion)
    sources = [Path(__file__).resolve(),ROOT/'scripts/oak_wind.py',ROOT/'blender/export_willow_cascade.py',
               *(ROOT/'src/treegen'/p for p in ('willow_cascade.py','willow_cascade_evaluation.py','willow_wind.py',
                                               'willow_v2.py','oak_wind.py','oak_wind_evaluation.py'))]
    for directory in ('wind','willow'):
        sources.extend(p for p in (ROOT/'godot'/directory).iterdir() if p.is_file() and p.suffix != '.uid')
    write(out/'verification.json',dict(version=VERSION,cases=cases,
          sources={str(p.relative_to(ROOT)):sha(p) for p in sorted(sources)},
          godot=(out/'review.log').read_text().splitlines()[:2],
          captures={p.name:sha(p) for p in paths}, video=sha(out/'viento.mp4') if video else None,
          artistic_acceptance='pending-user'))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output',type=Path)
    parser.add_argument('--video',action='store_true',help='Grabar 14 segundos con GStreamer')
    args = parser.parse_args()
    dest = args.output.resolve()
    build(dest)
    review(dest,args.video)
    evaluate(dest,args.video)
