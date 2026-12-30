"""Crecimiento de segundo orden y brotación lateral sobre la familia de tonos."""
from collections import Counter
import math

from .bark_study import paint
from .branch_structure import add, sub, mul, dot
from .oak_foliage_cards import rooted_panels
from .oak_foliage_central import minimum_radius_below
from .oak_fullness import _turn
from .oak_growth import sample, unit
from .oak_growth_joins import fit_root_rings
from .oak_tones import tint
from .seeds import derive_seed


def draw(seed, key):
    return derive_seed(seed, 'adaptive-oak-1:' + key) / 2147483647


def sky(point, cloud, h):
    """Espacio euclídeo y atenuación por masas superiores en un cono de cielo."""
    x, y, z = point
    nearest = .24*h
    shade = 0.
    for q in cloud:
        nearest = min(nearest, math.dist(point, q))
        dz = q[2] - z
        if dz <= 0:
            continue
        opening = .07*h + .33*dz
        lateral = math.hypot(x-q[0], y-q[1])
        if lateral < opening:
            shade += (1-lateral/opening) / (1 + 3*dz/h)
    return nearest / (.24*h), 1/(1+.45*shade)


def vigor(point, phase):
    yaw = math.atan2(point[1], point[0])
    return 1 + .18*math.cos(yaw-phase) + .11*math.sin(3*yaw+phase)


def deflection(span, radius, load, gravity):
    """Flecha acotada según esbeltez, área foliar relativa y edad."""
    return span * gravity * span/(span+22*radius) * load/(3+load)


def bend(points, offset, sag, light):
    out = []
    total = sum(math.dist(a,b) for a,b in zip(points,points[1:]))
    distance = 0.
    for i, p in enumerate(points):
        if i:
            distance += math.dist(p,points[i-1])
        u = distance/total
        # La flecha se acumula distalmente y la yema recupera altura al final.
        z = -sag*u*u + (sag*.38+light*total*.032)*u**5
        out.append(add(add(p,mul(offset,u*u)),(0.,0.,z)))
    return out


def refine(branch):
    """Intercalar muestras de Hermite en el eje antes de aplicar la carga."""
    pts, radii = branch['points'], branch['radii']
    pairs = []
    for i, (p,q) in enumerate(zip(pts,pts[1:])):
        left = sub(q,pts[max(0,i-1)])
        right = sub(pts[min(i+2,len(pts)-1)],p)
        pairs.extend(((p,radii[i]), (add(mul(add(p,q),.5),mul(sub(left,right),.0625)),
                                    .5*(radii[i]+radii[i+1]))))
    pairs.append((pts[-1],radii[-1]))
    branch['points'],branch['radii'] = map(list,zip(*pairs))


def steer(branches, groups, h, seed, detail):
    # Referencia común a B y C. La carga de las hojas se transmite al padre.
    loads = Counter()
    for g in groups:
        loads[g['parent_branch_id']] += (max(g['size_m'])/(.18*h))**2
    index = {b['id']:b for b in branches}
    ordered = sorted(branches,key=lambda b:b['order'])
    for b in reversed(ordered):
        if b['parent_id']:
            loads[b['parent_id']] += .65*loads[b['id']]
    gravity = {5:.15, 12:.29, 15:.41}[h]
    phase = math.tau*draw(seed,'sector')
    occupied = [(g['parent_branch_id'],g['center_m']) for g in groups]
    refined = 0
    for b in ordered:
        if b['order'] < 2:
            continue
        key = b['id']
        parent = index[b['parent_id']]
        start = sample(parent['points'],b['parent_t'])[0]
        original = b['points']
        shift = sub(start,original[0])
        tip = add(original[-1],shift)
        span = math.dist(original[0],original[-1])
        delta = min(.067*h,.24*span)
        regional = vigor(tip,phase)
        cloud = [p for owner,p in occupied if owner != key]
        angle = math.tau*draw(seed,key)
        options = []
        for step in range(8):
            yaw = angle+math.tau*step/8
            move = mul((math.cos(yaw),math.sin(yaw),.28*math.sin(2*yaw)),delta)
            q = add(tip,move)
            space, light = sky(q,cloud,h)
            radial = math.hypot(*q[:2])/h
            score = space + .48*light + .09*vigor(q,phase) - 1.5*max(0.,radial-1.)
            options.append((score,move,space,light))
        _, move, space, light = max(options)
        gain = .47+.53*min(1.,space*2)
        offset = add(mul(move,gain),mul(sub(tip,start),.50*(regional-1)))
        sag = deflection(span,b['radii'][0],loads[key],gravity)
        if detail and b['order']==2 and span>.11*h and refined<20:
            refine(b)
            refined += 1
        curved = bend([add(p,shift) for p in b['points']],offset,sag,light)
        if min(p[2] for p in curved)<.06*h or max(p[2] for p in curved)>1.045*h:
            curved = [add(p,shift) for p in b['points']]
        b['points'] = curved
        b['growth'] = dict(space=space, sky=light, vigor=regional, load=loads[key], sag_m=sag)
        occupied.append((key,curved[-1]))
    return phase,gravity,refined


def shoots(branches, h, seed, phase, gravity, count, detail, cloud):
    """Competencia por yemas. Reservar el espacio elegido antes del siguiente brote."""
    buds = []
    for b in branches:
        if b['order'] not in (1,2,3) or math.dist(b['points'][0],b['points'][-1]) < .045*h:
            continue
        for i,t in enumerate((.36,.58,.79,.91)):
            origin, tangent = sample(b['points'],t)
            if not .20*h < origin[2] < .98*h:
                continue
            key = f"{b['id']}:bud:{i}"
            space,light = sky(origin,cloud,h)
            value = (.55 + .50*space + .20*light + .4*draw(seed,key))*vigor(origin,phase)
            buds.append((value,key,t,origin,tangent,b))
    added = []
    for _,key,t,p,tangent,b in sorted(buds,reverse=True):
        if len(added)>=count:
            break
        yaw = math.tau*draw(seed,key+'-yaw')
        strength = vigor(p,phase)
        extent = (.105+.071*draw(seed,key+'-span'))*h*strength
        if b['order']==3:
            extent *= .75
        options = []
        for j in range(10):
            a = yaw+j*math.tau/10
            rise = .04+.61*draw(seed,key+str(j))
            d = unit(add((math.cos(a),math.sin(a),rise),mul(tangent,.44)))
            if abs(dot(tangent,d))>.94:
                continue
            target = add(p,mul(d,extent))
            if target[2]>1.035*h or target[2]<.16*h:
                continue
            free,light = sky(target,cloud,h)
            # Evitar premiar únicamente el borde exterior de la envolvente.
            spread = math.hypot(*target[:2])/h
            if h==12 and spread<.33 and target[2]<.66*h:
                continue
            score = free + .43*light + .17*dot(d,tangent) - 1.15*max(0.,spread-.55)
            options.append((score,target,free,light))
        if not options:
            continue
        _,target,free,light = max(options)
        radius = min(h*.0038, b['radii'][0]*.39)
        sag = deflection(extent,radius,4.,gravity)
        n = 4 if detail else 3
        path = [add(p,mul(sub(target,p),i/(n-1))) for i in range(n)]
        side = unit((target[1]-p[1],p[0]-target[0],0))
        arc = extent*(draw(seed,key+'-arc')-.5)*.22
        path = [add(q,mul(side,arc*math.sin(math.pi*i/(n-1)))) for i,q in enumerate(path)]
        path = bend(path,(0,0,0),sag,light)
        added.append(dict(id=key,parent_id=b['id'],parent_t=t,order=b['order']+1,
                          points=path,radii=[radius*(1-.77*i/(n-1)) for i in range(n)],
                          sides=4 if detail else 3,vigor=strength,role='adaptive-shoot',
                          join_radius_scale=1.,growth=dict(space=free,sky=light,sag_m=sag)))
        cloud.extend([path[-1],path[1]])
    return added


def attach(branch, mesh, t, direction):
    """Punto en una arista longitudinal, independiente de la diagonal de Blender."""
    pts = branch['points']
    span = [math.dist(a,b) for a,b in zip(pts,pts[1:])]
    distance = sum(span)*t
    for i, size in enumerate(span):
        if distance<=size or i==len(span)-1:
            break
        distance -= size
    n = branch['sides']
    vs = mesh['vertices']
    j = max(range(i*n,(i+1)*n),key=lambda j:dot(sub(vs[j],pts[i]),direction))
    return add(vs[j],mul(sub(vs[j+n],vs[j]),distance/size))


def place(g, anchor, factor, angle, h, protection):
    origin = add(anchor,sub(g['center_m'],g['anchor_m']))
    base = dict(g,anchor_m=anchor,center_m=origin)
    for scale in (factor,.82*factor,.60*factor,.36*factor):
        for yaw in (angle,angle+math.pi,angle+math.pi*.5,angle-math.pi*.5):
            candidate = _turn(base,yaw,scale)
            cards = rooted_panels(candidate,candidate['template_index'])
            if any(not 0 <= v[2] <= 1.19*h for c in cards for v in c['vertices']):
                continue
            if protection and minimum_radius_below(cards,protection['maximum_protected_z_m']) < protection['radius_m']:
                continue
            candidate['adaptive_scale'] = scale
            return candidate,cards
    return None


def count_triangles(meshes):
    return sum(len(f)-2 for m in meshes for f in m['polygons'])


def grow(parent, resolved):
    h = resolved['parameters']['base']['height_m']
    seeds = resolved['instance_request']['seeds']
    detail = resolved['profile']=='detalle'
    bounds = resolved['budget_upper_bound']
    structure = parent['structure']
    branches = structure['branches']
    source = parent['groups']
    protection = parent.get('central_protection')
    if not 1 <= len(branches) <= 200 or len(source) not in (216,264):
        raise ValueError('Base adaptativa fuera de límites')
    # Simplificar antes de crecer por órdenes. Cada hija debe nacer en la
    # longitud de arco definitiva de su madre, también al quitar anillos.
    target = 11400 if detail else 6960
    wood = parent['ledger']['tree_wood_triangles']
    if not detail:
        for branch in branches:
            if wood + 6*len(source) + 8*31 <= target:
                break
            if branch['order']==3 and len(branch['points'])==5:
                branch['points'].pop(2)
                branch['radii'].pop(2)
                wood -= 2*branch['sides']
    phase,gravity,refined = steer(branches,source,h,seeds['base'],detail)
    wood = sum(count_triangles([mesh]) if b['order']<2 else
               2*b['sides']*(len(b['points'])-1)+b['sides']-2
               for b,mesh in zip(branches,parent['wood']))
    cost = 50 if detail else 31
    count = min((target-wood-6*len(source))//cost, bounds['branches_max']-len(branches),
                (bounds['groups_max']-len(source))//(4 if detail else 3))
    added = shoots(branches,h,seeds['base'],phase,gravity,count,detail,[g['center_m'] for g in source])
    if len(added)<1:
        raise ValueError('Sin presupuesto o espacio para brotación')
    branches.extend(added)
    axes = {b['id']:b['points'] for b in branches}
    for branch in branches:
        if branch['order'] < 2:
            continue
        root = sample(axes[branch['parent_id']],branch['parent_t'])[0]
        if math.dist(root, branch['points'][0]) > 1e-7:
            raise ValueError('Anclaje fuera del eje padre '+branch['id'])
    # Ajuste interior sobre los tubos modificados. Tronco y primarias conservan
    # sus mallas pintadas, incluidos ensanchamientos y raíces.
    fit_root_rings([dict(b,parent_id=None) if b['order']==1 else b for b in branches if b['order']])
    meshes = [parent['wood'][i] if b['order']<2 else paint(b,seeds['paint']) for i,b in enumerate(branches)]
    index = {b['id']:(b,m) for b,m in zip(branches,meshes)}
    groups,cards = [],[]
    def keep(g,anchor,factor,angle,tier):
        placed = place(g,anchor,factor,angle,h,protection)
        if placed:
            group,panels = placed
            groups.append(dict(group,tier=tier))
            cards.extend(panels)
    for g in source:
        b,m = index[g['parent_branch_id']]
        anchor = g['anchor_m']
        if b['order']>=2:
            anchor = attach(b,m,g['parent_t'],sub(g['center_m'],anchor))
        # Los grupos estructurales conservan el espesor de la copa. Variar
        # escala por sector y reducirla ligeramente al disponer de más brotes.
        strong = vigor(anchor,phase)
        level = draw(seeds['canopy'],g['id'])+.45*(strong-1)
        tier,factor = ('grande',1.10) if level>.42 else ('media',.91) if level>.10 else ('fina',.69)
        keep(g,anchor,factor*(.95 if detail else 1.),0.,tier)
    for b in added:
        mesh = index[b['id']][1]
        sequence = [(.32,.52,'fina'),(.54,.68,'media'),(.76,.82,'grande'),(.96,.57,'fina')] if detail else [
                    (.38,.68,'media'),(.71,.90,'grande'),(.95,.59,'fina')]
        for j,(t,scale,tier) in enumerate(sequence):
            key = b['id']+':leaf:'+str(j)
            template = source[int(draw(seeds['canopy'],key)*len(source))]
            group = {k:template[k] for k in ('axes','root_normalized','template_index','center_m','anchor_m','size_m')}
            group.update(id=key,parent_branch_id=b['id'],parent_t=t,role='adaptive-bud')
            angle = math.tau*draw(seeds['canopy'],key+'-yaw')
            anchor = attach(b,mesh,t,(math.cos(angle),math.sin(angle),.2))
            factor = scale*(.90+.14*b['growth']['sky']+.22*b['growth']['space'])
            keep(group,anchor,factor,angle,tier)
    # Una yema que pierde todos sus grupos al proteger la horquilla baja
    # tampoco debe dejar un soporte desnudo ni cargar el presupuesto.
    used = {g['parent_branch_id'] for g in groups}
    paired = [(b,m) for b,m in zip(branches,meshes)
              if b.get('role')!='adaptive-shoot' or b['id'] in used]
    branches[:] = [b for b,m in paired]
    meshes = [m for b,m in paired]
    added = [b for b in added if b['id'] in used]
    wood = count_triangles(meshes)
    total = wood+len(cards)*2
    if (not bounds['triangles_min'] <= total <= bounds['triangles_max']
            or len(groups)>bounds['groups_max'] or len(branches)>bounds['branches_max']):
        raise ValueError(f'Presupuesto adaptativo inválido ({total})')
    structure['version'] = 'adaptive-oak-1.0.0'
    ledger = dict(tree_wood_triangles=wood,foliage_triangles=len(cards)*2,tree_projected_triangles=total,
                  total_groups=len(groups),tiers=dict(Counter(g['tier'] for g in groups)),shoots=len(added),
                  refined_axes=refined,phase_rad=phase,gravity=gravity,
                  root_count=parent['ledger']['root_count'],collar_branches=parent['ledger']['collar_branches'])
    model = dict(version='adaptive-oak-prepared-1.0',resolved_sha256=resolved['resolved_sha256'],
                 structure=structure,wood=meshes,foliage=cards,groups=groups,ledger=ledger)
    tint(model,seeds['paint'],bounds['groups_max'],3*bounds['groups_max'])
    return model
