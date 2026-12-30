"""Auditoría explícita de planes que requieren Geometry Nodes para conocer la malla."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'src'))
from treegen.blueprints import canonical_hash, _load
from treegen.language import load_plan
from treegen.runner import timestamp, write_json


def audit(plan, output):
    blueprint, document, rows = load_plan(plan)
    metadata = _load(plan/'plan.json')
    if metadata.get('preflight', {}).get('scope') != 'contract-only':
        raise ValueError('Se requiere un plan nuevo de roble pintado con Geometry Nodes')
    output.mkdir(parents=True, exist_ok=False)
    requests = output / '_requests'
    requests.mkdir()
    batch = dict(status='running', started_at=timestamp(), plan_sha256=canonical_hash(metadata),
                 request_sha256=canonical_hash(document), cases=[], triangle_limit=6999,
                 material_limit=2, model_called=False, mode='audit')
    for row in rows:
        name = row['id']
        request = requests / (name+'.json')
        write_json(request, row['instance'])
        case = dict(id=name, instance=row['instance'], status='running')
        batch['cases'].append(case)
        write_json(output/'batch.json', batch)
        try:
            command = [sys.executable, '-m', 'treegen', 'generate-blueprint', str(plan/'blueprint.json'),
                       '--instance', str(request), '--output', str(output/name), '--no-render']
            run = subprocess.run(command, cwd=ROOT, env=dict(os.environ, PYTHONPATH=str(ROOT/'src')),
                                 capture_output=True, text=True, timeout=180)
            if run.returncode:
                raise ValueError(run.stderr[-1500:] or f'Proceso terminado ({run.returncode})')
            manifest = json.loads(run.stdout)
            result = manifest['export_validation']
            case.update(triangles=result['triangles'], materials=len(result['materials']),
                        glb_sha256=result['glb_sha256'])
            if manifest['resolved_blueprint']['resolved_sha256'] != row['resolved_sha256']:
                raise ValueError('Resolución distinta del plan')
            if case['triangles'] > 6999 or case['materials'] > 2:
                raise ValueError('Presupuesto F4 excedido')
            case['status'] = 'completed'
        except (ValueError, subprocess.TimeoutExpired) as exc:
            case.update(status='failed', error=str(exc))
        write_json(output/'batch.json', batch)
    passed = all(c['status']=='completed' for c in batch['cases'])
    batch.update(status='completed' if passed else 'failed', finished_at=timestamp())
    write_json(output/'batch.json', batch)
    return passed


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('plan', type=Path)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    sys.exit(0 if audit(args.plan.resolve(), args.output.resolve()) else 1)
