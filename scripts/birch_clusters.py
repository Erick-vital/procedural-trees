"""A2. Generar el abedul adulto, comprobar el GLB y revisar el viento."""
import argparse
import os
from pathlib import Path
import shutil
from PIL import Image, ImageChops, ImageStat

from oak_wind import ROOT, bake_models, movie, read, run, sha, write, write_attributes
from willow_revision_sample import generate, BLENDER
from treegen import birch
from treegen.blueprints import load_blueprint, load_instance, resolve_blueprint, canonical_hash
from treegen.birch_clusters import VERSION, prepare
from treegen.birch_wind import attributes
from treegen.oak_crossed_evaluation import channels, validate_wood_faces
from treegen.oak_detail_evaluation import contacts
from treegen.oak_wind import xyz
from treegen.oak_wind_evaluation import audit, read_channels

RECIPE = ROOT/'configs/verification/birch-clusters.json'
MATRIX = ROOT/'configs/verification/birch-v1.json'
VARIANTS = ('actual','racimos')


def inspect(folder, project, data, resolved, case, key):
    name = str(data['seeds']['base'])+'-'+key
    glb = project/(name+'.glb')
    shutil.copyfile(folder/'models'/key/'tree.glb', glb)
    if sha(glb) != sha(folder/'repeat'/key/'tree.glb'):
        raise ValueError('Repetición distinta en '+name)
    new = key == 'racimos'
    wood = data['wood'] if new else data['reference_wood']
    leaves = data['foliage'] if new else data['reference']
    doc, rows, normals, images = channels(glb, foliage=leaves if new else None)
    if len(doc['materials']) != 2 or len(images) != 2 or set(rows) != {'Painted_Bark','Painted_Foliage'}:
        raise ValueError('Materiales incorrectos')
    for mat in doc['materials']:
        leaf = mat['name'] == 'Painted_Foliage'
        tex = mat['pbrMetallicRoughness']['baseColorTexture']['index']
        if (not mat['doubleSided'] or mat.get('alphaMode','OPAQUE') != ('MASK' if leaf else 'OPAQUE')
                or mat.get('alphaCutoff',.5) != .5
                or images[doc['textures'][tex]['source']] != resolved['resources']['foliage' if leaf else 'bark']['sha256']):
            raise ValueError('Pintura incorrecta')
    for i, (material, meshes) in enumerate([('Painted_Bark',wood),('Painted_Foliage',leaves)]):
        validate_wood_faces(rows[material], [(m,i,m['uv']) for m in meshes])
    binary = project/(name+'.wind')
    triangles = {k:len(v) for k,v in rows.items()}
    result = dict(glb=sha(glb), repeat_identical=True, triangles=triangles)
    if new:
        if triangles != {'Painted_Bark':4340,'Painted_Foliage':2610}:
            raise ValueError('Presupuesto incorrecto')
        atlas = Image.open(ROOT/resolved['resources']['foliage']['path']).convert('RGBA')
        result['contact'] = contacts(rows, leaves, data['groups'], atlas)
        write_attributes(binary, *attributes(data))
        result['wind'] = audit(binary, data, rows)
        weights,_ = read_channels(binary)
        if any(any(weights[xyz(v)]) for root in wood[1:5] for v in root['vertices']):
            raise ValueError('Movimiento de raíces')
        result['wind']['fixed_root_tubes'] = 4
    else:
        original = ROOT/'artifacts/abedul-pintado/arbol-02'/case/'tree.glb'
        if original.is_file():
            accepted = read(ROOT/'docs/evidence/abedul-pintado/arbol-01/user-acceptance.json')
            if (sha(original) != accepted['approved_glbs_sha256'][case] or
                    channels(original)[1:] != (rows,normals,images)):
                raise ValueError('El control difiere de la referencia aprobada')
            result['reference_geometry'] = sha(original)
        write_attributes(binary, *[{v[:3]:(0.,)*12 for face in rows[k] for v in face}
                                    for k in ('Painted_Bark','Painted_Foliage')])
    if sum(triangles.values()) > 6999:
        raise ValueError('Exceso de triángulos')
    return dict(**result, attributes=sha(binary))


def build(out):
    out.mkdir(parents=True)
    project = out/'godot'
    project.mkdir()
    matrix, recipe = read(MATRIX), read(RECIPE)
    source = load_blueprint(ROOT/matrix['blueprint'])
    if len(matrix['cases']) != 4:
        raise ValueError('Se requieren cuatro casos')
    cases = {}
    for item in matrix['cases']:
        resolved = resolve_blueprint(source, load_instance(ROOT/item['instance']))
        data = prepare(resolved, recipe)
        _,wood,data['reference'] = birch.build(resolved)
        data['reference_wood'] = [dict(b['mesh'], uv=b['uv']) for b in wood]
        seed = str(data['seeds']['base'])
        folder = out/seed
        folder.mkdir()
        write(folder/'sample.json', data)
        for batch in ('models','repeat'):
            (folder/batch).mkdir()
            generate([os.environ.get('BLENDER_BIN', BLENDER), '--background', '-noaudio', '--factory-startup',
                      '--threads', '1', '--python-exit-code', '1', '--python', ROOT/'blender/export_birch_clusters.py',
                      '--', folder/batch], folder/(batch+'.log'), dict(os.environ))
        checks = {key:inspect(folder, project, data, resolved, item['id'], key) for key in VARIANTS}
        cases[seed] = dict(**checks, seeds=data['seeds'], source=data['source'], sample=canonical_hash(data),
                           blender=read(folder/'models/blender.json'), budget=data['budget'])
        print(seed, 'exportaciones y movimiento verificados', flush=True)
    write(out/'models.json', dict(version=VERSION, recipe=recipe, resources=source['resources'], cases=cases))
    write(project/'cameras.json', {s:dict(variants=VARIANTS, triangles=[sum(c[k]['triangles'].values())
                                  for k in VARIANTS]) for s,c in cases.items()})


def crown_gaps(image, *, height=11.45):
    # Ventana de 2 × 4 m centrada un metro por encima del centro de cámara.
    step = image.height / height
    x, y = image.width/2, image.height/2
    region = image.crop((round(x-step),round(y-3*step),round(x+step),round(y+step)))
    r,g,b = region.split()
    magenta = ImageChops.subtract(ImageChops.darker(r,b),g)
    return sum(magenta.histogram()[128:])


def review(out, video, *, recipe=RECIPE, matrix=MATRIX, variants=VARIANTS, extra_sources=()):
    candidate = variants[1]
    pine = candidate == 'estratificada'
    expected = range(5100,5104) if pine else range(6100,6104)
    info = read(out/'models.json')
    project = out/'godot'
    keys = []
    if info['recipe'] != read(recipe) or set(info['cases']) != set(map(str,expected)):
        raise ValueError('Receta o semillas alteradas')
    for seed, case in info['cases'].items():
        for variant in variants:
            key = seed+'-'+variant
            if (sha(project/(key+'.glb')) != case[variant]['glb']
                    or sha(project/(key+'.wind')) != case[variant]['attributes']):
                raise ValueError('Modelo alterado')
            keys.append(key)
    for name in ('wind','birch'):
        shutil.copytree(ROOT/'godot'/name, project/name, ignore=shutil.ignore_patterns('*.uid'))
    (project/'willow').mkdir()
    for file in ('bake.gd', 'leaves.gdshader'):
        shutil.copyfile(ROOT/'godot/willow'/file, project/'willow'/file)
    template = (project/'birch/project.template').read_text()
    if pine:
        template = template.replace('Abedul · Racimos','Pino · Estratificada')
    (project/'project.godot').write_text(template)
    base, env = bake_models(out, keys, script='res://willow/bake.gd')
    shots = out/'shots'
    shots.mkdir()
    if video:
        (shots/'movie').mkdir()
    run([*base,'--fixed-fps','60','--disable-vsync','--disable-render-loop','--','--review',shots,
         *(['--video'] if video else [])],out/'review.log',env)
    if video:
        movie(out)
    for seed,case in info['cases'].items():
        def image(name):
            with Image.open(shots/f'{seed}-{name}.png') as frame:
                if frame.size != (1280,800):
                    raise ValueError('Resolución incorrecta')
                return frame.convert('RGB')
        for key in variants:
            case[key]['central_gaps_px'] = [crown_gaps(image(f'{key}-mascara-{i}'),height=13.4 if pine else 11.45) for i in range(8)]
        rest = image(candidate+'-frente')
        if ImageChops.difference(image('apagado'),rest).getbbox():
            raise ValueError('Movimiento residual en reposo')
        moving = image('viento')
        diff = {k:sum(ImageStat.Stat(ImageChops.difference(moving,image(k))).mean)/3
                for k in ('apagado','inverso','tarde')}
        if min(diff.values()) < .1:
            raise ValueError('Movimiento insuficiente')
        case[candidate]['wind'].update(rest_identical=True, motion_mae=diff)
    info['captures'] = {p.name:sha(p) for p in sorted(shots.glob('*.png'))}
    if len(info['captures']) != 165:
        raise ValueError('Faltan capturas')
    paths = [recipe, matrix, *extra_sources, Path(__file__).resolve(), ROOT/'scripts/oak_wind.py',
             ROOT/'blender/export_birch_clusters.py', ROOT/'blender/birch_sample.py',
             ROOT/'blender/pine_painted_sample.py', ROOT/'blender/foliage_canopy_lab.py']
    paths.extend(ROOT/'src/treegen'/(name+'.py') for name in (
        'birch','birch_sample','birch_distribution','birch_clusters','birch_wind','pine',
        'willow_dome','willow_cascade','willow_wind','oak_wind','oak_wind_evaluation',
        'oak_detail_evaluation','oak_crossed_evaluation'))
    paths.extend(ROOT/'godot'/p.relative_to(project) for name in ('willow','birch','wind')
                 for p in (project/name).iterdir() if p.is_file() and p.suffix != '.uid')
    info.update(sources={str(p.relative_to(ROOT)):sha(p) for p in paths},
                godot=(out/'review.log').read_text().splitlines()[:2],
                video=sha(out/'viento.mp4') if video else None, artistic_acceptance='pending-user')
    write(out/'verification.json',info)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output',type=Path)
    parser.add_argument('--review-only',action='store_true', help='Revisar una exportación previa sin visor')
    parser.add_argument('--video',action='store_true', help='Grabar 14 segundos con GStreamer')
    args = parser.parse_args()
    out = args.output.resolve()
    if not args.review_only:
        build(out)
    review(out, args.video)
