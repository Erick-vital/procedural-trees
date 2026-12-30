"""Familia LOD del maduro D desde un lote F4 terminado."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess

from PIL import Image
from oak_wind import movie, ROOT, PRODUCTION, bake_models, write_attributes, run, sha, read, write
from review_detail_oaks import load_tree
from treegen.runner import BLENDER
from treegen.blueprints import canonical_hash
from treegen.evaluation import validate_glb
from treegen.oak_crossed_evaluation import channels, validate_wood_faces
from treegen.oak_detail_evaluation import contacts
from treegen.oak_lod import derive, DISTANCES, LIMITS, VERSION
from treegen.oak_lod_evaluation import compare
from treegen.oak_wind import attributes
from treegen.oak_wind_evaluation import audit


def export(out, source, seed):
    if type(seed) is not int or not 0 <= seed < 2147483647:
        raise ValueError('Semilla fuera de rango')
    _, folder, manifest = load_tree(source/'maduro', 'maduro', seed, 'd')
    master = read(folder/'prepared-canopy.json')
    resolved = manifest['resolved_blueprint']
    if (canonical_hash(master) != manifest['prepared_geometry_sha256']
            or master['resolved_sha256'] != resolved['resolved_sha256']
            or resolved['blueprint_version'] != '4.7.0'):
        raise ValueError('Maestro D alterado')
    seeds = resolved['instance_request']['seeds']
    resources = resolved['resources']
    out.mkdir(parents=True, exist_ok=False)
    project = out/'godot'
    project.mkdir()
    models = [master, *derive(master, seeds['paint'])]
    for model in models[1:]:
        dest = out/f"lod{model['level']}"
        dest.mkdir()
        write(dest/'prepared.json', dict(model, bark=resources['bark']['path'], atlas=resources['foliage']['path']))
    with (out/'blender.log').open('w') as log:
        subprocess.run([os.environ.get('BLENDER_BIN', BLENDER), '--background', '-noaudio', '--factory-startup',
                        '--threads', '1', '--python-exit-code', '1', '--python', ROOT/'blender/export_oak_lod.py',
                        '--', out], stdout=log, stderr=subprocess.STDOUT, check=True, timeout=120)
    cases = {}
    with Image.open(ROOT/resources['foliage']['path']) as original:
        atlas = original.convert('RGBA')
    for level, model in enumerate(models):
        key = f'lod{level}'
        path = (folder if not level else out/key)/'tree.glb'
        report = validate_glb(path, resolved['base_spec'], triangle_limit=LIMITS[level],
                              height_materials={'Painted_Bark'})
        doc, rows, _, images = channels(path, foliage=model['foliage'])
        if (len(doc['materials']) != 2 or set(rows) != {'Painted_Foliage','Painted_Bark'}
                or sorted(images) != sorted(resources[k]['sha256'] for k in ('bark','foliage'))
                or report['bounds_gltf'][0][1] != 0 or (level and report['triangles'] != model['triangles'])):
            raise ValueError('Materiales, presupuesto o suelo inválidos')
        for i, (name, meshes) in enumerate([('Painted_Bark', 'wood'), ('Painted_Foliage', 'foliage')]):
            validate_wood_faces(rows[name], [(m, i, m['uv']) for m in model[meshes]])
        checks = contacts(rows, model['foliage'], model['groups'], atlas)
        binary = project/(key+'.wind')
        write_attributes(binary, *attributes(model, rows['Painted_Bark'], seed))
        shutil.copyfile(path, project/(key+'.glb'))
        cases[key] = dict(triangles=report['triangles'], materials=report['materials'],
                          groups=len(model['groups']), branches=len(model['wood']),
                          glb=sha(path), attributes=sha(binary), contacts=checks,
                          wind=audit(binary, model, rows))
    write(out/'lod.json', dict(version=VERSION, master=resolved['blueprint_version'], seeds=seeds,
                               distances=DISTANCES, limits=LIMITS, cases=cases))
    return cases


def project(out, cases, video=False):
    folder = out/'godot'
    for name in ('wind','lod'):
        shutil.copytree(ROOT/'godot'/name, folder/name, ignore=shutil.ignore_patterns('*.uid'))
    seed = str(read(out/'lod.json')['seeds']['base'])
    viewer = folder/'lod/viewer.gd'
    viewer.write_text(viewer.read_text().replace('3100', seed))
    settings = (folder/'wind/project.template').read_text().replace('3100', seed)
    (folder/'project.godot').write_text(settings.replace('Viento ·','LOD ·').replace('wind/viewer','lod/viewer'))
    base, env = bake_models(out, cases, lod=True)
    render = [*base, '--fixed-fps', '60', '--disable-render-loop']
    run([*render, '--script', 'res://lod/atlas.gd'], out/'atlas.log', env)
    run([*base, '--headless', '--editor', '--import'], out/'texture.log', env)
    shots = out/'shots'
    shots.mkdir()
    if video:
        (shots/'movie').mkdir()
    run([*render, '--', '--review', shots, *(['--video'] if video else [])], out/'review.log', env)
    files = sorted(shots.glob('*.png'))
    if len(files) != 33:
        raise ValueError('Revisión incompleta')
    if video:
        movie(out)
        (out/'viento.mp4').rename(out/'lod.mp4')
    write(out/'review.json', dict(engine=(out/'review.log').read_text().splitlines()[:2],
          impostor=sha(folder/'impostor.png'), captures={p.name:sha(p) for p in files},
          views=compare(shots)))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    parser.add_argument('--source', type=Path, default=PRODUCTION/'ramillas-01')
    parser.add_argument('--seed', type=int, default=3100, help='Semilla del lote F4 maduro D')
    parser.add_argument('--video', action='store_true', help='Recorrido de 14 segundos con GStreamer')
    args = parser.parse_args()
    out = args.output.resolve()
    cases = export(out, args.source, args.seed)
    project(out, cases, args.video)
