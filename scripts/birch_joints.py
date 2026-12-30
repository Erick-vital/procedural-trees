"""Preparación y revisión de las uniones sobre el adulto A2."""
import argparse
import math
import os
from pathlib import Path
import shutil
from PIL import Image, ImageChops, ImageStat

from birch_clusters import MATRIX, RECIPE, ROOT, BLENDER, generate, read, write, sha, run, bake_models, write_attributes
from treegen import birch_clusters, birch_joints, birch_joint_evaluation, birch_wind
from treegen.blueprints import load_blueprint,load_instance,resolve_blueprint,canonical_hash
from treegen.oak_crossed_evaluation import channels, validate_wood_faces
from treegen.oak_detail_evaluation import contacts
from treegen.oak_wind_evaluation import audit

CONTROL = ROOT/'docs/evidence/abedul-pintado/racimos-01/verification.json'
VARIANTS = {birch_joints.VERSION: ('a2','a3'), birch_joints.RESTORED_VERSION: ('a2','a4')}


def inspect(folder,project,source,data,resolved,control):
    case = dict(seeds=data['seeds'], source=data['source'], sample=canonical_hash(data), budget=data['budget'],
                geometry=birch_joint_evaluation.geometry(data), blender=read(folder/'models/blender.json'))
    resources = resolved['resources']
    atlas = Image.open(ROOT/resources['foliage']['path']).convert('RGBA')
    for key in VARIANTS[data['version']]:
        name = folder.name+'-'+key
        path, binary = project/(name+'.glb'),project/(name+'.wind')
        shutil.copyfile(folder/'models'/key/'tree.glb',path)
        if sha(path) != sha(folder/'repeat'/key/'tree.glb'):
            raise ValueError('Repetición distinta')
        doc,rows,normals,images = channels(path,foliage=data['foliage'])
        if len(doc['materials']) != 2 or len(images) != 2 or set(rows) != {'Painted_Bark','Painted_Foliage'}:
            raise ValueError('Materiales incorrectos')
        for mat in doc['materials']:
            leaf = mat['name'] == 'Painted_Foliage'
            tex = mat['pbrMetallicRoughness']['baseColorTexture']['index']
            if (not mat['doubleSided'] or mat.get('alphaMode','OPAQUE') != ('MASK' if leaf else 'OPAQUE')
                    or mat.get('alphaCutoff',.5) != .5
                    or images[doc['textures'][tex]['source']] != resources['foliage' if leaf else 'bark']['sha256']):
                raise ValueError('Se alteró la pintura')
        foliage = rows['Painted_Foliage'],normals['Painted_Foliage']
        if key == 'a2':
            reference = foliage
            base_count = sum(len(m['polygons']) for m in source['wood'][:5])
            base = rows['Painted_Bark'][:base_count]
            write_attributes(binary,*birch_wind.attributes(source))
            if sha(path) != control['glb'] or sha(binary) != control['attributes']:
                raise ValueError('Cambió el control A2')
        else:
            if key == 'a4' and rows['Painted_Bark'][:base_count] != base:
                raise ValueError('Cambió el tronco o las raíces de A2')
            if foliage != reference:
                raise ValueError('Cambió la copa exportada')
            validate_wood_faces(rows['Painted_Bark'],[(dict(vertices=m['vertices'],polygons=m['polygons']),0,m['uv'])
                                                     for m in data['wood']])
            case['geometry']['exported_trunk_edges'] = birch_joint_evaluation.exported_foot(rows,data['wood'][0])
            write_attributes(binary,*birch_joints.attributes(source,data))
            case['contacts'] = contacts(rows,data['foliage'],data['groups'],atlas)
            case['wind'] = audit(binary,data,rows)
        triangles = {k:len(v) for k,v in rows.items()}
        if sum(triangles.values()) != (source if key == 'a2' else data)['budget']['triangles']:
            raise ValueError('Presupuesto incorrecto')
        case[key] = dict(glb=sha(path), attributes=sha(binary), triangles=triangles, repeat_identical=True)
    return case


def camera_targets(data):
    targets = []
    for b in data['structure']['branches']:
        if b['role'] != 'main':
            continue
        x,y,z = b['points_m'][0]
        dx,dy,_ = b['points_m'][1]
        targets.append(dict(center=[x,z,-y], yaw=math.atan2(dy-y,dx-x), radius=b['radii_m'][0]))
    return targets[:3]


def build(out, *, historic=False):
    out.mkdir(parents=True)
    project = out/'godot'
    project.mkdir()
    matrix, recipe = read(MATRIX), read(RECIPE)
    blueprint = load_blueprint(ROOT/matrix['blueprint'])
    controls = read(CONTROL)['cases']
    cases, cameras = {}, {}
    if len(matrix['cases']) != 4:
        raise ValueError('Se requieren cuatro casos')
    for item in matrix['cases']:
        resolved = resolve_blueprint(blueprint, load_instance(ROOT/item['instance']))
        source = birch_clusters.prepare(resolved,recipe)
        data = birch_joints.prepare(source, original_roots=not historic)
        data['original'] = source['wood']
        seed = str(data['seeds']['base'])
        folder = out/seed
        folder.mkdir()
        write(folder/'sample.json',data)
        for batch in ('models','repeat'):
            (folder/batch).mkdir()
            generate([os.environ.get('BLENDER_BIN',BLENDER),'--background','-noaudio','--factory-startup',
                      '--threads','1','--python-exit-code','1','--python',ROOT/'blender/export_birch_joints.py',
                      '--',folder/batch],folder/(batch+'.log'),dict(os.environ))
        cases[seed] = inspect(folder,project,source,data,resolved,controls[seed]['racimos'])
        cameras[seed] = dict(variants=VARIANTS[data['version']],triangles=[source['budget']['triangles'],data['budget']['triangles']],
                             joints=camera_targets(data))
        print(seed, 'uniones verificadas', flush=True)
    write(project/'cameras.json',cameras)
    write(out/'models.json',dict(version=data['version'],recipe=recipe,resources=blueprint['resources'],cases=cases))


def review(out):
    info = read(out/'models.json')
    project = out/'godot'
    keys = []
    if set(info['cases']) != {'6100','6101','6102','6103'} or info['version'] not in VARIANTS:
        raise ValueError('Lote de uniones desconocido')
    for seed,c in info['cases'].items():
        for k in VARIANTS[info['version']]:
            name = seed+'-'+k
            if sha(project/(name+'.glb')) != c[k]['glb'] or sha(project/(name+'.wind')) != c[k]['attributes']:
                raise ValueError('Cambió el modelo de '+name)
            keys.append(name)
    for name in ('wind','birch','birch_joints'):
        shutil.copytree(ROOT/'godot'/name, project/name, ignore=shutil.ignore_patterns('*.uid'))
    (project/'willow').mkdir()
    for file in ('bake.gd','leaves.gdshader'):
        shutil.copyfile(ROOT/'godot/willow'/file, project/'willow'/file)
    shutil.copyfile(project/'birch_joints/project.template', project/'project.godot')
    base,env = bake_models(out,keys,script='res://willow/bake.gd')
    shots = out/'shots'
    shots.mkdir()
    run([*base,'--fixed-fps','60','--disable-vsync','--disable-render-loop','--','--joints',shots],
        out/'review.log',env)
    info['captures'] = {p.name:sha(p) for p in sorted(shots.glob('*.png'))}
    if len(info['captures']) != 121:
        raise ValueError('Faltan vistas de las uniones')
    for seed,c in info['cases'].items():
        def view(key,angle):
            with Image.open(shots/f'{seed}-{key}-{angle}.png') as image:
                if image.size != (1280,800):
                    raise ValueError('Resolución inesperada')
                return image.convert('RGB')
        for k in VARIANTS[info['version']]:
            error = ImageChops.difference(view(k,'entero'),view(k,'viento'))
            c[k]['wind_mae'] = sum(ImageStat.Stat(error).mean)/3
            if c[k]['wind_mae'] < .1:
                raise ValueError('Viento sin movimiento')
    paths = [CONTROL, RECIPE, MATRIX, Path(__file__).resolve(),ROOT/'blender/export_birch_joints.py',
             ROOT/'blender/export_birch_clusters.py',ROOT/'scripts/birch_clusters.py',ROOT/'scripts/oak_wind.py']
    paths.extend(ROOT/'src/treegen'/(name+'.py') for name in ('birch_clusters','birch_wind','birch_joints',
                 'birch_joint_evaluation','oak_wind_evaluation','oak_crossed_evaluation','oak_detail_evaluation'))
    paths.extend(ROOT/'godot'/p.relative_to(project) for name in ('wind','birch','birch_joints','willow')
                 for p in (project/name).iterdir() if p.is_file() and p.suffix != '.uid')
    info.update(sources={str(p.relative_to(ROOT)):sha(p) for p in paths},
                godot=(out/'review.log').read_text().splitlines()[:2],artistic_acceptance='pending-user')
    write(out/'verification.json',info)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output',type=Path)
    parser.add_argument('--review-only',action='store_true',help='Verificar una exportación sin visor previo')
    parser.add_argument('--a3',action='store_true',help='Reproducir el pie continuo histórico')
    args = parser.parse_args()
    dest = args.output.resolve()
    if not args.review_only:
        build(dest, historic=args.a3)
    review(dest)
