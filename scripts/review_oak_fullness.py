"""Comparación de copas a encuadre compartido y medición de huecos en Godot."""
import argparse
import json
from pathlib import Path

from PIL import Image, ImageChops
from review_oak_bark import AGES, ROOT, camera, read, render, sha, sheet, write
from treegen.oak_crossed_evaluation import channels
from treegen.oak_fullness import VERSIONS
from treegen import oak_tones

VIEWS = {'frente': [.22,-1,.08], 'lateral': [1,.22,.10], 'arriba': [0,0,1],
         'oblicua': [-.75,.45,.42], 'sombra': [.86,-.4,.45]}


def changes(before,after):
    with Image.open(before) as a, Image.open(after) as b:
        diff = ImageChops.difference(a.convert('RGB'),b.convert('RGB'))
    r,g,b = diff.split()
    count = sum(ImageChops.lighter(ImageChops.lighter(r,g),b).histogram()[4:])
    if not count:
        raise ValueError('La pintura no cambia la captura')
    return count


def mask(path):
    with Image.open(path) as source:
        image = source.convert('RGB')
    bg = Image.new('RGB',image.size,image.getpixel((0,0)))
    r,g,b = ImageChops.difference(image,bg).split()
    return ImageChops.lighter(ImageChops.lighter(r,g),b).point(lambda x: 255 if x>16 else 0)


def gaps(before,after):
    """Medir fondo en el área delimitada en ambos ejes por el árbol de referencia."""
    def spans(image):
        data = image.tobytes()
        result = bytearray(len(data))
        for i in range(0,len(data),image.width):
            line = data[i:i+image.width]
            a,b = line.find(b'\xff'),line.rfind(b'\xff')
            if a>=0:
                result[i+a:i+b+1] = b'\xff'*(b-a+1)
        return Image.frombytes('L',image.size,bytes(result))
    flip = Image.Transpose.TRANSPOSE
    area = ImageChops.darker(spans(before),spans(before.transpose(flip)).transpose(flip))
    pixels = area.histogram()[255]
    if not pixels:
        raise ValueError('Silueta vacía')
    def fraction(image):
        return ImageChops.subtract(area,image).histogram()[255]/pixels
    return dict(area_px=pixels,before=fraction(before),after=fraction(after))


def gallery(out,summary,tones=False):
    template = (ROOT/'scripts/oak_roots_gallery.html').read_text()
    details = {}
    for age,item in summary.items():
        labels = {} if tones else {view: f"{v['before']:.1%} → {v['after']:.1%}".replace('.',',')
                  for view,v in item['views'].items()}
        details[age] = [0,sum(item['triangles'].values()),{} if tones else labels]
    labels = dict(frente='Frente',lateral='Perfil',arriba='Desde arriba',oblicua='Oblicua',sombra='Sombra')
    lines = template.replace('Raíces del roble','Copas de roble').replace('Con raíces','Copa ajustada')
    lines = lines.replace('Ver con raíces','Ver copa ajustada').replace("views:'ground'","views:'frente'")
    if tones:
        labels['detalle'] = 'Detalle'
        lines = lines.replace('Copas de roble','Color del follaje').replace('Copa ajustada','Con pigmento').replace('Ver copa ajustada','Ver con pigmento')
    html = []
    for line in lines.splitlines():
        if line.startswith('const details='):
            line = 'const details='+json.dumps(details,ensure_ascii=False)
        if line.startswith("buttons('views',"):
            line = "buttons('views',"+json.dumps(labels,ensure_ascii=False)+")"
        html.append(line)
    (out/'index.html').write_text('\n'.join(html)+'\n')


def review(out, reference, report_only, tones=False):
    family = 'tonos' if tones else 'plenitud'
    versions = oak_tones.VERSIONS if tones else VERSIONS
    views = dict(VIEWS)
    if tones:
        views['detalle'] = views['frente']
    assets,shots,summary = [],[],{}
    for age in AGES:
        instance = read(ROOT/f'presets/blueprints/{family}/{age}.json')
        current,old = out/age,reference/age
        new,base = [read(d/'manifest.json') for d in (current,old)]
        original = dict(instance,blueprint_version=versions[instance['blueprint_version']])
        if (new['resolved_blueprint']['instance_request'] != instance
                or base['resolved_blueprint']['instance_request'] != original
                or base['resources'] != new['resources']
                or base['metrics']['triangles_by_material'] != new['metrics']['triangles_by_material']):
            raise ValueError('Referencia incompatible para '+age)
        data = read(current/'prepared-canopy.json') if tones else None
        _,m,n,_ = channels(current/'tree.glb',foliage=data['foliage'] if tones else None)
        _,m0,n0,_ = channels(old/'tree.glb')
        if m['Painted_Bark'] != m0['Painted_Bark'] or n['Painted_Bark'] != n0['Painted_Bark']:
            raise ValueError('Cambió la madera')
        if tones:
            if m != m0 or n != n0:
                raise ValueError('Cambió la geometría, UV o normales de la copa')
            target = min(data['groups'],key=lambda g:g['center_m'][1]-.22*g['center_m'][0])['center_m']
        bounds = [item['metrics']['bounds_blender'] for item in (base,new)]
        low = [min(b[0][i] for b in bounds) for i in range(3)]
        high = [max(b[1][i] for b in bounds) for i in range(3)]
        center = [(a+b)/2 for a,b in zip(low,high)]
        span = max(b-a for a,b in zip(low,high))
        for name,item,d in [(age,new,current),(age+'-antes',base,old)]:
            if (sha(d/'tree.glb') != item['glb_sha256'] or not all(item['export_validation']['checks'].values())
                    or (report_only and sha(out/'godot'/(name+'.glb')) != item['glb_sha256'])):
                raise ValueError('Exportación inválida para '+name)
            assets.append(dict(id=name,resource=f'res://{name}.glb',metrics=item['metrics']))
            for view,direction in views.items():
                shadow = view=='sombra'
                size = span*(1.5 if shadow else 1.21 if view=='oblicua' else 1.12)
                focus = target if view=='detalle' else center
                if view=='detalle':
                    size = span*.33
                shots.append(dict(id=view,only=name,camera=camera(focus,span,direction,size),
                                  light=[-46,55,0] if shadow else [-35,-25,0],
                                  background='#E7E4DB',receiver=shadow))
        summary[age] = dict(instance=instance,sha256=new['glb_sha256'],reference=base['glb_sha256'],
                            triangles=new['metrics']['triangles_by_material'],fullness=new['budget']['fullness'],
                            checks=new['export_validation']['checks'],views={})
        if tones:
            summary[age]['pigment'] = new['budget']['leaf_pigment']
    if report_only:
        config = read(out/'review.json')
        if config['shots'] != json.loads(json.dumps(shots)) or config['assets'] != assets:
            raise ValueError('La configuración de las capturas es diferente')
    else:
        render(out,reference,True,assets,shots,tones=tones)
    result = read(out/'godot.json')
    files = {s['only']+'--'+s['id']+'.png' for s in shots}
    if not result['passed'] or {s['path'] for s in result['captures']} != files:
        raise ValueError('Capturas incompletas')
    if tones:
        for name,asset in result['assets'].items():
            leaf = next(row for row in asset['materials'] if row['name']=='Painted_Foliage')
            if leaf['tinted'] != (name in AGES):
                raise ValueError('Color importado incorrecto para '+name)
    for view in views:
        rows = []
        for age in AGES:
            paths = [f'captures/{age}{suffix}--{view}.png' for suffix in ('-antes','')]
            rows.append([(p,age.title()+'  /  '+label) for p,label in zip(paths,['Antes','Con pigmento' if tones else 'Copa ajustada'])])
            if tones:
                summary[age]['views'][view] = dict(changed_px=changes(out/paths[0],out/paths[1]))
            elif view!='sombra':
                summary[age]['views'][view] = gaps(*(mask(out/p) for p in paths))
        sheet(out,out/(view+'.jpg'),2,rows)
    gallery(out,summary,tones)
    write(out/(family+'.json'),dict(trees=summary,godot=result['godot'],renderer=result['renderer'],
                                   captures={p:sha(out/'captures'/p) for p in sorted(files)}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output',type=Path)
    parser.add_argument('--reference',type=Path)
    parser.add_argument('--tones',action='store_true')
    parser.add_argument('--report-only',action='store_true')
    args = parser.parse_args()
    ref = args.reference or ROOT/'artifacts/produccion'/('plenitud-01' if args.tones else 'raices-01')
    review(args.output.resolve(),ref.resolve(),args.report_only,args.tones)
