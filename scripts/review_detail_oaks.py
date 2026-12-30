"""F8. Reutilizar las cámaras y controles del estudio adaptativo sin moverlos."""
import argparse
import json
import os
from pathlib import Path

from adaptive_batch import ROOT, SEEDS, instance
from review_adaptive import LABELS
from review_oak_bark import read, render, sha, sheet, write
from review_oak_fullness import mask, gaps
from treegen.oak_crossed_evaluation import channels

NAMES = dict(b='B · Optimizado', c='C · Detalle anterior', d='D · Ramillas curvas')
OPTIMIZED = dict(b='B · Optimizado anterior', e='E · Ramillas optimizadas', d='D · Alta calidad')
VIEWS = ('frente', 'arriba', 'oblicua', 'lateral', 'abajo')


def load_tree(folder, age, seed, variant):
    key = f'{age}-{seed}-{variant}'
    path = folder/(key+'-batch')/key
    manifest = read(path/'manifest.json')
    request = instance(age, variant.upper())
    request['seeds']['base'] = seed
    diagnostics = read(folder/(key+'-plan')/'diagnostics.json')[key]
    if (read(path.parent/'batch.json')['status'] != 'completed'
            or manifest['resolved_blueprint']['instance_request'] != request
            or manifest['glb_sha256'] != sha(path/'tree.glb')
            or not all(manifest['export_validation']['checks'].values())
            or diagnostics['geometry'] != manifest['prepared_geometry_sha256']
            or diagnostics['triangles'] != manifest['metrics']['triangles']):
        raise ValueError('Falló la verificación de '+key)
    return key, path, manifest


def review(out, reference, age, seeds, report_only=False, *, detail=None):
    names = OPTIMIZED if detail else NAMES
    control_id, candidate = ('b','e') if detail else ('c','d')
    folder, old = out/age, reference/age
    baseline = read(old/'review.json')
    controls = {'b':old, 'c':old}
    if detail:
        controls['d'] = detail/age
    reports = {source: read(source/'godot.json') for source in set(controls.values())}
    settings = {source: read(source/'review.json') for source in reports}
    models, assets, shots, entries = {}, [], [], {}
    for seed in seeds:
        control_key = f'{age}-{seed}-{control_id}'
        cameras = [s for s in baseline['shots'] if s['only']==control_key]
        if {s['id'] for s in cameras} != set(LABELS):
            raise ValueError('Faltan cámaras del control')
        for variant in names:
            source = folder if variant == candidate else controls[variant]
            key, path, m = load_tree(source, age, seed, variant)
            prefix = Path(os.path.relpath(source, out)).as_posix()
            entries[key] = dict(folder=prefix, sha256=m['glb_sha256'], triangles=m['metrics']['triangles_by_material'],
                                groups=m['group_count'], shoots=m['budget']['shoots'], folds=m['budget'].get('folds',0),
                                error_m=m['export_validation']['maximum_contact_error_m'], views={})
            if variant == control_id:
                base = read(path/'prepared-canopy.json')
                control = m['resolved_blueprint']['source']
                _, rows, normals, _ = channels(path/'tree.glb')
            if variant != candidate:
                actual = [s for s in settings[source]['shots'] if s['only']==key]
                if actual != [dict(s, only=key) for s in cameras]:
                    raise ValueError('Cámaras de referencia distintas')
                continue
            tree = read(path/'prepared-canopy.json')
            if tree['wood'] != base['wood'] or tree['groups'] != base['groups']:
                raise ValueError('Cambio de madera o soportes '+key)
            _, current, new_normals, _ = channels(path/'tree.glb', foliage=tree['foliage'])
            if (m['resolved_blueprint']['source'] != control or current['Painted_Bark'] != rows['Painted_Bark']
                    or new_normals['Painted_Bark'] != normals['Painted_Bark']):
                raise ValueError('Cambio en referencia o madera '+key)
            models[key] = path/'tree.glb'
            assets.append(dict(id=key, resource='res://'+key+'.glb', metrics=dict(m['metrics'], foliage_size=1254)))
            shots.extend(dict(s, only=key) for s in cameras)
    if not report_only:
        render(folder, None, True, assets, shots, tones=True, models=models)
    godot = read(folder/'godot.json')
    if (not godot['passed'] or not all(report['passed'] for report in reports.values()) or read(folder/'review.json')['shots'] != shots
            or any(report[k] != godot[k] for report in reports.values() for k in ('godot','environment','msaa','renderer','video_adapter'))
            or {s['path'] for s in godot['captures']} != {f'{k}--{v}.png' for k in models for v in LABELS}):
        raise ValueError('Render incompleto o condiciones distintas')
    for key, row in entries.items():
        report = godot if key in models else reports[controls[key[-1]]]
        leaf = next(m for m in report['assets'][key]['materials'] if m['name']=='Painted_Foliage')
        if not leaf['tinted'] or sha(out/row['folder']/'godot'/(key+'.glb')) != row['sha256']:
            raise ValueError('Importación fuera de control '+key)
        for view in LABELS:
            path = out/row['folder']/'captures'/f'{key}--{view}.png'
            image = mask(path)
            if not image.getbbox():
                raise ValueError('Vista vacía '+str(path))
            if view in VIEWS:
                before = mask(old/'captures'/f'{key[:-1]}{control_id}--{view}.png')
                row['views'][view] = dict(area=image.histogram()[255], gap=gaps(before,image)['after'])
    write(folder/'results.json', dict(trees=entries, godot=godot['godot']['string'], renderer=godot['renderer'],
                                      captures=len(shots)))
    for view in LABELS:
        rows = []
        for seed in seeds:
            line = []
            for variant, label in names.items():
                key = f'{age}-{seed}-{variant}'
                item = entries[key]
                line.append((item['folder']+f'/captures/{key}--{view}.png',
                             f"{seed} / {label} / {sum(item['triangles'].values())} tris"))
            rows.append(line)
        sheet(out, folder/(view+'.jpg'), 3, rows)
    gallery(out, names)


def gallery(out, names=NAMES):
    entries = {}
    for age in SEEDS:
        path = out/age/'results.json'
        if path.exists():
            entries.update(read(path)['trees'])
    template = (ROOT/'scripts/adaptive_gallery.html').read_text()
    (out/'index.html').write_text(template.replace('/*TREES*/',json.dumps(entries))
          .replace('/*VIEWS*/',json.dumps(LABELS)).replace('/*LABELS*/null',json.dumps(names))
          .replace('Crecimiento y detalle', 'Ramillas optimizadas' if names == OPTIMIZED else 'Follaje de detalle'))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    parser.add_argument('age', choices=SEEDS)
    parser.add_argument('--reference', type=Path, default=ROOT/'artifacts/produccion/adaptativo-02')
    parser.add_argument('--detail', type=Path, help='Comparar B/E/D con el lote de alta calidad indicado')
    parser.add_argument('--pilot', action='store_true')
    parser.add_argument('--report-only', action='store_true')
    args = parser.parse_args()
    review(args.output.resolve(), args.reference.resolve(), args.age,
           (3100,) if args.pilot else SEEDS[args.age], args.report_only, detail=args.detail.resolve() if args.detail else None)
