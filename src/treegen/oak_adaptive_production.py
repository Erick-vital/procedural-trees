"""Contrato 1.10. El presupuesto experimental solo pertenece a las variantes de detalle."""
import copy
import json
from pathlib import Path

from .blueprints import canonical_hash, load_blueprint, resolve_blueprint
from .catalog import contract
from .contracts import ROOT
from . import oak_detail

# Versión -> receta con pigmento, calidad y techo del árbol completo.
RECIPES = {
    f'4.{age*2+detail}.0': (f'3.{21+age}.0', quality, limit)
    for age in range(3)
    for detail, (quality, limit) in enumerate((('optimizado', 6999), ('detalle', 12000)))
}

RECIPES.update({v: RECIPES[src] for v, src in oak_detail.VERSIONS.items()})


def source_path(recipe):
    version = recipe['version']
    if version not in RECIPES:
        raise ValueError('Receta adaptativa no registrada')
    return ROOT / 'blueprints/roble_copa_ancha' / (RECIPES[version][0] + '.json')


def source_recipe(recipe):
    path = source_path(recipe)
    source = load_blueprint(path)
    if source['version'] != path.stem or source['id'] != recipe['id'] or source['schema_version'] == '1.10':
        raise ValueError('Referencia de crecimiento incompatible')
    return source


def check_parameters(parameters, blueprint):
    source = source_recipe(blueprint)
    version, quality, limit = RECIPES[blueprint['version']]
    base = source['parameters']['base']
    expected = dict(source_version=version, height_m=base['height_m'], preset=base['preset'])
    if blueprint['version'] in oak_detail.VERSIONS:
        oak_detail.atlas_for(blueprint['resources'], source['resources'])
        representation = oak_detail.REPRESENTATION
    else:
        if blueprint['resources'] != source['resources']:
            raise ValueError('Recursos distintos de la referencia adaptativa')
        representation = 'adaptive-crossed@1.0.0'
    if (parameters['base'] != expected or parameters['canopy']['quality'] != quality
            or blueprint['limits']['triangles'] != limit or blueprint['components']['representation'] != representation
            or blueprint['appearance'] != source['appearance'] or set(blueprint['profiles']) != {quality}
            or blueprint['profiles'][quality]['validation']['status'] != 'experimental'):
        raise ValueError('Calidad, presupuesto o recursos incompatibles con la receta adaptativa')
    return dict(triangles_min=10000 if limit == 12000 else 1, triangles_max=limit,
                materials_max=2, groups_max=720, branches_max=360, trials_per_bud=10)


def resolve(blueprint, instance, name, profile, defaults, parameters, budget):
    source = source_recipe(blueprint)
    request = dict(instance, schema_version=source['schema_version'], blueprint_version=source['version'],
                   profile=source['default_profile'], overrides={})
    parent = resolve_blueprint(source, request)
    result = dict(resolved_version='1.10', blueprint_id=blueprint['id'], blueprint_version=blueprint['version'],
                  blueprint_sha256=canonical_hash(blueprint), blueprint_definition=copy.deepcopy(blueprint),
                  instance_request=copy.deepcopy(instance), profile=name, parameters=copy.deepcopy(parameters),
                  profile_validation_claim=copy.deepcopy(profile['validation']),
                  parameters_differ_from_profile=parameters != defaults, source=parent,
                  base_spec=dict(parent['base_spec'], algorithm='adaptive-oak', algorithm_version='1.0.0',
                                 schema_version='adaptive-oak-1.0', parameters=parameters['base']),
                  base_seeds=parent['base_seeds'], canopy_spec=dict(parameters['canopy'], version='1.0.0'),
                  paint_seed=parent['paint_seed'], resources=copy.deepcopy(blueprint['resources']), appearance=parent['appearance'],
                  limits=copy.deepcopy(blueprint['limits']), budget_upper_bound=budget)
    if blueprint['version'] in oak_detail.VERSIONS:
        result['canopy_spec']['representation'] = oak_detail.REPRESENTATION
    result['resolved_sha256'] = canonical_hash(result)
    return result


def prepare(resolved):
    from .oak_adaptive import grow
    frozen = dict(resolved)
    if frozen.pop('resolved_sha256') != canonical_hash(frozen):
        raise ValueError('Resolución adaptativa alterada')
    source = resolved['source']
    parent = contract(source['resolved_version']).producer().prepare(source)
    model = grow(parent, resolved)
    if resolved['blueprint_version'] in oak_detail.VERSIONS:
        return oak_detail.crown(model, resolved, parent.get('central_protection'))
    return model


def inspect_export(directory, manifest, resolved):
    from PIL import Image
    from .evaluation import validate_glb
    from .oak_crossed_evaluation import channels, validate_wood_faces
    from .oak_foliage_evaluation import audit_contacts
    folder = Path(directory)
    path = folder / 'tree.glb'
    data = json.loads((folder / 'prepared-canopy.json').read_text())
    if (canonical_hash(data) != manifest['prepared_geometry_sha256']
            or data['resolved_sha256'] != resolved['resolved_sha256']):
        raise ValueError('Preparación adaptativa alterada')
    bounds = resolved['budget_upper_bound']
    report = validate_glb(path, resolved['base_spec'], triangle_limit=bounds['triangles_max'],
                          height_materials={'Painted_Bark'})
    doc, rows, _, images = channels(path, foliage=data['foliage'])
    for i, (name, key) in enumerate((('Painted_Bark', 'wood'), ('Painted_Foliage', 'foliage'))):
        validate_wood_faces(rows[name], [(m, i, m['uv']) for m in data[key]])
    with Image.open(ROOT / resolved['resources']['foliage']['path']) as image:
        expected = 6 * len(data['groups'])
        if resolved['blueprint_version'] in oak_detail.VERSIONS:
            from .oak_detail_evaluation import audit_crown
            contacts = audit_crown(rows, data, image.convert('RGBA'), resolved)
            expected += 2 * data['ledger']['folds']
        else:
            contacts = audit_contacts(path, data['groups'], image.convert('RGBA'))
    mats = {m['name']: m for m in doc['materials']}
    leaf = mats['Painted_Foliage']
    branches = data['structure']['branches']
    ledger = data['ledger']
    checks = {
        'triangles': bounds['triangles_min'] <= report['triangles'] == ledger['tree_projected_triangles'],
        'wood': len(rows['Painted_Bark']) == ledger['tree_wood_triangles'],
        'crossed': len(rows['Painted_Foliage']) == expected == ledger['foliage_triangles'],
        'two-materials': len(doc['materials']) == 2 and set(mats) == set(rows),
        'textures': len(images) == 2 and set(images) == {resolved['resources'][k]['sha256'] for k in ('bark','foliage')},
        'alpha': leaf.get('alphaMode') == 'MASK' and leaf.get('alphaCutoff', .5) == .5,
        'pigment': all('COLOR_0' in p['attributes'] for p in doc['meshes'][0]['primitives']),
        'sides': all(m.get('doubleSided') for m in mats.values()),
        'groups': manifest['group_count'] == len(data['groups']) <= bounds['groups_max'],
        'contacts': contacts['passed'],
        'joins': manifest['wood_joins']['passed'] and len(manifest['wood_joins']['records']) == len(branches)-1,
        'soil': report['bounds_gltf'][0][1] == 0,
    }
    if not all(checks.values()):
        raise ValueError('GLB adaptativo inválido ' + str(checks))
    report.update(checks=checks, group_count=len(data['groups']), maximum_contact_error_m=contacts['maximum_error_m'])
    return report
