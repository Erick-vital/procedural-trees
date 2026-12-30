"""Movimiento del abedul sobre las secciones reales y los pivotes de A2."""
from .birch_clusters import VERSION, budget
from .oak_wind import ZERO, curve
from .willow_wind import inherited, encode


def attributes(model):
    seed = model['seeds']['base']
    if (model['version'] != VERSION or model['budget'] != budget(model['recipe'])
            or len(model['wood']) != 131 or len(model['groups']) != 435 or len(model['foliage']) != 1305
            or type(seed) is not int or not 0 <= seed < 2**31):
        raise ValueError('Modelo de viento incompatible con el abedul A2')
    axes, curves = {}, {}
    for branch in model['structure']['branches']:
        key, parent, role = branch['id'], branch['parent_id'], branch['role']
        if key in axes or (not parent and axes) or (parent and parent not in axes):
            raise ValueError('Jerarquía de abedul incorrecta')
        order = {'trunk':0, 'root':0, 'main':1, 'twig':2, 'inner':2}[role]
        start = ZERO if not order else inherited(axes[parent],curves[parent],branch['points_m'][0])
        params = dict(id=key, points=branch['points_m'], radii=branch['radii_m'], order=order)
        _, values = curve(params, start, seed, 6 if order == 1 else 3)
        if role == 'root':
            values = [ZERO]*len(values)
        elif role == 'trunk':
            values[:2] = [ZERO, ZERO]
        axes[key], curves[key] = branch, values
    return encode(model, curves)
