"""Propagar la flexión hasta cada anclaje del sauce con el formato OW01."""
import math
from .branch_structure import dot, sub
from .oak_wind import ZERO, curve, mix, phase, support, xyz
from .willow_cascade import VERSION


def inherited(branch, values, start):
    points = branch['points_m']
    for i, (a,b) in enumerate(zip(points,points[1:])):
        axis = sub(b,a)
        t = dot(sub(start,a),axis)/dot(axis,axis)
        weights = (1-t,t)
        if 0 <= t <= 1 and math.dist(start,mix([a,b],weights)) < 1e-6:
            return mix(values[i:i+2],weights)
    raise ValueError('La secundaria no nace en la primaria')


def attributes(model):
    seed = model['seeds']['base']
    if (model['version'] != VERSION or len(model['wood']) != 11 or len(model['groups']) != 74
            or len(model['foliage']) != 222 or type(seed) is not int or not 0 <= seed < 2**31):
        raise ValueError('Muestra de viento inválida')
    curves = {}
    for i,b in enumerate(model['structure']['branches']):
        if not i:
            main = b
            start = ZERO
        else:
            if b['parent_id'] != main['id']:
                raise ValueError('Padre incorrecto')
            start = inherited(main, primary, b['points_m'][0])
        params = dict(id=b['id'], points=b['points_m'], radii=b['radii_m'], order=2 if i else 1)
        _, values = curve(params, start, seed, 5)
        if not i:
            primary = values
        if b['role'] == 'strand':
            strand_motion(b,values,start,seed)
        curves[b['id']] = values
    return encode(model,curves)


def strand_motion(b,values,start,seed, *, by_length=False):
    # Mayor amplitud y retardo progresivo desde el codo hasta la punta.
    length = math.dist(b['points_m'][0], b['points_m'][-1])
    angle = phase(seed, b['id'])
    points = b['points_m']
    spans = [math.dist(a,c) for a,c in zip(points,points[1:])]
    for j in range(1,len(values)):
        t = sum(spans[:j])/sum(spans) if by_length else j/(len(values)-1)
        gain = min(.85,length*.128)*t**1.4
        lag = angle-1.3*t
        values[j] = (*start[:4],start[4]+gain,start[5]+gain*math.cos(lag),start[6]+gain*math.sin(lag))


def encode(model,curves):
    seed = model['seeds']['base']
    wood, leaves, triangles = {}, {}, {}
    for b,m in zip(model['structure']['branches'],model['wood'],strict=True):
        values = curves[b['id']]
        rings = b['wood_optimization']['retained_rings'] if 'wood_optimization' in b else range(len(values))
        positions = [xyz(v) for v in m['vertices']]
        if len(positions) != len(rings)*b['sides']:
            raise ValueError('Sección de madera inválida')
        for j, p in enumerate(positions):
            if p in wood:
                raise ValueError('Vértice de madera ambiguo')
            wood[p] = (*values[rings[j//b['sides']]],0.,0.,0.,0.,0.)
        triangles[b['id']] = [[positions[k] for k in face] for face in m['polygons']]
    anchors = {}
    for g in model['groups']:
        pivot = xyz(g['anchor_m'])
        tri, weights = support(pivot,triangles[g['parent_branch_id']])
        anchors[g['id']] = pivot, mix([wood[p][:7] for p in tri],weights)
    for c in model['foliage']:
        pivot, coeff = anchors[c['source_support_id']]
        angle = phase(seed, f"{c['source_support_id']}:{c['plane']}")
        for v, (_, t) in zip(c['vertices'],c['uv'],strict=True):
            p = xyz(v)
            if p in leaves:
                raise ValueError('Vértice de follaje ambiguo')
            arm = (c['root_uv'][1]-t)/c['span_uv']
            leaves[p] = (*coeff,angle,*sub(p,pivot),arm)
    return wood, leaves


def dome_attributes(model):
    from .willow_dome import VERSION as DOME
    seed = model['seeds']['base']
    if (model['version'] != DOME or len(model['wood']) != 110 or len(model['groups']) != 644
            or len(model['foliage']) != 1932 or type(seed) is not int or not 0 <= seed < 2**31):
        raise ValueError('Sauce adulto incompatible')
    return _adult(model,seed,False)


def layers_attributes(model, recipe, *, openings=None):
    from .willow_layers import VERSION as LAYERS, budget
    seed = model['seeds']['base']
    from . import willow_openings
    if openings is not None:
        willow_openings.validate(openings, LAYERS)
    version = LAYERS if openings is None else willow_openings.VERSION
    bounds = budget(recipe,model['quality'])
    groups = bounds['crown']+bounds['hanging']
    if (model['version'] != version or model['budget'] != bounds or len(model['wood']) != 110
            or len(model['groups']) != groups or len(model['foliage']) != groups*3
            or type(seed) is not int or not 0 <= seed < 2**31):
        raise ValueError('Calidad de sauce incompatible')
    return _adult(model,seed,True)


def _adult(model,seed,by_length):
    axes, curves = {}, {}
    for b in model['structure']['branches']:
        key, parent, role = b['id'], b['parent_id'], b['role']
        if key in axes or (parent is None and axes) or (parent is not None and parent not in axes):
            raise ValueError('Jerarquía de sauce inválida')
        start = ZERO if not parent else inherited(axes[parent],curves[parent],b['points_m'][0])
        params = dict(id=key,points=b['points_m'],radii=b['radii_m'],
                      order={'trunk':0,'root':0,'limb':1,'fork':2,'strand':3}[role])
        _, values = curve(params,start,seed,5)
        if role == 'trunk':
            values[:2] = [ZERO,ZERO]
        elif role == 'root':
            values = [ZERO]*len(values)
        elif role == 'strand':
            strand_motion(b,values,start,seed,by_length=by_length)
        axes[key], curves[key] = b, values
    return encode(model,curves)
