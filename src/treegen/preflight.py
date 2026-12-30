"""Diagnóstico aislado de un ejemplar, sin iniciar Blender."""
import json
import sys

from .blueprints import resolve_blueprint, canonical_hash
from .catalog import contract


def inspect(blueprint, instance):
    resolved = resolve_blueprint(blueprint, instance)
    producer = contract(resolved['resolved_version']).producer()
    if not producer:
        from . import pine_painted, birch, willow
        builders = {'1.2': pine_painted.build, '1.5': birch.build, '1.6': willow.build}
        if resolved['resolved_version'] not in builders:
            raise ValueError('Preparación Python no disponible')
        _, wood, cards = builders[resolved['resolved_version']](resolved)
        meshes = [b['mesh'] for b in wood] + cards
        count = sum(len(face)-2 for mesh in meshes for face in mesh['polygons'])
        if not 0 < count <= 6999:
            raise ValueError(f'Presupuesto F4 excedido ({count} triángulos)')
        return dict(triangles=count)
    data = producer.prepare(resolved)
    count = data['ledger']['tree_projected_triangles']
    limit = resolved['limits']['triangles'] if resolved['resolved_version'] == '1.10' else 6999
    if count > limit:
        raise ValueError('Presupuesto F4 excedido')
    if min(v[2] for card in data['foliage'] for v in card['vertices']) < 0:
        raise ValueError('Follaje bajo el suelo')
    return dict(triangles=count, geometry=canonical_hash(data))


if __name__ == '__main__':
    try:
        print(json.dumps(inspect(*json.load(sys.stdin))))
    except (ValueError, KeyError, RuntimeError, TypeError, IndexError) as exc:
        print(json.dumps({'error': str(exc)}))
