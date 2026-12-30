"""M1. Generar, exportar dos veces y comparar pinturas sobre la horquilla de E."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys

import numpy as np
import PIL
from PIL import Image
from review_bark import ROOT, BLENDER, camera, read, sha, write
from review_oak_bark import render, check_ground
from treegen.blueprints import canonical_hash, load_blueprint, load_instance, resolve_blueprint
from treegen.oak_adaptive_production import prepare
from treegen.oak_bark_paint import STYLES, VERSION, paint
from treegen.oak_crossed_evaluation import channels, validate_wood_faces
from treegen.oak_detail_evaluation import contacts
from treegen.oak_wood_sample import fork

MASTER = '87b15f076759638bcaef2e9bf473af4094cc6b5a7097b31ba95cd752cf5c9332'
NAMES = ('actual', *STYLES)


def generate(out):
    out.mkdir(parents=True)
    recipe = load_blueprint(ROOT/'blueprints/roble_copa_ancha/4.10.0.json')
    request = load_instance(ROOT/'presets/blueprints/adaptativo/maduro-ramillas-optimizadas.json')
    resolved = resolve_blueprint(recipe, request)
    tree = prepare(resolved)
    if canonical_hash(tree) != MASTER:
        raise ValueError('La referencia E 3100 cambió')
    resources = resolved['resources']
    for key in ('bark','foliage'):
        if sha(ROOT/resources[key]['path']) != resources[key]['sha256']:
            raise ValueError('Pintura original alterada')
    data = fork(tree)
    data.update(atlas=resources['foliage']['path'], styles=NAMES, request=request)
    write(out/'sample.json', data)
    shutil.copyfile(ROOT/resources['bark']['path'], out/'actual.png')
    for name in STYLES:
        Image.fromarray(paint(name, request['seeds']['paint'])).save(out/(name+'.png'))
    for folder in ('models', 'repeat'):
        (out/folder).mkdir()
        with (out/(folder+'.log')).open('w') as log:
            subprocess.run([os.environ.get('BLENDER_BIN', BLENDER), '--background', '-noaudio',
                            '--factory-startup', '--threads', '1', '--python-exit-code', '1', '--python',
                            ROOT/'blender/export_wood_sample.py', '--', out/folder],
                           stdout=log, stderr=subprocess.STDOUT, timeout=120, check=True)


def views():
    front = [-35,-25,0]
    back = [-42,155,0]
    return [dict(id=name, camera=camera(center, 12, direction, size),
                 background='#E7E4DB', light=light, receiver=floor)
            for name, center, direction, size, light, floor in [
        ('base', [0,0,1.54], [.32,-1,.13], 3.65, front, True),
        ('veta', [-.09,-.4,1.51], [.25,-1,.06], 1.55, front, False),
        ('cruz', [0,.2,3.06], [.21,-1,.06], 4.15, front, False),
        ('cuello', [.42,.57,3.04], [.58,-1,.15], 1.99, front, False),
        ('dorso', [0,.23,2.89], [-.45,1,.14], 3.54, back, False),
        ('raices', [0,0,.42], [-.61,-1,.55], 3.83, [-37,-52,0], True),
        ('rama', [3.72,1.9,4.13], [.14,-1,.32], 5.2, front, False),
        ('conjunto', [-.3,1.2,4.4], [.13,-1,.18], 22, front, True),
    ]]


def check_texture(out, name, seed):
    with Image.open(out/(name+'.png')) as png:
        rgb = np.asarray(png.convert('RGB'))
    if name != 'actual' and not np.array_equal(rgb, paint(name, seed)):
        raise ValueError('Pintura no reproducible')
    # El salto al envolver debe ser comparable al de las líneas interiores.
    jumps = {}
    pixels = rgb.astype('f')
    for axis, key in enumerate(('v', 'u')):
        delta = abs(pixels-np.roll(pixels, 1, axis=axis)).mean(axis=(1-axis, 2))
        jumps[key] = float(delta[0]/delta[1:].mean())
        if name != 'actual' and not 0 <= jumps[key] < 1.7:
            raise ValueError('Discontinuidad en la pintura '+name)
    return jumps


def audit(out):
    data = read(out/'sample.json')
    atlas = ROOT/data['atlas']
    leaves = Image.open(atlas).convert('RGBA')
    results = {}
    models, assets = {}, []
    for name in NAMES:
        folder = out/'models'/name
        path = folder/'tree.glb'
        models[name] = path
        metrics = read(folder/'metrics.json')
        assets.append(dict(id=name, resource='res://'+name+'.glb', metrics=dict(metrics,foliage_size=leaves.width)))
        doc, rows, normals, images = channels(path, foliage=data['foliage'])
        validate_wood_faces(rows['Painted_Bark'], [(m, 0, m['uv']) for m in data['wood']])
        ground = check_ground(rows['Painted_Bark'], data['wood'][0]['roots']['width'])
        contact = contacts(rows, data['foliage'], data['groups'], leaves)
        if name == 'actual':
            reference = rows, normals
        bark = sha(out/(name+'.png'))
        triangles = {k:len(v) for k,v in rows.items()}
        if (reference != (rows, normals) or triangles != metrics['triangles_by_material']
                or len(doc['materials']) != 2 or sum(triangles.values()) > 6999
                or sorted(images) != sorted([bark, sha(atlas)])
                or sha(path) != sha(out/'repeat'/name/'tree.glb')):
            raise ValueError('Variante no reproducible o alterada '+name)
        results[name] = dict(glb_sha256=sha(path), paint_sha256=bark, triangles=triangles,
                             repeat=True, contact=contact, ground=ground,
                             seam_ratio=check_texture(out, name, data['request']['seeds']['paint']))
    return data, assets, models, results


def review(out):
    data, assets, models, results = audit(out)
    shots = views()
    render(out, None, True, assets, shots, tones=True, models=models)
    report = read(out/'godot.json')
    expected = {name+'--'+view['id']+'.png' for name in NAMES for view in shots}
    captures = {p.name:sha(p) for p in (out/'captures').glob('*.png')}
    if (not report['passed'] or set(captures) != expected or len(report['captures']) != len(expected)
            or len(set(captures.values())) != len(expected)):
        raise ValueError('Revisión incompleta o vistas duplicadas')
    sources = ['src/treegen/oak_bark_paint.py', 'src/treegen/oak_wood_sample.py',
               'blender/export_wood_sample.py', 'scripts/review_wood_sample.py',
               'scripts/review_oak_bark.py', 'godot/review_painted_pine.gd', 'godot/oak_bark_import.gd']
    write(out/'verification.json', dict(version=VERSION, request=data['request'], master_sha256=MASTER,
          styles=STYLES, source_sha256={p:sha(ROOT/p) for p in sources},
          sample_sha256=sha(out/'sample.json'), groups=len(data['groups']),
          branches=len(data['branches']), atlas_sha256=sha(ROOT/data['atlas']), variants=results,
          python=sys.version, numpy=np.__version__, pillow=PIL.__version__, blender=read(out/'models/blender.json'),
          godot=report['godot'], renderer=report['renderer'], adapter=report['video_adapter'],
          captures=captures, artistic_acceptance='pending-user'))
    shutil.copyfile(ROOT/'scripts/wood_gallery.html', out/'index.html')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    out = parser.parse_args().output.resolve()
    generate(out)
    review(out)
