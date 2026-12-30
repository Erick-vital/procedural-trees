"""Pigmento lineal de hoja por posición y densidad de la copa."""
import heapq
import math
from .seeds import derive_seed
from .oak_growth_contract import validate_seed

VERSIONS = {'3.21.0':'3.18.0','3.22.0':'3.19.0','3.23.0':'3.20.0'}


def pigment(exposure, warmth):
    # La pintura original conserva el contraste fino, sin sombras direccionales.
    t = max(0.,min(1.,(exposure-.24)/.57))
    t = t*t*(3-2*t)
    return [min(1.,.27+.73*t+.075*warmth), .49+.51*t,
            .63+.17*t-.065*warmth, 1.]


def apply(model, resolved):
    if resolved['blueprint_version'] not in VERSIONS:
        return
    tint(model, resolved['paint_seed'], 264, 900)


def tint(model, paint_seed, max_groups, max_cards):
    seed = validate_seed(paint_seed)
    cards = model['foliage']
    groups = model['groups']
    if not 8 <= len(groups) <= max_groups or not 3*len(groups) <= len(cards) <= max_cards:
        raise ValueError('Copa fuera de los límites de pintura')
    centers = [g['center_m'] for g in groups]
    points = [p for card in cards for p in card['vertices']]
    if len(points) != 4*len(cards):
        raise ValueError('Se esperaban láminas de cuatro vértices')
    low = min(p[2] for p in points)
    high = max(p[2] for p in points)
    radius = max(math.hypot(x,y) for x,y,z in points)
    if high <= low or radius <= 0:
        raise ValueError('Copa sin volumen')
    # Distancia al octavo grupo vecino. Los percentiles evitan que una
    # sola rama aislada determine el tono del resto del árbol.
    distances = [max(heapq.nsmallest(8,(math.dist(p,q) for q in centers))) for p in points]
    ordered = sorted(distances)
    near,far = ordered[len(points)//10],ordered[9*len(points)//10]
    for i,card in enumerate(cards):
        identity = card['source_support_id']
        warmth = 2*derive_seed(seed,'oak-leaf-tone-v1:'+identity)/2147483647-1
        colors = []
        for j,(x,y,z) in enumerate(card['vertices']):
            spacing = (distances[4*i+j]-near)/max(1e-6,far-near)
            exposure = (.38*(z-low)/(high-low)+.30*math.hypot(x,y)/radius
                        +.32*max(0.,min(1.,spacing)))
            # Fijar UNORM16 antes del paso por los flotantes de Blender.
            colors.append([round(c*65535)/65535 for c in pigment(exposure,warmth)])
        card['colors'] = colors
    model['ledger']['leaf_pigment'] = dict(version='1.0',seed=seed,vertices=len(points),
                                           near_m=near,far_m=far)
