"""Matriz acotada de preparación y exportación de robles."""
import multiprocessing
import os
import argparse
from concurrent.futures import ProcessPoolExecutor
import json
import subprocess
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from treegen.blueprints import load_instance, load_blueprint, resolve_blueprint
from treegen import oak_central_production, oak_centenarian_production, oak_young_production

PROFILES = {
    'centenario': ('consolidacion/centenario', oak_centenarian_production),
    'joven': ('roble-joven-volumen/joven-3100', oak_young_production),
    'maduro': ('consolidacion/maduro', oak_central_production),
    'espacial': ('consolidacion/espacial', oak_central_production),
    'hibrido': ('consolidacion/hibrido', oak_central_production),
}


def probe(task):
    profile, seed = task
    preset, module = PROFILES[profile]
    instance = load_instance(ROOT / f'presets/blueprints/{preset}.json')
    instance['seeds']['base'] = seed
    version = instance['blueprint_version']
    recipe = load_blueprint(ROOT / f'blueprints/roble_copa_ancha/{version}.json')
    resolved = resolve_blueprint(recipe, instance)
    row = dict(profile=profile, version=version, seeds=instance['seeds'], resolved=resolved['resolved_sha256'])
    try:
        model = module.prepare(resolved)
        row['triangles'] = model['ledger']['tree_projected_triangles']
        row['minimum_z'] = min(v[2] for panel in model['foliage'] for v in panel['vertices'])
        if row['triangles'] > 6999 or row['minimum_z'] < 0:
            raise ValueError('Presupuesto o suelo')
    except ValueError as error:
        row['error'] = str(error)
    return row


def export_case(task):
    profile, seed, directory = task
    preset, _ = PROFILES[profile]
    instance = load_instance(ROOT / f'presets/blueprints/{preset}.json')
    instance['seeds']['base'] = seed
    version = instance['blueprint_version']
    recipe = ROOT / f'blueprints/roble_copa_ancha/{version}.json'
    row = dict(profile=profile, version=version, seeds=instance['seeds'])
    request = directory / f'{profile}-{seed}.json'
    request.write_text(json.dumps(instance, indent=2))
    case = directory / f'{profile}-{seed}'
    try:
        result = subprocess.run([sys.executable, '-m', 'treegen', 'generate-blueprint', str(recipe),
                                 '--instance', str(request), '--output', str(case), '--no-render'],
                                cwd=ROOT, capture_output=True, text=True, timeout=180,
                                env=dict(os.environ, PYTHONPATH=str(ROOT / 'src')))
        if result.returncode:
            row['error'] = result.stderr[-1500:]
        else:
            manifest = json.loads(result.stdout)
            report = manifest['export_validation']
            row.update(triangles=report['triangles'], materials=len(report['materials']),
                       glb_sha256=report['glb_sha256'],
                       resolved=manifest['resolved_blueprint']['resolved_sha256'])
    except subprocess.TimeoutExpired:
        row['error'] = 'Tiempo máximo por caso agotado'
    return row


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--profile', choices=PROFILES, required=True)
    parser.add_argument('--export', type=Path, help='Exportar y validar los 30 GLB en una carpeta nueva')
    parser.add_argument('--start', type=int, choices=(0, 30), default=0,
                        help='Primera semilla de la matriz de referencia o de control')
    args = parser.parse_args()
    seeds = range(args.start, args.start + 30)
    failed = False
    if args.export:
        directory = args.export.resolve()
        directory.mkdir(parents=True, exist_ok=False)
        from concurrent.futures import ThreadPoolExecutor
        with ThreadPoolExecutor(max_workers=4) as workers:
            rows = workers.map(export_case, [(args.profile, seed, directory) for seed in seeds])
            for result in rows:
                failed |= 'error' in result
                print(json.dumps(result, ensure_ascii=False), flush=True)
        sys.exit(int(failed))
    with ProcessPoolExecutor(max_workers=5, mp_context=multiprocessing.get_context('spawn')) as pool:
        for result in pool.map(probe, [(args.profile, i) for i in seeds]):
            failed |= 'error' in result
            print(json.dumps(result, ensure_ascii=False), flush=True)
    sys.exit(int(failed))
