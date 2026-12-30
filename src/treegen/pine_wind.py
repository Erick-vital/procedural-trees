"""Viento P2. Los dos planos de cada ramilla comparten pivote y fase."""
import math

from .oak_wind import ZERO, at, curve, phase, xyz
from .pine import sub
from .pine_distribution import STEM_U
from .pine_layers import VERSION, budget


def attributes(model):
    seed = model['seeds']['base']
    if (model['version'] != VERSION or model['budget'] != budget(model['recipe'])
            or len(model['wood']) != 49 or len(model['foliage']) != 579
            or type(seed) is not int or not 0 <= seed < 2**31):
        raise ValueError('Muestra de viento de pino inválida')
    wood, leaves, axes = {}, {}, {}
    for branch,mesh in zip(model['branches'],model['wood'],strict=True):
        key, parent = branch['id'], branch['parent_id']
        points = branch['points_m']
        if key in axes or (parent is None and axes) or (parent and parent != 'pine:trunk'):
            raise ValueError('Jerarquía del pino inválida')
        start = at(*axes[parent],points[0][2]/12) if parent else ZERO
        params = dict(id=key,points=points,radii=branch['radii_m'],order=int(bool(parent)))
        _,values = curve(params,start,seed,12)
        if not parent:
            values[1] = ZERO
        axes[key] = branch['knots'],values
        for v,coeff in zip(mesh['vertices'],(w for w in values for _ in range(branch['sides'])),strict=True):
            wood[xyz(v)] = (*coeff,0.,0.,0.,0.,0.)
    for g in model['foliage']:
        pivot = xyz(g['origin_m'])
        base = at(*axes[g['support_id']],g['anchor_t'])
        theta = phase(seed,g['group_id'])
        length = max(math.dist(v,g['origin_m']) for v in g['vertices'])
        for v,(u,_) in zip(g['vertices'],g['uv'],strict=True):
            p = xyz(v)
            flex = (u-STEM_U)/(.97-STEM_U)*min(length,1.25)
            wave = .038*flex
            leaves[p] = (*base[:4],wave,wave*math.cos(theta),wave*math.sin(theta),
                         theta,*sub(p,pivot),.42*flex)
    for table, meshes in ((wood,model['wood']),(leaves,model['foliage'])):
        if len(table) != sum(len(m['vertices']) for m in meshes):
            raise ValueError('Posiciones ambiguas para el viento')
    return wood,leaves
