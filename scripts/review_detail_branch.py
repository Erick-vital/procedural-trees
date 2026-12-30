"""Comparar la misma rama del roble 4.3.0 en Blender y Godot."""
import argparse
from collections import Counter
import json
import os
import subprocess
from pathlib import Path

from PIL import Image
from review_bark import BLENDER, ROOT, camera, read, sha, sheet, write
from review_oak_bark import render
from review_oak_fullness import mask
from treegen.blueprints import canonical_hash, load_blueprint, load_instance, resolve_blueprint
from treegen.oak_adaptive_production import prepare
from treegen.oak_detail_branch import ATLAS, study
from treegen.oak_detail_evaluation import inspect_branch

REFERENCE = '924da1a80117ad90ab376f7629c6e79d8c37f8b18ef901b7f71a7b909f209975'
NAMES = {'actual': '4.3.0', 'plana': 'Ramillas planas', 'curva': 'Pliegue selectivo'}


def generate(out, cached):
    instance = load_instance(ROOT/'presets/blueprints/adaptativo/maduro-detalle.json')
    resolved = resolve_blueprint(load_blueprint(ROOT/'blueprints/roble_copa_ancha/4.3.0.json'), instance)
    source = read(cached) if cached else prepare(resolved)
    if canonical_hash(source) != REFERENCE or source['resolved_sha256'] != resolved['resolved_sha256']:
        raise ValueError('Control 3100 distinto')
    atlas = read(ROOT/ATLAS/'manifest.json')
    texture = str(Path(ATLAS)/atlas['file'])
    if sha(ROOT/texture) != atlas['sha256']:
        raise ValueError('Atlas modificado')
    data = study(source, atlas, instance['seeds']['paint'])
    resources = resolved['resources']
    data.update(reference=REFERENCE, resolved=resolved, bark=resources['bark']['path'],
                textures=dict(actual=resources['foliage']['path'], plana=texture, curva=texture))
    out.mkdir()
    write(out/'sample.json', data)
    for folder in ('models', 'repeat'):
        dest = out/folder
        dest.mkdir()
        with (out/(folder+'.log')).open('w') as log:
            subprocess.run([os.environ.get('BLENDER_BIN', BLENDER), '--background', '--factory-startup',
                            '--threads', '1', '--python-exit-code', '1', '--python',
                            ROOT/'blender/generate_detail_branch.py', '--', dest],
                           stdout=log, stderr=subprocess.STDOUT, timeout=120, check=True)


def review(out):
    data = read(out/'sample.json')
    models = {key: out/'models'/key/'tree.glb' for key in NAMES}
    assets = []
    reports = {}
    resources = data['resolved']['resources']
    atlas = read(ROOT/ATLAS/'manifest.json')
    for key, path in models.items():
        if sha(path) != sha(out/'repeat'/key/'tree.glb'):
            raise ValueError('Exportación no reproducible')
        texture_hash = resources['foliage']['sha256'] if key == 'actual' else atlas['sha256']
        with Image.open(ROOT/data['textures'][key]) as image:
            reports[key] = inspect_branch(path, data, key, image.convert('RGBA'),
                                          [resources['bark']['sha256'], texture_hash])
        reports[key]['sha256'] = sha(path)
    write(out/'control.json', dict(reference=REFERENCE, seeds=data['resolved']['instance_request']['seeds'],
          branch=data['branch'], groups=len(data['groups']), axes=len(data['wood']), versions=reports,
          atlas=atlas['sha256'], tiles=Counter(c['tile'] for c in data['variants']['curva']),
          projected_triangles=data['projected_triangles']))
    for key, path in models.items():
        metrics = read(path.with_name('metrics.json'))
        if key != 'actual':
            metrics['foliage_size'] = 1254
        assets.append(dict(id=key, resource=f'res://{key}.glb', metrics=metrics))
    points = [v for cards in data['variants'].values() for card in cards + data['wood'] for v in card['vertices']]
    low = list(map(min, zip(*points)))
    high = list(map(max, zip(*points)))
    center = [(x+y)/2 for x,y in zip(low, high)]
    span = max(y-x for x,y in zip(low, high))
    tip = max((g['anchor_m'] for g in data['groups']), key=lambda p: p[0])
    shots = []
    for name, direction, size in [('frente', [.08,-1,.08], 1.06), ('lateral', [1,.16,.13], .80),
                                  ('reverso', [.28,1,-.12], 1.11), ('arriba', [.04,-.1,1], 1.11),
                                  ('punta', [.18,-1,.24], .50), ('sombra', [.4,-1,.75], 1.5),
                                  ('debajo', [-.3,-.7,-.75], 1.1), ('madera', [.08,-1,.08], 1.06)]:
        shots.append(dict(id=name, camera=camera(tip if name=='punta' else center, span, direction, size*span),
                          background='#E7E4DB', light=[-60,35,0] if name=='sombra' else [-35,-25,0],
                          receiver=name=='sombra', wood_only=name=='madera'))
    render(out, None, False, assets, shots, tones=True, models=models, floor_z=low[2])
    report = read(out/'godot.json')
    if not report['passed'] or len(report['captures']) != len(shots)*len(assets):
        raise ValueError('Revisión Godot incompleta')
    for file, views in [('rama', ('frente','punta')), ('giros', ('reverso','arriba','lateral')),
                        ('luz', ('debajo','sombra','madera'))]:
        sheet(out, out/(file+'.jpg'), 3, [[(f'captures/{key}--{view}.png', f'{label} / {view}')
              for key, label in NAMES.items()] for view in views])


    gallery(out)


def gallery(out):
    summary = read(out/'control.json')
    report = read(out/'godot.json')
    if not report['passed'] or len({sha(out/f'captures/{k}--madera.png') for k in NAMES}) != 1:
        raise ValueError('Revisión fallida o madera diferente')
    summary.update(godot=report['godot']['string'], renderer=report['renderer'],
                   captures=len(report['captures']), blender=read(out/'models/actual/metrics.json')['blender'])
    entries = {}
    for key, label in NAMES.items():
        row = summary['versions'][key]
        triangles = row['triangles']
        entries[key] = dict(title=label, total=sum(triangles.values()), leaves=triangles['Painted_Foliage'])
        row['silhouette_px'] = {}
        for view in ('frente', 'arriba', 'reverso', 'lateral', 'debajo'):
            silhouette = mask(out/f'captures/{key}--{view}.png')
            box = silhouette.getbbox()
            if not box or min(box) <= 0 or max(box) >= 900:
                raise ValueError('Silueta vacía o cortada')
            row['silhouette_px'][view] = silhouette.histogram()[255]
    write(out/'control.json', summary)
    template = (ROOT/'scripts/detail_branch_gallery.html').read_text()
    (out/'index.html').write_text(template.replace('__VARIANTS__', json.dumps(entries)))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    parser.add_argument('--cached', type=Path, help='prepared-canopy.json de la referencia 4.3.0')
    args = parser.parse_args()
    output = args.output.resolve()
    generate(output, args.cached)
    review(output)
