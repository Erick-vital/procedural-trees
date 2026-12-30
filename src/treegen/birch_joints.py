"""Cuellos del abedul con pie continuo (A3) o raíces originales (A4)."""
import math
import random

from . import birch_clusters, birch_wind
from .branch_structure import dot
from .oak_wind import mix, xyz
from .pine import add, cross, lerp, mul, sub, unit
from .seeds import derive_seed
from .willow_dome import polar

VERSION = 'birch-joints-0.1.2'
RESTORED_VERSION = 'birch-joints-0.2.0'
# Vértices por banda, altura de valle, realce, radio mínimo y avance de la cresta.
BANDS = ((8,.49,.025,.163,.006), (12,.218,.085,.172,.032),
         (32,.057,.121,.187,.132), (32,.012,.061,.203,.312), (32,0.,0.,.222,.374))


def budget(recipe, *, original_roots=False):
    previous = birch_clusters.budget(recipe)
    # Base cerrada: dos caras más por vértice nuevo, incluido el centro inferior.
    base = 0 if original_roots else 2*(sum(b[0] for b in BANDS)+1-8) - 4*26
    removed = 18*4 + 108*2
    collars = 18*2*6
    wood = previous['wood'] + base - removed + collars
    total = wood + previous['foliage']
    if total > recipe['limits']['triangles']:
        raise ValueError('Presupuesto de uniones excedido')
    return dict(previous, wood=wood, triangles=total, base_delta=base,
                removed_caps=removed, collar_triangles=collars)


def bridge(upper, n, lower, m):
    """Cerrar dos anillos en orden angular sin duplicar los bordes."""
    i = j = 0
    while i < n or j < m:
        a,b = upper+i%n, lower+j%m
        if (j+1)*n <= (i+1)*m:
            j += 1
            yield [b,lower+j%m,a]
        else:
            i += 1
            yield [b,upper+i%n,a]


def foot(trunk, branch, roots, seed):
    rng = random.Random(derive_seed(seed, 'birch-joints-0.1.1'))
    # Se conservan las cuatro direcciones del árbol y se individualiza su recorrido.
    ridges = []
    for root in roots:
        x,y,_ = root['points_m'][-1]
        ridges.append((math.atan2(y,x),rng.uniform(.58,1.20),rng.uniform(-.24,.24)))
    # El índice de cresta se mantiene entre niveles. Cada octavo de sector
    # acerca un flanco a la punta curva sin duplicar vértices de la costura.
    first = round((ridges[0][0]-math.pi)*32/math.tau)
    spurs = [rng.uniform(.035,.17) for _ in roots]
    verts = trunk['vertices'][8:]
    uv = trunk['uv'][8:]
    colors = [[1.,1.,1.,1.] for _ in verts]
    faces = [[i-8 for i in tri] for tri in trunk['polygons'] if min(tri) >= 8]
    start = len(verts)
    center = branch['points_m'][1]
    top,n = 0,8
    for level,(m,z,relief,r,run) in enumerate(BANDS):
        base = len(verts)
        f = level/4
        for j in range(m):
            angle = math.pi+math.tau*j/m
            if level < 2:
                ridge = min(ridges,key=lambda r:abs(math.remainder(angle-r[0],math.tau)))
                offset = math.remainder(angle-ridge[0],math.tau)
                weight = math.exp(-(offset/.46)**2)
                height = z+relief*weight*ridge[1]
                radius = r+run*ridge[1]*weight
                shift = 0
            else:
                sector,k = divmod((j-first)%32,8)
                left,right = ridges[sector],ridges[(sector+1)%4]
                bend = (.0,.74,1.)[level-2]
                a,b = [theta+turn*bend for theta,_,turn in (left,right)]
                rank = min(k,8-k)
                step = ((0,.105,.206,.354,.5), (0,.060,.133,.28,.5),
                        (0,.035,.096,.265,.5))[level-2][rank]
                shift = a+(step if k <= 4 else 1-step)*((b-a)%math.tau)-angle
                # Depresiones a ambos lados y una raíz menor entre las largas.
                spur = spurs[sector]
                strength = (left if k <= 4 else right)[1]
                # Una punta estrecha y curvas de distinto alcance rompen la simetría.
                if rank < 3:
                    strength *= (.84,1.04,.97,1.07)[(sector+int(k > 4))%4]
                weight = (1.,.62,.18,.04,spur)[rank]
                profile = ((1.,.72,.27,.04,spur), (1.,.81,.41,.07,spur),
                           (1.,.91,.56,.11,spur))[level-2][rank]
                height = z+relief*weight*strength
                radius = r+run*profile*strength
            p = add(mul(center,height/center[2]),polar(angle+shift,radius))
            verts.append(p)
            uv.append([j/m, uv[0][1]-math.hypot(center[2]-height,radius-branch['radii_m'][1])/.65])
            shade = (1.,.82,.64,.38,.21)[level]*(1+.44*weight*f)
            colors.append([shade, shade*(1-.14*f), shade*(1-.26*f), 1.])
        faces.extend(bridge(top,n,base,m))
        top,n = base,m
    center_id = len(verts)
    verts.append([0.,0.,0.])
    uv.append([.5,0.])
    colors.append([.4,.36,.31,1.])
    faces.extend([[center_id,base+(i+1)%n,base+i] for i in range(n)])
    return dict(vertices=verts, polygons=faces, uv=uv, colors=colors, sides=8,
                roots=dict(start=start,base=base,width=n,level=1,ridges=ridges))


def hit(a, delta, faces):
    """Primera salida de una generatriz de la rama por la malla del tronco."""
    best = math.inf
    for p,q,r in faces:
        u,v = sub(q,p),sub(r,p)
        h = cross(delta,v)
        det = dot(u,h)
        if abs(det) < 1e-12:
            continue
        x = sub(a,p)
        y = cross(x,u)
        s,t = dot(x,h)/det,dot(delta,y)/det
        d = dot(v,y)/det
        if min(s,t,1-s-t) >= -1e-7 and d > 0:
            best = min(best,d)
    if not math.isfinite(best):
        raise ValueError('No se encontró la salida de la rama')
    return best


def joint(branch, original, trunk):
    """Una sección extra oblicua por primaria. Las demás conservan los anclajes."""
    n = branch['sides']
    # Las tapas del generador se intercalan en parejas (origen, extremo).
    stop = len(original['polygons'])-2*(n-2)
    faces = original['polygons'][:stop]+original['polygons'][stop+1::2]
    verts, uv = original['vertices'],original['uv']
    colors = [[1.,1.,1.,1.] for _ in verts]
    for j in range(n):
        colors[j] = [.77,.71,.64,1.]
    result = dict(vertices=verts, polygons=faces, uv=uv, colors=colors, sides=n)
    if branch['role'] != 'main':
        return result
    origin, end = branch['points_m'][:2]
    triangles = [[trunk['vertices'][i] for i in tri] for tri in trunk['polygons']
                 if min(trunk['vertices'][i][2] for i in tri) < end[2]+.35
                 and max(trunk['vertices'][i][2] for i in tri) > origin[2]-.12]
    extra, extra_uv, weights = [],[],[]
    for j in range(n):
        a,b = verts[j],verts[n+j]
        edge = sub(b,a)
        exit_t = hit(a,edge,triangles)
        t = min(.90,exit_t+.10*branch['radii_m'][0]/math.dist(a,b))
        mid = lerp(origin,end,t)
        radial = sub(lerp(a,b,t),mid)
        lower = max(0.,-unit(radial)[2])
        growth = (.41+.40*lower)*min(1., (1-t)*math.dist(origin,end)/branch['radii_m'][0])
        # Intersectar la sección ensanchada. Un desplazamiento uniforme
        # del cuello dejaría una esquina en el lado inferior de la rama.
        base = lerp(origin,a,1+growth)
        tip = lerp(end,b,1+growth)
        reach = hit(base,sub(tip,base),triangles)
        t = min(.93,reach+.12*branch['radii_m'][0]/math.dist(a,b))
        extra.append(lerp(base,tip,t))
        extra_uv.append(lerp(uv[j],uv[n+j],t))
        weights.append(t)
    result['vertices'] = verts[:n]+extra+verts[n:]
    result['uv'] = uv[:n]+extra_uv+uv[n:]
    result['colors'] = colors[:n]+[[.97,.94,.91,1.] for _ in extra]+colors[n:]
    result['polygons'] = list(bridge(n,n,0,n))+list(bridge(2*n,n,n,n))+[
        [i+n for i in tri] for tri in faces[2*n:]]
    result['neck_t'] = weights
    return result


def prepare(source, *, original_roots=False):
    if (source['version'] != birch_clusters.VERSION or len(source['wood']) != 131
            or source['budget'] != birch_clusters.budget(source['recipe'])):
        raise ValueError('Se requiere un abedul A2')
    bounds = budget(source['recipe'], original_roots=original_roots)
    branches = source['structure']['branches']
    if original_roots:
        base = source['wood'][:5]
    else:
        base = [foot(source['wood'][0], branches[0], branches[1:5], source['seeds']['base'])]
    wood = base+[joint(b,m,base[0]) for b,m in zip(branches[5:],source['wood'][5:],strict=True)]
    if sum(len(m['polygons']) for m in wood) != bounds['wood']:
        raise ValueError('Coste de las uniones incorrecto')
    return dict(source, version=RESTORED_VERSION if original_roots else VERSION, budget=bounds, wood=wood,
                structure=dict(branches=branches if original_roots else branches[:1]+branches[5:]))


def attributes(source, model):
    """Conservar los pesos A2 en la copa. La base continúa el primer tramo fijo."""
    previous, leaves = birch_wind.attributes(source)
    wood = {}
    for mesh in model['wood']:
        n = mesh['sides']
        coords = [xyz(v) for v in mesh['vertices']]
        for i,p in enumerate(coords):
            if p in wood:
                raise ValueError('Vértice de unión ambiguo')
            if i >= mesh.get('roots',{}).get('start',len(coords)):
                wood[p] = (0.,)*12
            elif 'neck_t' in mesh and n <= i < 2*n:
                t = mesh['neck_t'][i-n]
                wood[p] = mix((previous[coords[i-n]],previous[coords[i+n]]),(1-t,t))
            else:
                wood[p] = previous[p]
    return wood, leaves
