"""Corteza por receta de roble. Las versiones históricas conservan sus UV."""
import math
from . import oak_collars, oak_roots, oak_fullness, oak_tones
from .bark_study import paint
from .oak_growth_mesh import tube
from .oak_crossed_production import PATHS, validate_resources
from .oak_centenarian_resources import PAINT_PATHS

B = 'assets/corteza-roble/v0.1.0/b.png'
C = 'assets/corteza-roble/v0.1.0/c.png'
RECIPES = {'3.9.0': ('1.8', B), '3.10.0': ('1.7', B), '3.11.0': ('1.9', C)}

RECIPES.update({k: RECIPES[v] for k,v in oak_collars.VERSIONS.items()})
RECIPES.update({k: RECIPES[v] for k,v in oak_roots.VERSIONS.items()})
RECIPES.update({k: RECIPES[v] for k,v in oak_fullness.VERSIONS.items()})
RECIPES.update({k: RECIPES[v] for k,v in oak_tones.VERSIONS.items()})


def validate_recipe(recipe):
    resources = recipe['resources']
    schema = recipe['schema_version']
    paths = PATHS
    if schema == '1.9' and resources['foliage']['path'] == PAINT_PATHS['foliage']:
        paths = PAINT_PATHS
    if recipe['version'] in RECIPES:
        expected, bark = RECIPES[recipe['version']]
        if schema != expected:
            raise ValueError('Corteza incompatible con la edad del roble')
        paths = dict(paths, bark=bark)
    return validate_resources(resources, paths)


def wood_meshes(result, resolved):
    branches = result['wood']
    if resolved['blueprint_version'] in RECIPES:
        meshes = [paint(b, resolved['paint_seed']) for b in branches]
        version = oak_tones.VERSIONS.get(resolved['blueprint_version'], resolved['blueprint_version'])
        version = oak_fullness.VERSIONS.get(version,version)
        if version in oak_collars.VERSIONS or version in oak_roots.VERSIONS:
            oak_collars.apply(result, meshes)
        if version in oak_roots.VERSIONS:
            oak_roots.apply(result, meshes, version, resolved['instance_request']['seeds']['base'])
        return meshes
    return [tube(b) for b in branches]


def cap_uv(index, sides):
    angle = math.tau * index / sides
    return .5 + .12 * math.cos(angle), .5 + .12 * math.sin(angle)


def check_pigment(doc, resolved):
    if resolved['blueprint_version'] in RECIPES:
        wood = next(p for p in doc['meshes'][0]['primitives']
                    if doc['materials'][p['material']]['name'] == 'Painted_Bark')
        if 'COLOR_0' not in wood['attributes']:
            raise ValueError('Falta pigmento de corteza')
