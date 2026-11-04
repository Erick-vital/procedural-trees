"""Catálogos centenarios, compartidos por host y Blender sin jsonschema."""
from .oak_crossed_production import PATHS,validate_resources as validate_crossed_resources

PAINT_PATHS={**PATHS,'foliage':'assets/roble-centenario/v0.1.0/foliage.png',
             'source_foliage':'assets/roble-centenario/v0.1.0/source-foliage.png'}

def validate_resources(resources):
    # Catálogos completos: no mezclar el nuevo atlas con su fuente histórica.
    paths=PAINT_PATHS if resources.get('foliage',{}).get('path')==PAINT_PATHS['foliage'] else PATHS
    return validate_crossed_resources(resources,paths)
