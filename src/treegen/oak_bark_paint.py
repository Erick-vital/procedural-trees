"""Pintura periódica para la muestra M1. Coordenadas de textura en vueltas."""
import numpy as np
from .seeds import derive_seed

VERSION = 'oak-bark-paint-0.1.1'
# Frecuencia de placas, profundidad de hendidura, paleta de sombra a luz.
STYLES = {
    'miel': (14, 3, .085, ['443130', '684738', '895e40', 'a97c4f', 'cb9d65']),
    'siena': (21, 5, .115, ['362732', '583b39', '745041', '94684c', 'c58e5d']),
    'bosque': (19, 4, .095, ['372d30', '54403a', '6c5141', '8d6c4f', 'b48a5c']),
}


def ramp(a, b, value):
    t = np.clip((value-a)/(b-a), 0, 1)
    return t*t*(3-2*t)


def noise(rng, x, y, w, h):
    """Interpolación cúbica de valores en una retícula toroidal."""
    field = rng.uniform(-1, 1, (h, w)).astype('f')
    u, v = x*w, y*h
    i, j = np.floor(u).astype('i'), np.floor(v).astype('i')
    a, b = ramp(0, 1, u-i.astype('f')), ramp(0, 1, v-j.astype('f'))
    def line(row):
        return field[row % h, i % w]*(1-a) + field[row % h, (i+1) % w]*a
    return line(j)*(1-b) + line(j+1)*b


def plates(rng, x, y, w, h):
    """Diferencia de las dos distancias más cortas y dirección al borde."""
    centers = rng.uniform(.07, .93, (h, w, 3)).astype('f')
    x, y = x*w, y*h
    col, row = np.floor(x).astype('i'), np.floor(y).astype('i')
    first = second = np.full_like(x, np.inf)
    side = other = tint = np.zeros_like(x)
    for dj in range(-1, 2):
        for di in range(-1, 2):
            i, j = col+di, row+dj
            ox, oy, shade = centers[j % h, i % w].transpose(2, 0, 1)
            dx, dy = x-i.astype('f')-ox, y-j.astype('f')-oy
            d = dx*dx + dy*dy
            closer = d < first
            other = np.where(closer, side, np.where(d < second, dx, other))
            second = np.where(closer, first, np.minimum(d, second))
            first = np.minimum(d, first)
            side = np.where(closer, dx, side)
            tint = np.where(closer, shade-.5, tint)
    return np.sqrt(second)-np.sqrt(first), side-other, tint


def palette(value, colors):
    stops = np.array([list(bytes.fromhex(c)) for c in colors], dtype='f')
    f = np.clip(value, 0, .99999)*(len(stops)-1)
    i = f.astype('i')
    return stops[i] + (stops[i+1]-stops[i])*(f-i.astype('f'))[..., None]


def paint(style, seed, size=1254):
    if style not in STYLES or type(seed) is not int or not 0 <= seed < 2**31-1:
        raise ValueError('Estilo o semilla de corteza inválidos')
    if type(size) is not int or not 128 <= size <= 1254:
        raise ValueError('Resolución de corteza fuera de rango')
    w, h, depth, colors = STYLES[style]
    # Conservar el trazado inicial al ajustar las paletas en 0.1.1.
    rng = np.random.default_rng(derive_seed(seed, 'oak-bark-paint-0.1.0'))
    coords = (np.arange(size, dtype='f')+.5)/size
    x, y = np.meshgrid(coords, coords)
    # Curva larga, quiebros de cincel y un ligero temblor del pincel.
    rough = noise(rng, x, y, 105, 92) + .48*noise(rng, x, y, 269, 212)
    wash = noise(rng, x, y, 7, 5)
    u = x + .036*noise(rng, x, y, 4, 3) + .012*noise(rng, x, y, 13, 9)
    u += .003*noise(rng, u, y, 31, 22) + .0015*rough
    v = y + .039*noise(rng, x, y, 9, 4) + .013*noise(rng, u, y, 29, 10)
    v += .003*rough
    # Desviar las fibras alrededor de los ojos antes de definir las grietas.
    knots = []
    for cx, cy, width, height in [(.606,.691,.026,.061), (.875,.28,.015,.073),
                                   (.19,.57,.034,.055)]:
        dy = (y-cy)/height
        dx = (x-cx)/width + .17*dy + .12*wash + .051*rough
        radius = np.hypot(dx*(1+.2*dy), dy) + .095*np.abs(dx*dy)
        u -= width*dx*.88*(1-ramp(.45, 2.6, radius))
        knots.append((radius, dx, dy))

    edge, slope, tint = plates(rng, u, v, w, h)
    strokes = noise(rng, u, v, 67, 12)
    bristles = noise(rng, u, v, 228, 33)
    grit = noise(rng, u, v, 580, 96)
    cut = depth*(.8 + .51*strokes + .35*wash) + .014*rough
    d = edge-cut
    dark = 1-ramp(-.032, .018, d)
    light = ramp(.01, .028, d)*(1-ramp(.04, .115, d))*ramp(-.35, .6, slope)
    value = .48 + .28*tint + .1*wash + .09*strokes + .055*np.sign(strokes+.18*rough)
    value += .085*ramp(.1,.46,edge) + light*(.28+.13*bristles)
    value -= .14*(1-ramp(0, .24, d)) + .10*ramp(-.7,.6,-slope)
    value = value*(1-dark) + (.09 + .08*strokes + .09*tint)*dark
    # Marcas cortas de pincel seco interrumpidas por el relieve.
    value += .105*ramp(.38,.5,bristles+.21*rough)*(1-dark)
    value -= .16*ramp(.57,.72,-bristles+.29*strokes)
    for radius, dx, dy in knots:
        ring = radius + .045*np.sin(3*np.arctan2(dy, dx)+radius*5) + .04*rough + .07*strokes
        inner = .42 + (.11+.09*strokes)*np.sin(16*ring+1.5*dy) + .13*dx + .1*strokes
        inner -= .32*(1-ramp(.15, .35, ring)) + .24*ramp(.75,.9,ring)
        inner += .36*ramp(.93,1.06,ring)
        inner -= .26*(1-ramp(.03,.15,abs(dx+.08*rough+.12*np.sin(dy*5))))
        value += (inner-value)*(1-ramp(1.,1.21,radius))
    value += .04*bristles + .065*grit + .018*rough
    value += .04*noise(rng, u, v, 824, 166)
    rgb = palette(value, colors)
    if style == 'bosque':
        # Islas de líquenes con centro mate y bordes claros festoneados.
        colonies = np.random.default_rng(derive_seed(seed, 'lichen'))
        bloom = noise(colonies, x, y, 15, 14) + .31*rough + .23*noise(rng, x, y, 54, 55)
        mask = ramp(.77, .86, bloom-.21*dark)
        lichen = palette(.44+.23*wash+.19*grit+.27*(1-ramp(.85,.99,bloom)),
                         ['333831', '585c3c', '80895d', 'afb48b'])
        rgb += (lichen-rgb)*mask[..., None]*.83
    return np.rint(rgb).astype('uint8')
