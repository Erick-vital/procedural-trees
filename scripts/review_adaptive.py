"""Capturas Godot comparables de los robles A/B/C y galería local."""
import argparse
from pathlib import Path

from adaptive_batch import ROOT, SEEDS, VARIANTS, instance
from review_oak_bark import camera, read, render, sha, sheet, write
from review_oak_fullness import VIEWS, gaps, mask

LABELS = dict(frente='Frente',lateral='Perfil',arriba='Cenital',oblicua='Oblicua',
              sombra='Sombra',abajo='Inferior',interior='Bajo la copa',madera='Estructura',detalle='Horquilla',
              hojas='Ramillas',
              cerca='2 m',media='10 m',lejos='30 m')


def cameras(reference, bounds):
    low = [min(row[0][i] for row in bounds) for i in range(3)]
    high = [max(row[1][i] for row in bounds) for i in range(3)]
    center = [(a+b)/2 for a,b in zip(low,high)]
    span = max(b-a for a,b in zip(low,high))
    branches = reference['structure']['branches']
    fork = min((b for b in branches if b['order']==2),
               key=lambda b:b['points'][0][1]-.22*b['points'][0][0])['points'][0]
    views = dict(VIEWS,abajo=[.25,-.35,-.92],madera=VIEWS['frente'],detalle=[.3,-1,.16])
    for key,d in views.items():
        size = span*dict(sombra=1.52,detalle=.25,oblicua=1.23,abajo=1.22).get(key,1.13)
        yield key,camera(fork if key=='detalle' else center,span,d,size)
    focus = min(reference['groups'],key=lambda g:g['center_m'][1]-.22*g['center_m'][0])['center_m']
    yield 'hojas',camera(focus,span,VIEWS['frente'],span*.28)
    # Bajo la copa con el ojo sobre el suelo, mirando hacia las ramas.
    height = reference['structure']['preset']['height_m']
    c = camera(center,span,[-.21,-.13,-.97])
    c['location'] = [-.12*height,-.14*height,1.55]
    yield 'interior',c
    # Distancias al eje del tronco, a la altura del observador.
    for key,dist in [('cerca',2),('media',10),('lejos',30)]:
        target = [0,0,min(center[2],1.55+.57*dist)]
        position = [0,-dist,1.55]
        c = camera(target,span,[p-q for p,q in zip(position,target)])
        c['location'] = position
        yield key,c


def review(out, age, report_only=False):
    folder = out/age
    assets,shots,models,summary = [],[],{},{}
    for seed in SEEDS[age]:
        family = {}
        for variant in VARIANTS:
            key = f'{age}-{seed}-{variant.lower()}'
            path = folder/(key+'-batch')/key
            batch = read(path.parent/'batch.json')
            m = read(path/'manifest.json')
            expected = instance(age,variant)
            expected['seeds']['base'] = seed
            models[key] = path/'tree.glb'
            if (m['resolved_blueprint']['instance_request'] != expected or batch['status']!='completed'
                    or m['glb_sha256'] != sha(models[key]) or not all(m['export_validation']['checks'].values())):
                raise ValueError('Árbol incompatible '+key)
            if variant=='A':
                reference = read(path/'prepared-canopy.json')
                original = m['resolved_blueprint']
            elif m['resolved_blueprint']['source'] != original:
                raise ValueError('Se modificó la referencia '+key)
            family[key] = m['metrics']['bounds_blender']
            assets.append(dict(id=key,resource='res://'+key+'.glb',metrics=m['metrics']))
            budget = m['budget']
            summary[key] = dict(instance=expected,sha256=m['glb_sha256'],triangles=m['metrics']['triangles_by_material'],
                                groups=m['group_count'],shoots=budget.get('shoots',0),tiers=budget.get('tiers'),
                                roots=budget['root_count'],max_error_m=m['export_validation']['maximum_contact_error_m'],
                                checks=m['export_validation']['checks'],views={})
        for view,cam in cameras(reference,list(family.values())):
            for key in family:
                shots.append(dict(id=view,only=key,camera=cam,receiver=view=='sombra',wood_only=view=='madera',
                                  perspective=view in ('interior','cerca','media','lejos'),background='#E7E4DB',
                                  light=[-46,55,0] if view=='sombra' else [-35,-25,0]))
    if not report_only:
        render(folder,None,True,assets,shots,tones=True,models=models)
    godot = read(folder/'godot.json')
    files = {s['only']+'--'+s['id']+'.png' for s in shots}
    if (not godot['passed'] or files!={s['path'] for s in godot['captures']}
            or read(folder/'review.json')['shots']!=shots):
        raise ValueError('Capturas incompletas o cámaras modificadas')
    for key,item in summary.items():
        leaf = next(m for m in godot['assets'][key]['materials'] if m['name']=='Painted_Foliage')
        if not leaf['tinted'] or sha(folder/'godot'/(key+'.glb')) != item['sha256']:
            raise ValueError('Importación incorrecta '+key)
        for view in LABELS:
            path = folder/'captures'/f'{key}--{view}.png'
            image = mask(path)
            if not image.getbbox():
                raise ValueError('Captura vacía '+str(path))
            if view in ('frente','arriba','oblicua','lateral'):
                base = mask(path.with_name(key[:-1]+'a--'+view+'.png'))
                item['views'][view] = gaps(base,image)['after']
        if mask(folder/'captures'/f'{key}--madera.png').histogram()[255] >= mask(folder/'captures'/f'{key}--frente.png').histogram()[255]:
            raise ValueError('Vista de madera incorrecta '+key)
    for view in LABELS:
        rows = []
        for seed in SEEDS[age]:
            row = []
            for v,label in VARIANTS.items():
                key = f'{age}-{seed}-{v.lower()}'
                n = sum(summary[key]['triangles'].values())
                row.append((f'captures/{key}--{view}.png',f'{seed}   /   {v}   {label}   /   {n} tris'))
            rows.append(row)
        sheet(folder,folder/(view+'.jpg'),3,rows)
    write(folder/'results.json',dict(trees=summary,godot=godot['godot']['string'],renderer=godot['renderer'],
                                     captures=len(files)))
    gallery(out)


def gallery(out):
    import json
    entries = {}
    for age in SEEDS:
        path = out/age/'results.json'
        if path.exists():
            entries.update(read(path)['trees'])
    template = (ROOT/'scripts/adaptive_gallery.html').read_text()
    (out/'index.html').write_text(template.replace('/*TREES*/',json.dumps(entries)).replace('/*VIEWS*/',json.dumps(LABELS)))


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output',type=Path)
    parser.add_argument('age',choices=SEEDS)
    parser.add_argument('--report-only',action='store_true')
    args = parser.parse_args()
    review(args.output.resolve(),args.age,args.report_only)
