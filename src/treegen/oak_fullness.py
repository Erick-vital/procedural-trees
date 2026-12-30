"""Orientar tríos completos alrededor de sus anclajes según la pintura visible."""
from collections import Counter
from . import oak_tones
import math

VERSIONS = {'3.18.0':'3.15.0','3.19.0':'3.16.0','3.20.0':'3.17.0'}
# Escala mínima y margen adicional en grupos con pocos vecinos.
GAINS = {'3.18.0':(.09,.16),'3.19.0':(.22,.26),'3.20.0':(.32,.35)}


def _turn(group, angle, scale):
    c, s = math.cos(angle), math.sin(angle)
    def rotate(v):
        x,y,z = v
        return [c*x-s*y,s*x+c*y,z]
    anchor = group['anchor_m']
    offset = rotate([a-b for a,b in zip(group['center_m'],anchor)])
    return dict(group, axes=[rotate(v) for v in group['axes']],
                size_m=[scale*x for x in group['size_m']],
                center_m=[a+scale*b for a,b in zip(anchor,offset)],
                fullness_scale=scale, fullness_yaw=angle)


def _cells(group, samples, step):
    # Cinco proyecciones ortográficas independientes de la cámara del usuario.
    cells = set()
    axes = group['axes']
    for p in samples[group['template_index']]:
        x,y,z = (group['center_m'][k]+sum(p[i]*group['size_m'][i]*axes[i][k]
                                        for i in range(3)) for k in range(3))
        for view,(a,b) in enumerate(((x,y),(x,z),(y,z),((x+y)*.7071,z),((x-y)*.7071,z))):
            cells.add((view,math.floor(a/step),math.floor(b/step)))
    return cells


def _interior(occupied):
    # Las líneas con pintura a ambos lados señalan huecos interiores.
    bounds = {}
    for view,x,y in occupied:
        key = (view,y)
        lo,hi = bounds.get(key,(x,x))
        bounds[key] = min(lo,x),max(hi,x)
    return {(view,x,y) for (view,y),(lo,hi) in bounds.items() for x in range(lo,hi+1)}


def apply(model, resolved, prepared):
    version = oak_tones.VERSIONS.get(resolved['blueprint_version'],resolved['blueprint_version'])
    if version not in VERSIONS:
        return
    from .oak_foliage_cards import rooted_panels
    from .oak_foliage_central import minimum_radius_below
    from .oak_foliage_top import prepare_opaque_samples
    if 'opaque_samples' not in prepared[0]:
        from PIL import Image
        from .contracts import ROOT
        with Image.open(ROOT/resolved['resources']['foliage']['path']) as image:
            prepared = prepare_opaque_samples(prepared,image.convert('RGBA'))
    samples = [g['opaque_samples'][::math.ceil(len(g['opaque_samples'])/64)] for g in prepared]
    groups = model['groups']
    if not 1 <= len(groups) <= 264 or len(model['foliage']) < 3*len(groups):
        raise ValueError('Cantidad de grupos de copa inválida')
    height = resolved['parameters']['base']['height_m']
    step = height*.042
    cells = [_cells(g,samples,step) for g in groups]
    occupied = Counter(cell for layer in cells for cell in layer)
    interior = _interior(occupied)
    protection = model.get('central_protection')
    gain, margin = GAINS[version]
    scales = []
    for index,g in enumerate(groups):
        local = sum(math.dist(g['anchor_m'],other['anchor_m']) < height*.14 for other in groups)
        increase = gain + margin/(1+local/9)
        if g['role'].startswith('fatigued'):
            increase *= .58
        floor = 0.
        ceiling = 1.18*height
        if g['role']=='central-upper':
            floor = .45*height
        if protection and 'central_trial' in g:
            floor = protection['maximum_protected_z_m']
            ceiling = 1.12*height
        occupied.subtract(cells[index])
        best = None
        for fraction in (1.,.55):
            for degrees in (0,45,-45,90,-90,135,-135,180):
                candidate = _turn(g,math.radians(degrees),1+fraction*increase)
                cards = rooted_panels(candidate,candidate['template_index'])
                if any(not floor <= v[2] <= ceiling for card in cards for v in card['vertices']):
                    continue
                if protection and minimum_radius_below(cards,protection['maximum_protected_z_m']) < protection['radius_m']:
                    continue
                covered = _cells(candidate,samples,step)
                # Premiar huecos nuevos y conservar cobertura única en el borde.
                score = sum((3 if cell in interior else 1) for cell in covered if not occupied[cell])
                score += .35*len(covered & cells[index])
                if best is None or score > best[0]:
                    best = score,candidate,cards,covered
            if best is not None:
                break
        if best is not None:
            _,groups[index],model['foliage'][3*index:3*index+3],cells[index] = best
        occupied.update(cells[index])
        scales.append(groups[index].get('fullness_scale',1.))
    model['ledger']['fullness'] = dict(adjusted=sum(s>1 for s in scales),groups=len(groups),
                                      mean_scale=sum(scales)/len(scales),max_scale=max(scales))
