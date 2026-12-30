"""S5. Abrir pasos laterales entre las caídas largas del sauce."""
import math

from .pine import add, mul, sub

VERSION = 'willow-openings-0.1.0'
LIMITS = {'half_angle_deg': (12,32), 'clearance_m': (2.5,4.3), 'spread_m': (0,.75)}


def validate(recipe, source):
    if (not isinstance(recipe,dict) or recipe.keys() != LIMITS.keys() | {'version','source'}
            or recipe['version'] != VERSION or recipe['source'] != source
            or any(type(recipe[k]) not in (float,int) or not lo <= recipe[k] <= hi
                   for k,(lo,hi) in LIMITS.items())):
        raise ValueError('Parámetros de claros de sauce incompatibles')


def difference(a,b):
    return math.atan2(math.sin(a-b), math.cos(a-b))


def windows(tips, width):
    # El segundo armónico agrupa los dos lados opuestos de la falda.
    # Buscar un surco a cada lado del eje más cubierto, entre las caídas
    # largas. Reservar masas a ambos lados de cada nuevo claro.
    x = sum(weight*math.cos(2*a) for a,weight in tips)
    y = sum(weight*math.sin(2*a) for a,weight in tips)
    axis = .5*math.atan2(y,x) if math.hypot(x,y)>1e-6 else tips[0][0]

    def choose(center):
        def score(offset):
            angle = center+offset
            cover = sum(w*max(0.,1-(difference(a,angle)/width)**2)**2 for a,w in tips)
            return cover + 6*offset**2
        return center+min((math.radians(i) for i in range(-28,29,2)),key=score)

    return choose(axis),choose(axis+math.pi)


def separate(axes, recipe):
    """Modificar solo las guías finas antes del reparto y el mallado S4."""
    pole = axes[0]['points_m'][-2]
    strands = [b for b in axes if b['role']=='strand']
    width = math.radians(recipe['half_angle_deg'])
    clearance = recipe['clearance_m']
    tips = []
    for branch in strands:
        end = branch['points_m'][-1]
        x,y,_ = sub(end,pole)
        tips.append((math.atan2(y,x),max(0.,clearance-end[2])))
    gaps = windows(tips,width)
    for branch,(angle,drop) in zip(strands,tips,strict=True):
        if drop == 0:
            continue
        points = branch['points_m']
        _, elbow, bend, end = points
        distance = math.dist(pole[:2],end[:2])
        delta = min((difference(angle,a) for a in gaps),key=abs)
        u = min(1.,abs(delta)/width)
        # Mantener remates irregulares en el centro y abrir los bordes
        # lateralmente. Acortar también las hebras pegadas a la horquilla.
        opening = (1-u*u)**2
        inner = max(0.,1-(distance/3.35)**2)
        lift = min(elbow[2]-end[2]-1.,drop*max(.92*opening,inner))
        side = math.copysign(recipe['spread_m']*math.sin(math.pi*u),delta)
        side *= min(1.,drop/1.5)
        if lift <= 0 and abs(side)<1e-8:
            continue
        shift = [-math.sin(angle)*side,math.cos(angle)*side,max(0.,lift)]
        points[2] = add(bend,mul(shift,.48))
        points[3] = add(end,shift)
