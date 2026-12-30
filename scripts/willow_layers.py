"""S3–S5. Exportar y comparar Bóveda y las dos calidades del sauce."""
import argparse
import os
from pathlib import Path
import shutil

from PIL import Image, ImageChops, ImageStat
from willow_cascade import ROOT, BLENDER, generate, read, write, sha, write_attributes, review
from treegen.blueprints import load_blueprint, load_instance, resolve_blueprint, canonical_hash
from treegen.oak_crossed_evaluation import channels, validate_wood_faces
from treegen.oak_detail_evaluation import contacts
from treegen.oak_wind import xyz
from treegen.oak_wind_evaluation import audit, read_channels
from treegen import willow_dome, willow_layers, willow_openings
from treegen.willow_wind import dome_attributes, layers_attributes

VARIANTS = ('dome','optimized','detail')
PAIRS = ('optimized','detail','open-optimized','open-detail')
RECIPES = ROOT/'configs/verification'


def inspect(folder, project, data, variant, recipe, resources, atlas, openings=None):
    key = folder.name+'-'+variant
    target = project/(key+'.glb')
    shutil.copyfile(folder/'models'/variant/'tree.glb',target)
    bounds = data['budget']
    doc,rows,_,images = channels(target,foliage=data['foliage'])
    triangles = {k:len(v) for k,v in rows.items()}
    if (triangles != dict(Painted_Bark=bounds['wood'],Painted_Foliage=bounds['triangles']-bounds['wood'])
            or sha(target) != sha(folder/'repeat'/variant/'tree.glb')
            or sorted(images) != sorted(resources[k]['sha256'] for k in ('bark','foliage'))
            or len(doc['materials']) != 2 or not all(m['doubleSided'] for m in doc['materials'])):
        raise ValueError('Exportación de sauce incorrecta '+key)
    for i,(material,meshes) in enumerate([('Painted_Bark',data['wood']),('Painted_Foliage',data['foliage'])]):
        validate_wood_faces(rows[material],[(m,i,m['uv']) for m in meshes])
    wind = project/(key+'.wind')
    weights = dome_attributes(data) if variant=='dome' else layers_attributes(data,recipe,openings=openings)
    write_attributes(wind,*weights)
    wood,_ = read_channels(wind)
    roots = [xyz(p) for b,m in zip(data['structure']['branches'],data['wood'],strict=True)
             if b['role']=='root' for p in m['vertices']]
    z = [p[2] for m in data['wood'] for p in m['vertices']]
    low = min(p[2] for m in data['foliage'] for p in m['vertices'])
    if (len(roots)!=75 or any(any(wood[p]) for p in roots)
            or min(z)!=0 or abs(max(z)-10)>1e-5 or low<.05):
        raise ValueError('Altura, apoyo o raíces móviles en '+key)
    return dict(geometry=canonical_hash(data),glb=sha(target),attributes=sha(wind),repeat=True,
                triangles=triangles,budget=bounds,height_m=max(z),lowest_card_m=low,static_roots=len(roots),
                contact=contacts(rows,data['foliage'],data['groups'],atlas),wind=audit(wind,data,rows))


def build(out, *, s5=False):
    source,recipe = [read(RECIPES/f'willow-{k}.json') for k in ('dome','layers')]
    openings = read(RECIPES/'willow-openings.json') if s5 else None
    if s5:
        willow_openings.validate(openings,willow_layers.VERSION)
    variants = PAIRS if s5 else VARIANTS
    for q in VARIANTS[1:]:
        willow_layers.budget(recipe,q)
    blueprint = load_blueprint(ROOT/'blueprints/sauce_colgante/1.1.0.json')
    project = out/'godot'
    out.mkdir(parents=True)
    project.mkdir()
    cases = {}
    for name in ('pilot','control-01','control-02','control-03'):
        request = load_instance(ROOT/f'presets/blueprints/sauce-revision/{name}.json')
        resolved = resolve_blueprint(blueprint,request)
        seed = str(request['seeds']['base'])
        folder = out/seed
        folder.mkdir()
        models = {}
        for key in variants:
            if key == 'dome':
                models[key] = willow_dome.prepare(resolved,source)
            else:
                models[key] = willow_layers.prepare(resolved,source,recipe,key.removeprefix('open-'),
                                openings=openings if key.startswith('open-') else None)
        for variant,data in models.items():
            write(folder/(variant+'.json'),data)
        for batch in ('models','repeat'):
            (folder/batch).mkdir()
            generate([os.environ.get('BLENDER_BIN',BLENDER),'--background','-noaudio','--factory-startup',
                      '--threads','1','--python-exit-code','1','--python',ROOT/'blender/export_willow_cascade.py',
                      '--','--openings' if s5 else '--layers',folder/batch],folder/(batch+'.log'),dict(os.environ))
        resources = resolved['resources']
        atlas = Image.open(ROOT/resources['foliage']['path']).convert('RGBA')
        cases[seed] = dict(request=request,source=resolved['resolved_sha256'],blender=read(folder/'models/blender.json'))
        for variant,data in models.items():
            cases[seed][variant] = inspect(folder,project,data,variant,recipe,resources,atlas,
                                         openings if variant.startswith('open-') else None)
        print('Verificado en Blender',seed,flush=True)
    write(out/'branches.json',cases)
    write(project/'cameras.json',{s:dict(center=[0,5.35,0],yaw=0.,whole=True,variants=variants,
          triangles=[c[k]['budget']['triangles'] for k in variants]) for s,c in cases.items()})


def evaluate(out, video, *, s5=False):
    from treegen.willow_openings_evaluation import measure, compare
    variants = PAIRS if s5 else VARIANTS
    cases = read(out/'branches.json')
    shots = out/'shots'
    paths = sorted(shots.glob('*.png'))
    if (len(paths)!=4+4*len(variants)*(23 if s5 else 11) or set(cases)!={'7100','7101','7102','7103'}
            or not all((shots/(k+'.png')).is_file() for k in ('calidades','anterior','detalle','panel'))):
        raise ValueError('Faltan vistas de control del sauce')
    for seed,case in cases.items():
        for variant in variants:
            model = read(out/seed/(variant+'.json'))
            key = seed+'-'+variant
            record = case[variant]
            if (canonical_hash(model)!=record['geometry'] or
                    sha(out/'godot'/(key+'.glb'))!=record['glb'] or
                    sha(out/'godot'/(key+'.wind'))!=record['attributes']):
                raise ValueError('Modelo alterado '+key)
            frames = {}
            for label in ('frente','perfil','dorso','copa','madera','sombra','cerca','apagado','viento','inverso','tarde'):
                with Image.open(shots/f'{key}-{label}.png') as frame:
                    if frame.size!=(1280,800):
                        raise ValueError('Resolución incorrecta '+key)
                    frames[label] = frame.convert('RGB')
            def diff(a,b):
                return sum(ImageStat.Stat(ImageChops.difference(frames[a],frames[b])).mean)/3
            motion = {k:diff('viento',k) for k in ('apagado','inverso','tarde')}
            if diff('frente','apagado')!=0 or min(motion.values())<.1 or diff('frente','madera')<1:
                raise ValueError('Revisar el viento o el selector de madera '+key)
            record['wind'].update(rest_identical=True,motion_mae=motion)
            if s5:
                record['visibility'] = measure(shots,key)
        if s5:
            case['comparison'] = {q:compare(case[q]['visibility'],case['open-'+q]['visibility'])
                                  for q in ('optimized','detail')}
    sources = [Path(__file__).resolve(),ROOT/'scripts/willow_cascade.py',ROOT/'scripts/oak_wind.py',
               ROOT/'blender/export_willow_cascade.py',RECIPES/'willow-dome.json',RECIPES/'willow-layers.json',
               *(ROOT/'src/treegen'/p for p in ('willow_layers.py','willow_cascade.py','willow_dome.py',
                   'willow_wind.py','willow.py','willow_v2.py','oak_wind.py','oak_wind_evaluation.py'))]
    metadata = dict(version=willow_layers.VERSION,recipe=read(RECIPES/'willow-layers.json'))
    sources.extend([ROOT/'src/treegen/willow_openings.py',ROOT/'src/treegen/willow_openings_evaluation.py'])
    if s5:
        sources.append(RECIPES/'willow-openings.json')
        metadata.update(version=willow_openings.VERSION,openings=read(RECIPES/'willow-openings.json'))
    for directory in ('wind','willow'):
        sources.extend(p for p in (ROOT/'godot'/directory).iterdir() if p.is_file() and p.suffix!='.uid')
    write(out/'verification.json',dict(**metadata,
          master=read(RECIPES/'willow-dome.json'),cases=cases,
          sources={str(p.relative_to(ROOT)):sha(p) for p in sorted(sources)},
          godot=(out/'review.log').read_text().splitlines()[:2],
          captures={p.name:sha(p) for p in paths},video=sha(out/'viento.mp4') if video else None,
          artistic_acceptance='pending-user'))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output',type=Path)
    parser.add_argument('--video',action='store_true',help='Grabar 14 segundos con GStreamer')
    parser.add_argument('--s5',action='store_true',help='Comparar S4 con los claros de S5 en ambas calidades')
    args = parser.parse_args()
    dest = args.output.resolve()
    build(dest,s5=args.s5)
    review(dest,args.video,PAIRS if args.s5 else VARIANTS)
    evaluate(dest,args.video,s5=args.s5)
