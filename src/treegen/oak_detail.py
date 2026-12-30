"""Follaje de detalle 0.1.0 para el crecimiento adaptativo de las tres edades."""
import hashlib
import json
from pathlib import Path

from .branch_structure import add, mul, sub
from .oak_adaptive import count_triangles
from .oak_detail_branch import ATLAS, VERSION, distribution, sprig
from .oak_foliage_central import minimum_radius_below

VERSIONS = {
    '4.6.0': '4.1.0', '4.7.0': '4.3.0', '4.8.0': '4.5.0',
    '4.9.0': '4.0.0', '4.10.0': '4.2.0', '4.11.0': '4.4.0',
}
REPRESENTATION = 'adaptive-sprigs@' + VERSION
PAINT = dict(path=ATLAS+'/ramillas.png', sha256='8e8109521548e0694ae821a84a9e98e1c71a7405e0b92dd0b962ef6aa34d3ee6')
LAYOUT = dict(path=ATLAS+'/manifest.json', sha256='61fa2e376eba6225f4e43d8cda80d6a4d1a87ebc5c974199e94e2d1b8f193bf4')


def atlas_for(resources, source):
    """Las cinco entradas originales aún se validan al preparar la referencia."""
    if resources != dict(source, foliage=PAINT, detail_layout=LAYOUT):
        raise ValueError('Recursos incompatibles con la rama aprobada')
    root = Path(__file__).resolve().parents[2]
    for item in (PAINT, LAYOUT):
        file = root/item['path']
        if file.stat().st_size > 4*1024*1024 or hashlib.sha256(file.read_bytes()).hexdigest() != item['sha256']:
            raise ValueError('Recurso de detalle modificado')
    return json.loads((root/LAYOUT['path']).read_text())


def fit(card, anchor, height, protection):
    """Mantener el tallo sobre la madera al ajustar el borde de la copa."""
    original = card['vertices']
    for scale in (1., .85, .65, .45, .28, .15, .06):
        vertices = original if scale == 1 else [add(anchor, mul(sub(v, anchor), scale)) for v in original]
        if not all(0 <= v[2] <= 1.19*height for v in vertices):
            continue
        card['vertices'] = vertices
        if protection and minimum_radius_below([card], protection['maximum_protected_z_m']) < protection['radius_m']:
            continue
        return scale
    raise ValueError('Ramilla fuera del volumen permitido '+card['source_support_id'])


def crown(model, resolved, protection):
    """Repartir el presupuesto de pliegues una vez sobre todos los grupos."""
    atlas = atlas_for(resolved['resources'], resolved['source']['resources'])
    seed = resolved['paint_seed']
    height = resolved['parameters']['base']['height_m']
    ledger = model['ledger']
    groups = model['groups']
    wood = ledger['tree_wood_triangles']
    branches = {b['id']:b for b in model['structure']['branches']}
    bounds = resolved['budget_upper_bound']
    limit = bounds['triangles_max']
    optimized = limit == 6999
    top = max(p[2] for b in branches.values() for p in b['points'])
    light, folded = distribution(groups, wood, top, limit=limit)
    occupied, cards = [], []
    # Las masas grandes escogen sus huecos antes de los brotes de transición.
    order = {'grande': 0, 'media': 1, 'fina': 2}
    for group in sorted(groups, key=lambda g: order[g['tier']]):
        key = group['id']
        parent = branches[group['parent_branch_id']]
        anchor = group['anchor_m']
        exposure = light[key]
        # Igualar escala relativa entre edades y recuperar espesor en el interior.
        scale = (height / 12)**.3 * (1.08 + .15*(1-exposure))
        if optimized:
            # Compensación acotada por escasez de soportes. El joven ya tiene
            # más grupos por metro y las puntas finas deben seguir abiertas.
            gain = min(.17, max(0., (height * 42 / len(groups))**.20 - 1))
            scale *= 1 + gain * {'grande': 1., 'media': .82, 'fina': .35}[group['tier']]
        start = len(occupied)
        panels = list(sprig(group, parent, atlas['tiles'], seed, exposure, occupied,
                            curved=True, folded=key in folded, scale=scale, optimized=optimized))
        for i, card in enumerate(panels):
            fraction = fit(card, anchor, height, protection)
            occupied[start+i] = add(anchor, mul(sub(occupied[start+i], anchor), fraction))
            card['fit_scale'] = fraction
        cards.extend(panels)
    leaves = count_triangles(cards)
    if leaves != 6*len(groups) + 2*len(folded) or not bounds['triangles_min'] <= wood+leaves <= limit:
        raise ValueError('Presupuesto de ramillas inválido')
    ledger.update(foliage_triangles=leaves, tree_projected_triangles=wood+leaves,
                  folds=len(folded), adjusted_panels=sum(c['fit_scale'] < 1 for c in cards),
                  leaf_pigment=dict(version=VERSION, seed=seed, vertices=sum(len(c['vertices']) for c in cards)))
    model.update(version='adaptive-sprigs-'+VERSION, foliage=cards, central_protection=protection)
    return model
