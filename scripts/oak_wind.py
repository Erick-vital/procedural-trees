"""Preparar el visor de viento del maduro 3100 a partir de los dos lotes F4."""
import argparse
import os
from pathlib import Path
import shutil
import struct
import subprocess

from PIL import Image, ImageChops, ImageStat

from review_detail_oaks import load_tree
from review_bark import ROOT, GODOT, read, write, sha, run
from treegen.blueprints import canonical_hash
from treegen.oak_crossed_evaluation import channels
from treegen.oak_wind import VERSION, attributes
from treegen.oak_wind_evaluation import audit

PRODUCTION = ROOT/'artifacts/produccion'


def prepare(project, source, key):
    _, folder, manifest = load_tree(source/'maduro', 'maduro', 3100, key)
    model = read(folder/'prepared-canopy.json')
    resolved = manifest['resolved_blueprint']
    if (canonical_hash(model) != manifest['prepared_geometry_sha256']
            or model['resolved_sha256'] != resolved['resolved_sha256']):
        raise ValueError('Modelo de referencia alterado')
    path = folder/'tree.glb'
    _, rows, _, _ = channels(path, foliage=model['foliage'])
    count = sum(map(len, rows.values()))
    lo, hi = (1, 6999) if key == 'e' else (10000, 12000)
    if len(rows) != 2 or not lo <= count <= hi or count != manifest['metrics']['triangles']:
        raise ValueError('Presupuesto o materiales fuera de contrato')
    seeds = resolved['instance_request']['seeds']
    wood, leaves = attributes(model, rows['Painted_Bark'], seeds['base'])
    binary = project/(key+'.wind')
    write_attributes(binary, wood, leaves)
    shutil.copyfile(path, project/(key+'.glb'))
    return dict(recipe=resolved['blueprint_version'], seeds=seeds, glb=sha(path), attributes=sha(binary),
                geometry=manifest['prepared_geometry_sha256'], triangles=manifest['metrics']['triangles_by_material'],
                contacts=audit(binary, model, rows),
                branches=len(model['wood']), groups=len(model['groups']), cards=len(model['foliage']))


def write_attributes(binary, wood, leaves):
    with binary.open('xb') as stream:
        stream.write(b'OW01')
        for table in (wood, leaves):
            stream.write(struct.pack('<I', len(table)))
            for point, values in sorted(table.items()):
                stream.write(struct.pack('<15f', *point, *values))


def build(out, optimized, detail, video):
    project = out/'godot'
    out.mkdir(parents=True, exist_ok=False)
    shutil.copytree(ROOT/'godot/wind', project/'wind', ignore=shutil.ignore_patterns('*.uid'))
    shutil.copyfile(ROOT/'godot/wind/project.template', project/'project.godot')
    cases = {key: prepare(project, source, key) for key, source in [('e', optimized), ('d', detail)]}
    write(out/'wind.json', dict(version=VERSION, shader_version="0.1.1", cases=cases, sources={
        p.name:sha(p) for p in sorted((project/'wind').iterdir()) if p.is_file()}))
    base, env = bake_models(out, cases)
    shots = out/'shots'
    shots.mkdir()
    if video:
        (shots/'movie').mkdir()
    run([*base, '--fixed-fps', '60', '--disable-render-loop', '--', '--review', shots,
         *(['--video'] if video else [])], out/'review.log', env)
    evaluate(out)
    if video:
        movie(out)


def bake_models(out, cases, *, lod=False, script=None):
    project = out/'godot'
    godot = os.environ.get('GODOT_BIN', GODOT)
    env = dict(os.environ, XDG_DATA_HOME=str(out/'data'), XDG_CONFIG_HOME=str(out/'config'),
               XDG_CACHE_HOME=str(out/'cache'))
    base = [godot, '--path', project, '--audio-driver', 'Dummy']
    for step in ['import', 'precision']:
        run([*base, '--headless', '--editor', '--import'], out/(step+'.log'), env)
        if step == 'import':
            for key in cases:
                settings = project/(key+'.glb.import')
                data = settings.read_text()
                for field, old, new in [('force_disable_compression','false','true'),
                                        ('generate_lods','true','false'), ('create_shadow_meshes','true','false')]:
                    original = f'meshes/{field}={old}'
                    if data.count(original) != 1:
                        raise ValueError('Cambió el importador Godot')
                    data = data.replace(original, f'meshes/{field}={new}')
                settings.write_text(data)
                (project/(key+'.glb')).touch()
    if script is None:
        script = 'res://lod/bake.gd' if lod else 'res://wind/bake.gd'
    run([*base, '--headless', '--script', script], out/'bake.log', env)
    return base, env


def evaluate(out):
    shots = out/'shots'
    files = sorted(shots.glob('*.png'))
    if len(files) != 30:
        raise ValueError('Capturas incompletas')
    results = {}
    for key in ('e', 'd'):
        def load(name):
            with Image.open(shots/f'{key}-{name}.png') as image:
                if image.size != (1280, 800):
                    raise ValueError('Resolución de control incorrecta')
                return image.convert('RGB')
        rest = load('reposo')
        if ImageChops.difference(rest, load('sin-capas')).getbbox():
            raise ValueError('Movimiento residual')
        def error(a, b):
            return sum(ImageStat.Stat(ImageChops.difference(a, b)).mean)/3
        baseline = error(rest, load('original'))
        layers = [error(rest, load(f'capa{i}')) for i in range(4)]
        motion = [error(load(f'viento{i}'), load('viento1')) for i in (4, 8)]
        if baseline > 1 or min(*layers, *motion) < 0.1 or not error(load('sombra'), load('inverso')):
            raise ValueError('Cambio de pintura o ausencia de movimiento')
        # La mitad superior excluye el suelo y las sombras proyectadas.
        def crown_x(image):
            mask = image.crop((0, 0, 1280, 400)).convert('L').point(lambda v: int(v < 195))
            pixels = mask.tobytes()
            columns = [sum(pixels[x::1280]) for x in range(1280)]
            return sum(x*n for x, n in enumerate(columns)) / sum(columns)
        center = crown_x(rest)
        shifts = [crown_x(load(name))-center for name in ('opuesto', 'viento1')]
        if not shifts[0] < 0 < shifts[1]:
            raise ValueError('La copa no sigue la dirección de la ráfaga')
        results[key] = dict(rest_mae=baseline, layers_mae=layers, motion_mae=motion, crown_shift_px=shifts)
    write(out/'review.json', dict(cases=results, captures={p.name:sha(p) for p in files},
                                  engine=(out/'review.log').read_text().splitlines()[:2]))


def movie(out):
    frames = out/'shots/movie'
    if len(list(frames.glob('*.jpg'))) != 420:
        raise ValueError('Secuencia incompleta')
    pipeline = ['gst-launch-1.0', '-q', 'multifilesrc', 'location=%04d.jpg', 'stop-index=419',
                'caps=image/jpeg,framerate=30/1', '!', 'jpegdec', '!', 'videoconvert',
                '!', 'video/x-raw,format=I420', '!', 'x264enc', 'speed-preset=fast',
                'pass=qual', 'quantizer=16', '!', 'h264parse', '!', 'mp4mux',
                '!', 'filesink', 'location=../../viento.mp4']
    subprocess.run(pipeline, cwd=frames, check=True, timeout=180)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    parser.add_argument('--optimized', type=Path, default=PRODUCTION/'ramillas-opt-01')
    parser.add_argument('--detail', type=Path, default=PRODUCTION/'ramillas-01')
    parser.add_argument('--video', action='store_true', help='Grabar 14 s con GStreamer y x264')
    args = parser.parse_args()
    build(args.output.resolve(), args.optimized, args.detail, args.video)
