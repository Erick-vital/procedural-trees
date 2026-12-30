"""Horquilla baja de E. La selección sigue los padres de madera y de ramilla."""
from collections import Counter
from .oak_adaptive import count_triangles


def fork(model):
    branches = model['structure']['branches']
    if not (3 <= len(branches) <= 360 and 1 <= len(model['groups']) <= 720
            and len(model['foliage']) == len(model['groups'])*3):
        raise ValueError('Muestra fuera de límites')
    chosen, wood, ids = [], [], set()
    for branch, mesh in zip(branches, model['wood'], strict=True):
        key = branch['id']
        parent = branch['parent_id']
        if key in ('trunk', 'p:0', 'p:1') or (parent in ids and parent != 'trunk'):
            if key in ids or (key != 'trunk' and parent not in ids):
                raise ValueError('Jerarquía de muestra inválida')
            chosen.append(branch)
            wood.append(mesh)
            ids.add(key)
    groups = [g for g in model['groups'] if g['parent_branch_id'] in ids]
    index = {g['id']:g['parent_branch_id'] for g in groups}
    cards = [c for c in model['foliage'] if c['source_support_id'] in index]
    if (not {'trunk','p:0','p:1'} <= ids or 'roots' not in wood[0]
            or not groups or len(index) != len(groups)
            or Counter(c['source_support_id'] for c in cards) != {k:3 for k in index}
            or any(c['source_branch_id'] != index[c['source_support_id']] for c in cards)
            or count_triangles(wood+cards) > 6999):
        raise ValueError('Faltan raíces, ramas o grupos completos dentro del presupuesto')
    return dict(branches=chosen, wood=wood, foliage=cards, groups=groups)
