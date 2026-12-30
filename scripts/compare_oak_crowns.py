"""Comparación A/B/C de maduro con las mismas semillas, luces y cámaras."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from check_oak_seeds import export_case
from review_pine_painted import read, write, sha

PROFILES = ('maduro', 'espacial', 'hibrido')
SEEDS = (3100, 5, 11, 22)


def generate(out):
    out.mkdir(parents=True, exist_ok=False)
    trees = out/'trees'
    trees.mkdir()
    tasks = [(p, s, trees) for s in SEEDS for p in PROFILES]
    batch = dict(status='running', cases=[])
    with ThreadPoolExecutor(max_workers=3) as pool:
        for row in pool.map(export_case, tasks):
            row['id'] = f"{row['profile']}-{row['seeds']['base']}"
            batch['cases'].append(row)
            write(trees/'batch.json', batch)
            print(row['id'], row.get('error', row.get('triangles')), flush=True)
    if any('error' in c for c in batch['cases']):
        batch['status'] = 'failed'
        write(trees/'batch.json', batch)
        raise ValueError('Revisar los fallos individuales del lote')
    batch['status'] = 'completed'
    write(trees/'batch.json', batch)


def review(out):
    from verify_oak_central_family import review as capture
    from foliage_evidence import sheet
    from PIL import Image, ImageChops
    from treegen.oak_growth import sample
    import math
    batch = read(out/'trees/batch.json')
    names = [f'{p}-{s}' for s in SEEDS for p in PROFILES]
    if batch['status'] != 'completed' or [r['id'] for r in batch['cases']] != names:
        raise ValueError('Matriz A/B/C incompleta')
    rows = {}
    for row in batch['cases']:
        name = row['id']
        path = out/'trees'/name
        manifest = read(path/'manifest.json')
        report = manifest['export_validation']
        if not (all(report['checks'].values()) and row['triangles'] <= 6999 and row['materials'] == 2
                and report['glb_sha256'] == sha(path/'tree.glb') == row['glb_sha256']):
            raise ValueError(name)
        structure = read(path/'base-reference.json')
        branches = structure['branches']
        points = {b['id']: b['points'] for b in branches}
        if row['profile'] == 'maduro':
            protected = [b for b in branches if b['order'] <= 1 and b['role'] != 'central_crown_support']
        elif row['profile'] == 'hibrido':
            if protected != [b for b in branches if b['order'] <= 1 and b['role'] != 'central_crown_support']:
                raise ValueError('Primarias alteradas')
        error = max(math.dist(b['points'][0], sample(points[b['parent_id']], b['parent_t'])[0])
                    for b in branches if b['parent_id'] is not None)
        if error > 1e-5:
            raise ValueError(f'Rama desconectada {name} ({error})')
        rows[name] = dict(row, joint_error_m=error, colonization=structure.get('colonization'))
    capture(out, compare_coverage=True)
    for name, entry in rows.items():
        entry['pixels_changed'] = {}
        for view in ('near', 'medium', 'far'):
            a,b = [Image.open(out/'captures'/f'{name}--{view}{suffix}.png').convert('RGB')
                   for suffix in ('', '-original')]
            diff = ImageChops.difference(a,b).convert('L')
            entry['pixels_changed'][view] = diff.width*diff.height - diff.histogram()[0]
    if not any(c['pixels_changed']['far'] for c in rows.values()):
        raise ValueError('Sin efecto visible a distancia')
    for label, views in [('overview', ['perspective','top']), ('wood', ['wood-perspective']),
                         ('distance', ['far-original','far'])]:
        sheet(out, out/(label+'.jpg'), 3,
              [[(f'captures/{p}-{s}--{v}.png', f'{p} {s} | {v}') for p in PROFILES]
               for s in SEEDS for v in views])
    result = read(out/'verification.json')
    result.update(passed=True, technical_audit='completed', cases=rows)
    write(out/'verification.json', result)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--stage', choices=['generate', 'review'], required=True)
    args = parser.parse_args()
    (generate if args.stage == 'generate' else review)(args.output.resolve())
