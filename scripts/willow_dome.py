"""S2. Ensayo del sauce completo frente al adulto 1.1.0."""
import argparse
from pathlib import Path
from willow_cascade import ROOT, export, review, read, write, sha
from treegen.willow_dome import VERSION


def build(out):
    recipe = read(ROOT/'configs/verification/willow-dome.json')
    out.mkdir(parents=True)
    project = out/'godot'
    project.mkdir()
    cases = dict(export(out,project,p,dome=recipe) for p in
                 ('pilot.json','control-01.json','control-02.json','control-03.json'))
    write(out/'branches.json',cases)
    write(project/'cameras.json',{s:{k:c[k] for k in ('center','yaw','whole')} for s,c in cases.items()})


def evaluate(out, video):
    from PIL import Image, ImageChops, ImageStat
    from treegen.blueprints import canonical_hash
    from treegen.oak_wind import xyz
    from treegen.oak_wind_evaluation import read_channels
    cases = read(out/'branches.json')
    shots = out/'shots'
    paths = sorted(shots.glob('*.png'))
    if len(paths) != 71 or set(cases) != {'7100','7101','7102','7103'}:
        raise ValueError('Faltan vistas o controles')
    for seed,case in cases.items():
        data = read(out/seed/'sample.json')
        if canonical_hash(data) != case['sample'] or data['version'] != VERSION:
            raise ValueError('Modelo preparado alterado')
        for variant in ('foliage','reference'):
            for key,suffix in [('glb','glb'),('attributes','wind')]:
                if sha(out/'godot'/f'{seed}-{variant}.{suffix}') != case[variant][key]:
                    raise ValueError('Archivo del visor alterado')
        wood,_ = read_channels(out/'godot'/f'{seed}-foliage.wind')
        branches = data['structure']['branches']
        roots = [xyz(p) for b,m in zip(branches,data['wood'],strict=True)
                 if b['role']=='root' for p in m['vertices']]
        if len(roots) != 75 or any(any(wood[p]) for p in roots):
            raise ValueError('Raíces móviles')
        case['height_m'] = max(p[2] for m in data['wood'] for p in m['vertices'])
        case['lowest_card_m'] = min(p[2] for m in data['foliage'] for p in m['vertices'])
        if (abs(case['height_m']-10) > .00001 or case['lowest_card_m'] < .05
                or min(p[2] for m in data['wood'] for p in m['vertices']) != 0):
            raise ValueError('Altura o apoyo inválidos')
        def frame(key):
            with Image.open(shots/(seed+'-'+key+'.png')) as image:
                if image.size != (1280,800):
                    raise ValueError('Resolución incorrecta')
                return image.convert('RGB')
        def difference(a,b):
            return sum(ImageStat.Stat(ImageChops.difference(frame(a),frame(b))).mean)/3
        if difference('boveda-frente','apagado') != 0:
            raise ValueError('Movimiento con todas las capas apagadas')
        motion = {k:difference('viento',k) for k in ('apagado','inverso','tarde')}
        if min(motion.values()) < .1 or difference('boveda-frente','boveda-madera') < 1:
            raise ValueError('Falta respuesta al viento o al selector de madera')
        case['wind'].update(rest_identical=True,motion_mae=motion,static_root_vertices=len(roots))
    sources = [Path(__file__).resolve(),ROOT/'scripts/willow_cascade.py',ROOT/'scripts/oak_wind.py',
               ROOT/'blender/export_willow_cascade.py',ROOT/'configs/verification/willow-dome.json',
               *(ROOT/'src/treegen'/p for p in ('willow_cascade.py','willow_dome.py','willow_wind.py',
                                                'willow.py','willow_v2.py','oak_wind.py','oak_wind_evaluation.py'))]
    for directory in ('wind','willow'):
        sources.extend(p for p in (ROOT/'godot'/directory).iterdir() if p.is_file() and p.suffix != '.uid')
    write(out/'verification.json',dict(version=VERSION,recipe=read(ROOT/'configs/verification/willow-dome.json'),
          cases=cases,sources={str(p.relative_to(ROOT)):sha(p) for p in sorted(sources)},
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
