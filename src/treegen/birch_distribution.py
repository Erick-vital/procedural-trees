"""A1. Distribuciones de ramillas sobre una primaria real del abedul 1.0.0."""
import math

from . import birch
from .pine import point_on, sub
from .pine_painted_sample import canonical_hash

VERSION = 'birch-branch-distribution-0.1.0'
PRIMARY = 'birch:p:6'
# Posiciones sobre la secundaria, apertura lateral, inclinación y escala
# desde el nacimiento hasta el extremo. Ángulos en grados desde la horizontal.
PATTERNS = {
    'abanico': ((.16, .39, .66, .95), (66, -56, 40, -16), (20, 3, -19, -45), (.76, .89, .88, .82)),
    'pendula': ((.19, .42, .68, .96), (32, -27, 23, -10), (-11, -39, -62, -78), (.70, .83, 1., 1.14)),
    'racimos': ((.20, .30, .77, .95), (59, -38, 37, -24), (14, -12, -30, -64), (.64, .92, .76, 1.02)),
}
VARIANTS = ('actual', *PATTERNS)


def redirect(frame, branch, pattern):
    """Conservar la variación de fase, longitud y posición del caso original."""
    if ':s:' not in branch['id']:
        return frame
    stations, spread, tilt, sizes = PATTERNS[pattern]
    k = int(branch['id'].split(':')[-1])
    j = int(frame['id'].split(':')[-1])
    sign = (-1)**k
    jitter = frame['anchor_t'] - (.28 + .22*j)
    t = stations[j] + jitter
    angle = spread[j]
    elevation = tilt[j]
    size = sizes[j]
    if pattern == 'racimos':
        # Una secundaria corta entre dos cargadas. Desfasar los pares
        # para que los claros de ramas vecinas no queden alineados.
        strength = math.cos(k*2.4)
        t -= (.025 if j == 3 else .055)*strength
        size *= 1 + .16*strength
        elevation += 15*strength
    if not 0 < t < 1:
        raise ValueError("El tallo debe quedar dentro del recorrido de la secundaria")
    dx, dy, _ = sub(branch['points_m'][-1], branch['points_m'][0])
    yaw = math.atan2(dy, dx) + math.radians(sign*angle)
    pitch = math.radians(elevation + jitter*450)
    axis = [math.cos(yaw)*math.cos(pitch), math.sin(yaw)*math.cos(pitch), math.sin(pitch)]
    return dict(frame, anchor_t=t, origin_m=point_on(branch, t), axis=axis,
                length_m=frame['length_m']*size, phase=frame['phase'] + math.pi*((k+j) % 2))


def prepare(resolved):
    frozen = resolved.copy()
    digest = frozen.pop('resolved_sha256')
    if (canonical_hash(frozen) != digest or resolved['blueprint_id'] != 'abedul_pintado'
            or resolved['blueprint_version'] != '1.0.0' or resolved['profile'] != 'adulto'):
        raise ValueError('Se requiere el adulto de abedul 1.0.0 resuelto e intacto')
    parameters = resolved['parameters']
    projection = birch.budget(parameters, resolved['limits'])
    if projection != resolved['budget_upper_bound'] or projection['groups_max'] != 399:
        raise ValueError('Presupuesto de abedul incompatible')
    atlas = birch.validate_resources(resolved['resources'])
    branches = birch.structure(parameters, resolved['base_seeds']['structure'])
    supports = {b['id']: b for b in branches if b['id'] == PRIMARY or b['parent_id'] == PRIMARY}
    frames = [f for f in birch.distribute(branches, parameters, resolved['canopy_spec']['seed'])
              if f['support_id'] in supports]
    wood = [birch.optimize_wood(b) for b in supports.values()]
    if len(wood) != 6 or len(frames) != 22:
        raise ValueError('Estructura de rama inesperada')
    variants = {}
    for name in VARIANTS:
        layout = frames if name == 'actual' else [redirect(f, supports[f['support_id']], name) for f in frames]
        variants[name] = birch.represent(layout, atlas, resolved['paint_seed'], parameters['base']['height_m'])
    return dict(version=VERSION, source=digest, seeds=resolved['instance_request']['seeds'],
                projection=projection, wood=wood, variants=variants)
