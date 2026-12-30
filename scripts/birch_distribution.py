"""A1. Comparar la distribución de abedul en una rama de cuatro adultos."""
import argparse
import math
import os
from pathlib import Path
import shutil

from PIL import Image
from willow_revision_sample import ROOT, BLENDER, GODOT, generate, run, camera, read, write, sha
from treegen.blueprints import load_blueprint, load_instance, resolve_blueprint, canonical_hash
from treegen import birch_distribution as birch
from treegen.birch_distribution_evaluation import inspect

PROTOCOL = ROOT/'configs/verification/birch-v1.json'


def export(out, resolved, recipe=birch, inspector=inspect):
    data = recipe.prepare(resolved)
    seed = str(data['seeds']['base'])
    folder = out/seed
    folder.mkdir()
    write(folder/'sample.json', data)
    for batch in ('models', 'repeat'):
        (folder/batch).mkdir()
        generate([os.environ.get('BLENDER_BIN', BLENDER), '--background', '-noaudio', '--factory-startup',
                  '--threads', '1', '--python-exit-code', '1', '--python', ROOT/'blender/export_birch_distribution.py',
                  '--', folder/batch], folder/(batch+'.log'), dict(os.environ))
    resources = resolved['resources']
    atlas = read(ROOT/resources['atlas']['path']) if 'atlas' in resources else None
    image = Image.open(ROOT/resources['foliage']['path']).convert('RGBA')
    case = dict(seeds=data['seeds'], source=data['source'], sample=canonical_hash(data),
                projection=data['projection'], blender=read(folder/'models/blender.json'), variants={})
    for key in recipe.VARIANTS:
        path = folder/'models'/key/'tree.glb'
        check, wood = inspector(path, data['wood'], data['variants'][key], resources, atlas, image)
        if key == 'actual':
            reference = wood
        if wood != reference or sha(path) != sha(folder/'repeat'/key/'tree.glb'):
            raise ValueError('Cambió la madera o la repetición de '+key)
        case['variants'][key] = dict(**check, glb=sha(path), repeat_identical=True)
    print(seed, 'GLB verificados', flush=True)
    return seed, case


def build(out):
    out.mkdir(parents=True)
    protocol = read(PROTOCOL)
    recipe = load_blueprint(ROOT/protocol['blueprint'])
    if len(protocol['cases']) != 4:
        raise ValueError('Se esperan cuatro controles')
    cases = dict(export(out, resolve_blueprint(recipe, load_instance(ROOT/c['instance']))) for c in protocol['cases'])
    if set(cases) != {'6100','6101','6102','6103'}:
        raise ValueError('Semillas incorrectas')
    write(out/'branches.json', dict(version=birch.VERSION, primary=birch.PRIMARY, resources=recipe['resources'], cases=cases))


def views(data):
    a, b = data['wood'][0]['points_m'][0], data['wood'][0]['points_m'][-1]
    yaw = math.atan2(b[1]-a[1], b[0]-a[0])
    points = [p for meshes in data['variants'].values() for m in meshes for p in m['vertices']]
    points.extend(p for branch in data['wood'] for p in branch['mesh']['vertices'])
    lo, hi = ([fn(axis) for axis in zip(*points)] for fn in (min, max))
    span = math.dist(lo, hi)
    center = [(x+y)*.5 for x,y in zip(lo, hi)]
    shots = []
    for name, angle, pitch, factor in [
            ('frente', 0, .17, 1), ('oblicua', -.74, .46, 1), ('punta', 1.57, .12, 1),
            ('arriba', 0, 1.48, 1), ('abajo', .33, -.72, 1), ('dorso', math.pi, .17, 1),
            ('oscuro', 0, .17, 1), ('media', 0, .17, 2.5), ('lejos', 0, .17, 5),
            ('sombra', -.25, .84, 1.5)]:
        direction = [math.sin(yaw+angle), -math.cos(yaw+angle), math.tan(pitch)]
        basis = camera(center, span, direction)['basis_columns']
        # Encuadre común de las cuatro siluetas, incluidos los márgenes del atlas.
        bounds = []
        for v in basis:
            coords = [sum(x*y for x,y in zip(p,v)) for p in points]
            bounds.append((min(coords), max(coords)))
        target = [sum((l+h)*.5*v[i] for (l,h),v in zip(bounds,basis)) for i in range(3)]
        scale = max(h-l for l,h in bounds[:2])*1.08*factor
        if name == 'frente':
            start = dict(center=target, yaw=yaw, pitch=pitch, scale=scale, span=span)
        shots.append(dict(id=name, camera=camera(target,span,direction,scale),
                          background='#252A28' if name == 'oscuro' else '#EEE9DF',
                          light=[-35,-25,0], receiver=name=='sombra'))
    return start, dict(span=span, center=center, original_low=lo, shots=shots)


def review(out, recipe=birch, protocol=PROTOCOL, title='Abedul · A1 · Distribución de ramillas', extra_sources=()):
    info = read(out/'branches.json')
    if info['version'] != recipe.VERSION:
        raise ValueError('Versión de rama incorrecta')
    project = out/'godot'
    resume = project.is_dir()
    if resume and ((out/'verification.json').exists() or not (out/'viewer.log').is_file()):
        raise ValueError('Se necesita una revisión incompleta con visor ya verificado')
    project.mkdir(exist_ok=resume)
    scripts = ('verify_oak.gd','review_birch_sample.gd','painted_pine_asset.gd','birch_distribution_viewer.gd',
               'check_birch_distribution.gd')
    if resume:
        if ('16 ramas cargadas' not in (out/'viewer.log').read_text() or
                any(sha(project/file) != sha(ROOT/'godot'/file) for file in scripts)):
            raise ValueError('El visor no coincide con la revisión')
    else:
        for file in scripts:
            shutil.copyfile(ROOT/'godot'/file, project/file)
        (project/'project.godot').write_text(f"""config_version=5
[application]
config/name="{title}"
run/main_scene="res://preview.tscn"
[display]
window/size/viewport_width=1200
window/size/viewport_height=850
[rendering]
renderer/rendering_method="gl_compatibility"
textures/default_filters/use_nearest_mipmap_filter=false
""")
        (project/'preview.tscn').write_text("""[gd_scene load_steps=2 format=3]
[ext_resource type="Script" path="res://birch_distribution_viewer.gd" id="1"]
[node name="Rama" type="Node3D"]
script=ExtResource("1")
""")
    cameras = {}
    for seed,case in info['cases'].items():
        folder = out/seed
        data = read(folder/'sample.json')
        if canonical_hash(data) != case['sample']:
            raise ValueError('Se alteró la rama de origen')
        cameras[seed], config = views(data)
        cameras[seed]['triangles'] = [sum(case['variants'][k]['triangles'].values()) for k in recipe.VARIANTS]
        assets = []
        for key in recipe.VARIANTS:
            path = folder/'models'/key
            model = project/f'{seed}-{key}.glb'
            if not resume:
                shutil.copyfile(path/'tree.glb', model)
            if sha(model) != case['variants'][key]['glb']:
                raise ValueError('Copia de GLB incorrecta')
            assets.append(dict(id=key, resource='res://'+model.name, metrics=read(path/'metrics.json')))
        capture = dict(**config, assets=assets, output=str(folder/'shots'), report=str(folder/'report.json'))
        if resume:
            if read(folder/'protocol.json') != capture:
                raise ValueError('Cambiaron las cámaras o los modelos')
        else:
            (folder/'shots').mkdir()
            write(folder/'protocol.json',capture)
    if not resume:
        write(project/'cameras.json', cameras)
        write(project/'distribution.json',dict(first_seed=int(min(cameras)),species=title.split(' · ')[0].upper(),
              variants=recipe.VARIANTS))
    env = dict(os.environ, XDG_DATA_HOME=str(out/'data'), XDG_CONFIG_HOME=str(out/'config'),
               XDG_CACHE_HOME=str(out/'cache'))
    base = [os.environ.get('GODOT_BIN', GODOT), '--path', project, '--audio-driver', 'Dummy']
    if not resume:
        run([*base, '--headless', '--editor', '--import'], out/'import.log', env)
        run([*base, '--disable-vsync', '--fixed-fps', '60', '--script', 'res://check_birch_distribution.gd'],
            out/'viewer.log', env)
    for seed,case in info['cases'].items():
        folder = out/seed
        if not resume or not (folder/'report.json').exists():
            run([*base, '--disable-vsync', '--fixed-fps', '60', '--script', 'res://review_birch_sample.gd', '--', folder/'protocol.json', '--visual'],
                folder/'review.log', env)
        report = read(folder/'report.json')
        if not report['passed'] or len(report['captures']) != 40:
            raise ValueError('Revisión visual incompleta')
        case['captures'] = {p.name:sha(p) for p in sorted((folder/'shots').glob('*.png'))}
        if set(case['captures']) != {r['path'] for r in report['captures']}:
            raise ValueError('Las capturas no corresponden al informe')
        print(seed, 'capturas verificadas', flush=True)
    info['godot'] = {k:report[k] for k in ('godot','renderer','video_adapter','environment','msaa')}
    info['artistic_acceptance'] = 'pending-user'
    sources = [ROOT/'godot'/file for file in scripts] + [protocol, *extra_sources, Path(__file__).resolve(),
               ROOT/'blender/export_birch_distribution.py', ROOT/'blender/birch_sample.py',
               ROOT/'blender/pine_painted_sample.py', ROOT/'blender/foliage_canopy_lab.py',
               *(ROOT/'src/treegen'/f for f in ('birch.py','birch_sample.py','birch_distribution.py',
                                               'birch_distribution_evaluation.py','pine.py'))]
    info['sources'] = {str(p.relative_to(ROOT)):sha(p) for p in sources}
    write(out/'verification.json', info)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    parser.add_argument('--review-only', action='store_true', help='Usar la exportación verificada sin visor previo')
    args = parser.parse_args()
    dest = args.output.resolve()
    if not args.review_only:
        build(dest)
    review(dest)
