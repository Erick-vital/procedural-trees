"""F4: planes propuestos por Codex en el chat, inspeccionables y reproducibles."""
import copy
import hashlib
import json
import os
import shutil
import subprocess
import sys
from .catalog import contract
from .evaluation import validate_result
from pathlib import Path

from .blueprints import (ROOT, StrictValidator, _load, _rule, canonical_hash,
                         load_blueprint, resolve_blueprint, _schema, _validate)
from .runner import timestamp, write_json, execute_blueprint

VERSION = '1.0.0'
MAX_TREES = 30


def response_schema(blueprint):
    """Contrato derivado de la receta explícita, nunca de texto del modelo."""
    return {
        'type': 'object', 'additionalProperties': False,
        'required': ['profile', 'changes', 'explanation'],
        'properties': {
            'profile': {'type': 'string', 'enum': list(blueprint['profiles'])},
            'changes': {'type': 'array', 'maxItems': len(blueprint['editable_ranges']),
                        'items': {'type': 'object', 'additionalProperties': False,
                                  'required': ['path', 'value'], 'properties': {
                                      'path': {'type': 'string', 'enum': list(blueprint['editable_ranges'])},
                                      'value': {'type': 'number'}}}},
            'explanation': {'type': 'string', 'minLength': 1, 'maxLength': 4000}}}


def resolve_response(blueprint, seeds, response):
    _validate(StrictValidator(response_schema(blueprint)), response)
    overrides, seen = {}, set()
    for change in response['changes']:
        path, value = change['path'], change['value']
        if path in seen:
            raise ValueError(f'Parámetro duplicado: {path}')
        seen.add(path)
        _validate(StrictValidator(_rule(path, _schema(blueprint))), value)
        target = overrides
        parts = path.split('.')
        for part in parts[:-1]:
            target = target.setdefault(part, {})
        target[parts[-1]] = value
    instance = {'schema_version': blueprint['schema_version'], 'blueprint_id': blueprint['id'],
                'blueprint_version': blueprint['version'], 'profile': response['profile'],
                'seeds': copy.deepcopy(seeds), 'overrides': overrides}
    return instance, resolve_blueprint(blueprint, instance)


def plan_schema(blueprint):
    return {
        'type': 'object', 'additionalProperties': False,
        'required': ['version', 'request', 'origin', 'cases'],
        'properties': {
            'version': {'const': VERSION},
            'request': {'type': 'string', 'minLength': 1, 'maxLength': 8192},
            'origin': {'enum': ['codex-session', 'saved-response']},
            'cases': {'type': 'array', 'minItems': 1, 'maxItems': MAX_TREES,
                      'items': {'type': 'object', 'additionalProperties': False,
                                'required': ['id', 'seeds', 'proposal'], 'properties': {
                                    'id': {'type': 'string', 'pattern': '^[a-z][a-z0-9-]{0,63}$'},
                                    'seeds': {'type': 'object'},
                                    'proposal': response_schema(blueprint)}}}}}


def resolve_plan(blueprint, document):
    _validate(StrictValidator(plan_schema(blueprint)), document)
    if not document['request'].strip():
        raise ValueError('Solicitud vacía')
    cases, seen = [], set()
    for row in document['cases']:
        if row['id'] in seen:
            raise ValueError(f'Identificador repetido: {row["id"]}')
        seen.add(row['id'])
        instance, resolved = resolve_response(blueprint, row['seeds'], row['proposal'])
        cases.append({'id': row['id'], 'instance': instance,
                      'resolved_sha256': resolved['resolved_sha256']})
    return cases


def dependencies(blueprint):
    # Incluir los módulos de geometría compartidos y los adaptadores importados.
    paths = [p for folder, pattern in (('src/treegen', '*.py'), ('blender', '*.py'),
                                      ('schemas', '*.json')) for p in (ROOT / folder).glob(pattern)]
    if contract(blueprint['schema_version']).production:
        paths.append(ROOT / blueprint['parameters']['base']['preset'])
    if blueprint['schema_version'] == '1.10':
        from .oak_adaptive_production import source_path
        paths.append(source_path(blueprint))
    return {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(paths)}


def diagnose(blueprint, cases, output):
    version = blueprint['schema_version']
    if version == '1.0':
        raise ValueError('RF3 requiere tres materiales y es incompatible con F4')
    if version == '1.1':
        for row in cases:
            budget = resolve_blueprint(blueprint, row['instance'])['budget_upper_bound']
            if budget['triangles_max'] > 6999:
                raise ValueError(f"{row['id']}: la topología fija del pino excede el presupuesto F4")
        return {'scope': 'fixed-topology'}
    if version in ('1.3', '1.4'):
        return {'scope': 'contract-only'}
    diagnostics = {}
    for row in cases:
        try:
            result = subprocess.run(
                [sys.executable, '-m', 'treegen.preflight'], cwd=ROOT,
                env=dict(os.environ, PYTHONPATH=str(ROOT / 'src')),
                input=json.dumps([blueprint, row['instance']]), text=True, capture_output=True,
                timeout=blueprint['limits']['generation_seconds'])
            detail = json.loads(result.stdout) if not result.returncode else {
                'error': result.stderr[-1000:] or f'Proceso terminado ({result.returncode})'}
        except subprocess.TimeoutExpired:
            detail = {'error': 'Tiempo de preparación agotado'}
        diagnostics[row['id']] = detail
        write_json(output / 'diagnostics.json', diagnostics)
    failed = [key for key, detail in diagnostics.items() if 'error' in detail]
    if failed:
        raise ValueError('Preparación rechazada, consultar diagnostics.json: ' + ', '.join(failed))
    return {'scope': 'python-geometry', 'sha256': canonical_hash(diagnostics)}


def prepare_plan(blueprint, document, output):
    """Valida TODOS los ejemplares antes de Blender y congela entradas/procedencia."""
    output = Path(output).resolve()
    output.mkdir(parents=True, exist_ok=False)
    report = {'version': VERSION, 'status': 'running', 'started_at': timestamp(),
              'workflow': 'codex-in-repository', 'independent_model_call': False}
    write_json(output / 'plan.json', report)
    try:
        blueprint = load_blueprint(blueprint) if isinstance(blueprint, (str, Path)) else blueprint
        document = _load(document) if isinstance(document, (str, Path)) else document
        write_json(output / 'blueprint.json', blueprint)
        write_json(output / 'request.json', document)
        cases = resolve_plan(blueprint, document)
        write_json(output / 'resolved.json', cases)
        report['dependencies_sha256'] = dependencies(blueprint)
        report['preflight'] = diagnose(blueprint, cases, output)
        report.update(status='completed', count=len(cases), origin=document['origin'],
                      origin_is_declared=True, blueprint_sha256=canonical_hash(blueprint),
                      request_sha256=canonical_hash(document), resolved_sha256=canonical_hash(cases))
    except Exception as exc:
        report.update(status='failed', error={'type': type(exc).__name__, 'message': str(exc)})
        raise
    finally:
        report['finished_at'] = timestamp()
        report['files_sha256'] = {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                                  for p in output.iterdir() if p.is_file() and p.name != 'plan.json'}
        report['sources_sha256'] = {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
                                    for p in (Path(__file__), ROOT / 'src/treegen/blueprints.py')}
        write_json(output / 'plan.json', report)
    return report


def load_plan(directory):
    directory = Path(directory)
    report = _load(directory / 'plan.json')
    if report.get('status') != 'completed' or report.get('version') != VERSION:
        raise ValueError('Plan F4 no completado o versión desconocida')
    for name in ('blueprint.json', 'request.json', 'resolved.json'):
        if hashlib.sha256((directory / name).read_bytes()).hexdigest() != report['files_sha256'][name]:
            raise ValueError(f'Plan F4 alterado: {name}')
    blueprint, document = _load(directory / 'blueprint.json'), _load(directory / 'request.json')
    cases = resolve_plan(blueprint, document)
    if cases != _load(directory / 'resolved.json') or canonical_hash(cases) != report['resolved_sha256']:
        raise ValueError('Resolución F4 distinta de las entradas')
    if canonical_hash(blueprint) != report['blueprint_sha256'] or canonical_hash(document) != report['request_sha256']:
        raise ValueError('Entradas F4 distintas del manifiesto')
    if 'dependencies_sha256' in report:
        if dependencies(blueprint) != report['dependencies_sha256']:
            raise ValueError('Dependencias o preset de crecimiento distintos del plan')
        if report['preflight']['scope'] == 'python-geometry':
            if canonical_hash(_load(directory / 'diagnostics.json')) != report['preflight']['sha256']:
                raise ValueError('Diagnóstico de geometría alterado')
    return blueprint, document, cases


def reuse(previous, target, row, render):
    manifest = json.loads((previous / 'manifest.json').read_text())
    if (manifest['resolved_blueprint']['resolved_sha256'] != row['resolved_sha256']
            or (render and not manifest.get('required_views'))):
        raise ValueError('Resultado anterior incompatible con el plan')
    validate_result(previous)
    target.mkdir()
    for name in ['manifest.json', *manifest['files_sha256']]:
        source = previous / name
        if source.is_symlink() or source.name != name:
            raise ValueError('Artefacto previo inválido')
        shutil.copy2(source, target / name)
    # Estas recetas verifican la madera contra la exportación intermedia RF3.
    if row['instance']['schema_version'] in ('1.3', '1.4'):
        reference = previous / 'reference'
        if reference.is_symlink():
            raise ValueError('Referencia histórica inválida')
        (target / 'reference').mkdir()
        for name in ('manifest.json', 'tree.glb'):
            if (reference / name).is_symlink():
                raise ValueError('Archivo de referencia inválido')
            shutil.copy2(reference / name, target / 'reference' / name)
    validate_result(target)
    return manifest


def execute_plan(directory, output, render=False, timeout=120, resume_from=None):
    """Reproduce un plan congelado sin consultar ningún modelo; fallo detiene el lote."""
    blueprint, document, cases = load_plan(directory)
    plan = _load(Path(directory) / 'plan.json')
    if 'dependencies_sha256' not in plan:
        raise ValueError('Plan histórico sin dependencias congeladas. Preparar de nuevo en otra carpeta')
    diagnostics = (_load(Path(directory) / 'diagnostics.json')
                   if plan['preflight']['scope'] == 'python-geometry' else {})
    plan_id = canonical_hash(plan)
    completed = set()
    if resume_from:
        prior = _load(Path(resume_from) / 'batch.json')
        if prior.get('plan_sha256') != plan_id:
            raise ValueError('El lote anterior pertenece a otro plan')
        completed = {c['id'] for c in prior['cases'] if c['status'] == 'completed'}
    output = Path(output).resolve()
    output.mkdir(parents=True, exist_ok=False)
    report = {'version': VERSION, 'status': 'running', 'started_at': timestamp(),
              'request_sha256': canonical_hash(document), 'cases': [],
              'plan_sha256': plan_id, 'triangle_limit': blueprint['limits']['triangles'] if blueprint['schema_version']=='1.10' else 6999, 'material_limit': 2, 'model_called': False}
    write_json(output / 'batch.json', report)
    try:
        for row in cases:
            case = {'id': row['id'], 'status': 'running', 'instance': row['instance']}
            report['cases'].append(case)
            write_json(output / 'batch.json', report)
            name = row['id']
            if dependencies(blueprint) != plan['dependencies_sha256']:
                raise ValueError('Dependencias modificadas durante la ejecución')
            if name in completed:
                result = reuse(Path(resume_from) / name, output / name, row, render)
                case['reused_from'] = str(Path(resume_from).resolve())
            else:
                result = execute_blueprint(blueprint, row['instance'], output / name, render, timeout)
            if diagnostics:
                expected = diagnostics[name]
                if (expected['triangles'] != result['metrics']['triangles']
                        or expected.get('geometry') != result.get('prepared_geometry_sha256')):
                    raise ValueError('Geometría distinta del diagnóstico previo')
            case.update(triangles=result['metrics']['triangles'], glb_sha256=result['glb_sha256'],
                        materials=len(result['metrics']['triangles_by_material']))
            if case['triangles'] > report['triangle_limit'] or case['materials'] > 2:
                raise ValueError(f'{row["id"]}: excede presupuesto F4 ({report["triangle_limit"]} tris/dos materiales)')
            case['status'] = 'completed'
            write_json(output / 'batch.json', report)
        report['status'] = 'completed'
    except Exception as exc:
        if report['cases'] and report['cases'][-1]['status'] == 'running':
            report['cases'][-1]['status'] = 'failed'
        report.update(status='failed', error={'type': type(exc).__name__, 'message': str(exc)})
        raise
    finally:
        report['finished_at'] = timestamp()
        write_json(output / 'batch.json', report)
    return report
